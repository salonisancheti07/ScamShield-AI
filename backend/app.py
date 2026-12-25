import os
import sys
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.routes.api import api


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_REQUEST_BYTES", "65536"))

    allowed_origins = os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    CORS(
        app,
        resources={r"/api/*": {"origins": [origin.strip() for origin in allowed_origins if origin.strip()]}},
        supports_credentials=False,
    )
    app.register_blueprint(api)

    @app.get("/")
    def index():
        return jsonify(
            {
                "service": "ScamShield AI API",
                "health": "/api/health",
                "message": "Use the Vite frontend for the web application.",
            }
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("FLASK_PORT", "5000")),
        debug=os.getenv("FLASK_ENV", "development") == "development",
    )
