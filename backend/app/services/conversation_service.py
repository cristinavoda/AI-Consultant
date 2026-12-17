import json
import sqlite3
from pathlib import Path

# Database location
DATABASE_DIR = Path(__file__).resolve().parents[2] / "instance"
DATABASE_PATH = DATABASE_DIR / "conversations.db"


def get_connection():
    """
    Creates a connection to the SQLite database.
    """

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection



def init_db():
    """
    Creates the messages table if it does not exist.
    """

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS customer_profiles (
                session_id TEXT PRIMARY KEY,
                business_type TEXT,
                project_type TEXT,
                needs TEXT NOT NULL DEFAULT '[]',
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check existing customer_profiles columns
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(customer_profiles)"
            ).fetchall()
        }

        # Add new columns if they do not exist
        new_columns = {
            "rejected_needs": "TEXT NOT NULL DEFAULT '[]'",
            "undecided_needs": "TEXT NOT NULL DEFAULT '[]'",
            "preferences": "TEXT NOT NULL DEFAULT '{}'"
        }

        for column, definition in new_columns.items():
            if column not in columns:
                connection.execute(
                    f"ALTER TABLE customer_profiles "
                    f"ADD COLUMN {column} {definition}"
                )

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_session_id
            ON messages(session_id, id)
        """)

        connection.commit()

    finally:
        connection.close()



def add_message(session_id: str, role: str, content: str) -> None:
    """
    Stores a message in the database.
    """

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO messages (session_id, role, content)
            VALUES (?, ?, ?)
            """,
            (session_id, role, content)
        )

        connection.commit()

    finally:
        connection.close()


def get_history(session_id: str) -> list:
    """
    Retrieves all messages from a conversation.
    """

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT role, content
            FROM messages
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()




def get_customer_profile(session_id: str) -> dict:
    """
    Retrieves the customer profile associated with a session.
    """

    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT
                business_type,
                project_type,
                needs,
                rejected_needs,
                undecided_needs,
                preferences
            FROM customer_profiles
            WHERE session_id = ?
            """,
            (session_id,)
        ).fetchone()

        if row is None:
            return {
                "business_type": None,
                "project_type": None,
                "needs": [],
                "rejected_needs": [],
                "undecided_needs": [],
                "preferences": {}
            }

        return {
            "business_type": row["business_type"],
            "project_type": row["project_type"],
            "needs": json.loads(row["needs"]),
            "rejected_needs": json.loads(row["rejected_needs"]),
            "undecided_needs": json.loads(row["undecided_needs"]),
            "preferences": json.loads(row["preferences"])
        }

    finally:
        connection.close()



def update_customer_profile(
    session_id: str,
    business_type: str | None = None,
    project_type: str | None = None,
    needs: list | None = None,
    rejected_needs: list | None = None,
    undecided_needs: list | None = None,
    preferences: dict | None = None
) -> None:
    """
    Creates or updates a customer profile.
    Preserves existing information and resolves conflicting needs.
    """

    profile = get_customer_profile(session_id)

    if business_type:
        profile["business_type"] = business_type

    if project_type:
        profile["project_type"] = project_type

    # Process accepted needs
    for need in needs or []:
        if need not in profile["needs"]:
            profile["needs"].append(need)

        if need in profile["rejected_needs"]:
            profile["rejected_needs"].remove(need)

        if need in profile["undecided_needs"]:
            profile["undecided_needs"].remove(need)

    # Process rejected needs
    for need in rejected_needs or []:
        if need not in profile["rejected_needs"]:
            profile["rejected_needs"].append(need)

        if need in profile["needs"]:
            profile["needs"].remove(need)

        if need in profile["undecided_needs"]:
            profile["undecided_needs"].remove(need)

    # Process undecided needs
    for need in undecided_needs or []:
        if need not in profile["undecided_needs"]:
            profile["undecided_needs"].append(need)

        if need in profile["needs"]:
            profile["needs"].remove(need)

        if need in profile["rejected_needs"]:
            profile["rejected_needs"].remove(need)

    # Update customer preferences
    if preferences:
        profile["preferences"].update(preferences)

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO customer_profiles (
                session_id,
                business_type,
                project_type,
                needs,
                rejected_needs,
                undecided_needs,
                preferences
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(session_id)
            DO UPDATE SET
                business_type = excluded.business_type,
                project_type = excluded.project_type,
                needs = excluded.needs,
                rejected_needs = excluded.rejected_needs,
                undecided_needs = excluded.undecided_needs,
                preferences = excluded.preferences,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                session_id,
                profile["business_type"],
                profile["project_type"],
                json.dumps(profile["needs"], ensure_ascii=False),
                json.dumps(profile["rejected_needs"], ensure_ascii=False),
                json.dumps(profile["undecided_needs"], ensure_ascii=False),
                json.dumps(profile["preferences"], ensure_ascii=False)
            )
        )

        connection.commit()

    finally:
        connection.close()
