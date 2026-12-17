
from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from uuid import uuid4

from app.models.chat import ChatRequest, ChatResponse
from app.services.chat_service import generate_response
from app.services.conversation_service import (
    add_message,
    get_history,
    get_customer_profile,
    update_customer_profile
)

from app.services.customer_service import (
    extract_customer_data,
    analyze_customer_preferences
)

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/api/chat", methods=["POST"])

def chat():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    try:
        chat_request = ChatRequest.model_validate(data)

    except ValidationError as error:
        return jsonify({
            "error": "Invalid request data.",
            "details": error.errors(
                include_context=False,
                include_url=False
            )                                                               
        }), 400

    session_id = chat_request.session_id or str(uuid4())

    # Retrieve previous conversation history
    history = get_history(session_id)

    # Save the user's new message
    add_message(
        session_id,
        "user",
        chat_request.message
    )

    # Extract basic customer information
    customer_data = extract_customer_data(
        chat_request.message
    )

    # Analyze customer preferences
    preference_data = analyze_customer_preferences(
        chat_request.message
    )

    # Combine extracted information
    customer_data.update(preference_data)

    # Update customer profile in SQLite
    update_customer_profile(
        session_id,
        **customer_data
    )

    # Retrieve customer profile from SQLite
    customer_profile = get_customer_profile(session_id)

    # Generate a contextual response
    response_text = generate_response(
        chat_request.message,
        history,
        customer_profile
    )

    
    # Save the assistant's response
    add_message(
        session_id,
        "assistant",
        response_text
    )

    result = ChatResponse(
        response=response_text,
        session_id=session_id
    )

    return jsonify(result.model_dump()), 200


@chat_bp.route("/api/chat/history/<session_id>", methods=["GET"])
def chat_history(session_id):
    history = get_history(session_id)

    return jsonify({
        "session_id": session_id,
        "history": history
    }), 200
