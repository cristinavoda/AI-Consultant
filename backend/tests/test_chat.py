
from app import create_app


def test_health_endpoint():
    app = create_app()
    client = app.test_client()

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_chat_endpoint():
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/chat",
        json={"message": "Hola"}
    )

    assert response.status_code == 200
    assert "response" in response.json
    assert "session_id" in response.json


def test_chat_rejects_empty_message():
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/chat",
        json={"message": ""}
    )

    assert response.status_code == 400

def test_chat_generates_unique_session_ids():
    app = create_app()
    client = app.test_client()

    response1 = client.post(
        "/api/chat",
        json={"message": "Hola"}
    )

    response2 = client.post(
        "/api/chat",
        json={"message": "Buenos días"}
    )

    session1 = response1.json["session_id"]
    session2 = response2.json["session_id"]

    assert session1 != session2


def test_chat_preserves_existing_session_id():
    app = create_app()
    client = app.test_client()

    existing_session = "test-session-123"

    response = client.post(
        "/api/chat",
        json={
            "message": "Quiero información",
            "session_id": existing_session
        }
    )

    assert response.status_code == 200
    assert response.json["session_id"] == existing_session
