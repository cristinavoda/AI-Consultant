from flask import Flask
from flask_cors import CORS


def create_app():
    app = Flask(__name__)

    CORS(app)

    @app.route("/api/health", methods=["GET"])
    def health():
        return {
            "status": "ok",
            "application": "AI Consultant",
            "version": "0.1.0"
        }, 200

    return app