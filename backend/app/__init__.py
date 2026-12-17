from flask import Flask
from flask_cors import CORS
from app.services.conversation_service import init_db
import os
from dotenv import load_dotenv



from app.routes.chat import chat_bp


def create_app():
    load_dotenv()

    app = Flask(__name__)

    init_db()


    CORS(app)

    @app.route("/api/health", methods=["GET"])
    def health():
        return {
            "status": "ok",
            "application": "AI Consultant",
            "version": "0.1.0"
        }, 200

    app.register_blueprint(chat_bp)

    return app