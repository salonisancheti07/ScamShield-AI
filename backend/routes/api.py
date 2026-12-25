import json
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

from backend.services.analysis_service import (
    analyze_sms,
    analyze_url,
    validate_text,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "backend" / "reports"
api = Blueprint("api", __name__, url_prefix="/api")


def success(data):
    return jsonify({"ok": True, "data": data})


def error(code: str, message: str, status: int):
    return jsonify({"ok": False, "error": {"code": code, "message": message}}), status


@api.get("/health")
def health():
    return success(
        {
            "status": "ok",
            "service": "ScamShield AI",
            "models": "lazy-loaded",
            "network_access_for_submitted_urls": False,
        }
    )


@api.post("/analyze/sms")
def analyze_sms_endpoint():
    payload = request.get_json(silent=True)
    try:
        text = validate_text(payload, "text")
        return success(analyze_sms(text))
    except ValueError as exc:
        return error("invalid_input", str(exc), 400)
    except FileNotFoundError:
        return error("model_unavailable", "The SMS model artifact is unavailable.", 503)
    except Exception:
        current_app.logger.exception("SMS analysis failed")
        return error("analysis_failed", "The SMS analysis could not be completed.", 500)


@api.post("/analyze/whatsapp")
def analyze_whatsapp_endpoint():
    payload = request.get_json(silent=True)
    try:
        text = validate_text(payload, "text")
        result = analyze_sms(text)
        result["whatsapp_training_disclosure"] = (
            "WhatsApp-specific training data is not available; this result applies the SMS model."
        )
        return success(result)
    except ValueError as exc:
        return error("invalid_input", str(exc), 400)
    except FileNotFoundError:
        return error("model_unavailable", "The SMS model artifact is unavailable.", 503)
    except Exception:
        current_app.logger.exception("WhatsApp analysis failed")
        return error("analysis_failed", "The WhatsApp analysis could not be completed.", 500)


@api.post("/analyze/url")
def analyze_url_endpoint():
    payload = request.get_json(silent=True)
    try:
        text = validate_text(payload, "text", 2048)
        return success(analyze_url(text))
    except ValueError as exc:
        return error("invalid_input", str(exc), 400)
    except FileNotFoundError:
        return error("model_unavailable", "The URL model artifact is unavailable.", 503)
    except Exception:
        current_app.logger.exception("URL analysis failed")
        return error("analysis_failed", "The URL analysis could not be completed.", 500)


@api.get("/metrics")
def metrics():
    result = {"sms": None, "url": None, "adversarial": None}
    for name in ("sms", "url", "adversarial"):
        path = REPORT_DIR / f"{name}_metrics.json"
        if path.exists():
            result[name] = json.loads(path.read_text(encoding="utf-8"))
        else:
            result[name] = {
                "task": name,
                "status": "pending",
                "reason": "Evaluation has not been executed.",
            }
    return success(result)


@api.get("/model-card")
def model_card():
    return success(
        {
            "name": "ScamShield AI",
            "version": "0.1.0",
            "intended_use": "Preliminary screening of SMS, WhatsApp text, and URLs.",
            "not_for": "Standalone fraud determination, criminal investigations, or guaranteed safety decisions.",
            "sms": {
                "architecture": "Combined word and character TF-IDF Logistic Regression",
                "training_data": "UCI SMS Spam Collection",
                "whatsapp": "SMS model only; WhatsApp-specific training data unavailable",
            },
            "url": {
                "architecture": "Random Forest on raw-URL lexical features",
                "training_data": "UCI PhiUSIIL and top Tranco domains",
                "network_access": "No submitted URL is fetched",
            },
            "uncertainty": "Borderline scores are marked for review; low risk is not a safety guarantee.",
        }
    )
