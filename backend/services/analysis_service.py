import os
import re
import threading
from pathlib import Path

import joblib
import pandas as pd

from backend.ml.categorization import categorize_scam
from backend.ml.explanations import sms_feature_contributions
from backend.ml.preprocessing import normalize_sms
from backend.ml.url_features import extract_lexical_url_features


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "backend" / "models"
MAX_SMS_LENGTH = int(os.getenv("MAX_SMS_LENGTH", "5000"))
MAX_URL_LENGTH = int(os.getenv("MAX_URL_LENGTH", "2048"))

MODEL_LOCK = threading.Lock()
SMS_ARTIFACT = None
URL_ARTIFACT = None


def load_sms_artifact():
    global SMS_ARTIFACT
    if SMS_ARTIFACT is None:
        with MODEL_LOCK:
            if SMS_ARTIFACT is None:
                SMS_ARTIFACT = joblib.load(MODEL_DIR / "sms.joblib")
    return SMS_ARTIFACT


def load_url_artifact():
    global URL_ARTIFACT
    if URL_ARTIFACT is None:
        with MODEL_LOCK:
            if URL_ARTIFACT is None:
                URL_ARTIFACT = joblib.load(MODEL_DIR / "url.joblib")
    return URL_ARTIFACT


def validate_text(payload: dict, field: str = "text", maximum: int = MAX_SMS_LENGTH) -> str:
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object")
    value = payload.get(field)
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    value = value.strip()
    if not value:
        raise ValueError(f"{field} must not be empty")
    if len(value) > maximum:
        raise ValueError(f"{field} exceeds the maximum length of {maximum} characters")
    return value


def probability(model, text: str) -> float:
    probabilities = model.predict_proba([text])[0]
    classes = model.classes_
    index = int(classes.tolist().index(1))
    return float(probabilities[index])


def risk_level(score: float) -> str:
    if score >= 66:
        return "High"
    if score >= 34:
        return "Medium"
    return "Low"


def uncertainty(probability_value: float, evidence_count: int = 0) -> dict:
    if 0.35 <= probability_value <= 0.65:
        level = "needs_review"
        message = "The model is borderline. Evidence is insufficient for a confident triage."
    elif evidence_count == 0 and 0.20 <= probability_value <= 0.80:
        level = "needs_review"
        message = "The model score is uncertain because no clear influencing evidence was found."
    else:
        level = "normal"
        message = "This is a screening result, not a guarantee of safety."

    return {"level": level, "message": message}


def safe_recommendations(category: str, risk_level_name: str) -> list:
    category_actions = {
        "kyc": "Do not update KYC details through a link. Open the official bank or app directly.",
        "otp": "Never share or enter an OTP for someone else. OTPs are intended for transactions you initiated.",
        "upi_payment": "Do not approve unknown collect requests. Verify the recipient using your official UPI app.",
        "lottery_reward": "Do not pay any fee or share account details to claim a prize.",
        "fake_job": "Do not pay registration fees or move communication to unofficial channels.",
        "refund": "Do not use a refund link or install a requested app. Contact the merchant officially.",
        "investment": "Do not send money or OTPs for guaranteed returns. Verify the adviser and investment.",
        "bank_impersonation": "Call the number printed on your bank card or use the official app.",
        "delivery": "Do not pay fees through unknown links. Track the parcel only on the official carrier site.",
        "unknown": "Verify the sender through an independent official channel before acting.",
    }
    actions = [category_actions.get(category, category_actions["unknown"])]
    if risk_level_name == "High":
        actions.insert(0, "Avoid opening links or calling numbers in the message.")
    elif risk_level_name == "Medium":
        actions.insert(0, "Pause and verify the claim before responding or making payment.")
    else:
        actions.insert(0, "Still verify unexpected requests; a low score is not a guarantee of safety.")
    return actions


def url_from_text(text: str) -> list:
    candidates = re.findall(r"(?<![A-Za-z0-9])(?:https?://[^\s]+|(?:www\.)?[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s]*)?)", text)
    return list(dict.fromkeys(candidate.rstrip(".,);]") for candidate in candidates))


def analyze_sms(text: str) -> dict:
    normalized = normalize_sms(text)
    artifact = load_sms_artifact()
    model = artifact["model"]
    probability_value = probability(model, normalized)
    threshold = float(artifact["threshold"])
    score = int(round(probability_value * 100))
    level = risk_level(score)

    if probability_value >= threshold:
        level = "High" if level == "Low" else level

    category = categorize_scam(normalized)
    contributions = sms_feature_contributions(model, normalized, top_k=8)
    suspicious_phrases = [
        {
            "source": "model",
            "feature": item["feature"],
            "contribution": item["contribution"],
        }
        for item in contributions
        if item["contribution"] > 0
    ]
    suspicious_phrases.extend(
        {
            "source": "heuristic_category",
            "category": category["category"],
            "matched_text": item["matched_text"],
        }
        for item in category["evidence"]
    )

    urls = url_from_text(normalized)
    url_results = [analyze_url(url) for url in urls]
    if url_results:
        combined_probability = max([probability_value] + [item["probability"] for item in url_results])
        combined_score = int(round(combined_probability * 100))
        combined_level = risk_level(combined_score)
    else:
        combined_probability = probability_value
        combined_score = score
        combined_level = level

    uncertainty_result = uncertainty(combined_probability, len(suspicious_phrases))
    return {
        "risk_score": combined_score,
        "risk_level": combined_level,
        "probability": combined_probability,
        "classification_confidence": "borderline" if uncertainty_result["level"] == "needs_review" else "screening",
        "scam_category": category["category"],
        "category_details": category,
        "suspicious_phrases": suspicious_phrases,
        "model_explanation": {
            "type": "real_model_feature_contributions",
            "features": contributions,
            "note": "Contributions come from the fitted SMS TF-IDF logistic regression model.",
        },
        "uncertainty": uncertainty_result,
        "safe_actions": safe_recommendations(category["category"], combined_level),
        "text_result": {
            "probability": probability_value,
            "risk_score": score,
            "risk_level": level,
            "threshold": threshold,
        },
        "url_results": url_results,
        "disclaimer": "Low or Medium risk is a screening result, not a guarantee of safety.",
        "whatsapp_training_disclosure": None,
    }


def analyze_url(raw_url: str) -> dict:
    url = validate_text({"text": raw_url}, "text", MAX_URL_LENGTH)
    artifact = load_url_artifact()
    model = artifact["model"]
    features = extract_lexical_url_features(url)
    matrix = pd.DataFrame([features])
    probabilities = model.predict_proba(matrix)[0]
    probability_value = float(probabilities[list(model.classes_).index(1)])
    score = int(round(probability_value * 100))
    level = risk_level(score)
    threshold = float(artifact["threshold"])
    category = categorize_scam(url)

    indicators = []
    if features["has_ip_hostname"]:
        indicators.append({"feature": "has_ip_hostname", "value": True})
    if features["has_at_sign"]:
        indicators.append({"feature": "has_at_sign", "value": True})
    if features["punycode_indicator"]:
        indicators.append({"feature": "punycode_indicator", "value": True})
    if features["unicode_indicator"]:
        indicators.append({"feature": "unicode_indicator", "value": True})
    if features["suspicious_keyword_count"]:
        indicators.append({"feature": "suspicious_keywords", "count": features["suspicious_keyword_count"]})
    if features["long_path_indicator"]:
        indicators.append({"feature": "unusually_long_path", "value": True})

    uncertainty_result = uncertainty(probability_value, len(indicators))
    return {
        "url": url,
        "risk_score": score,
        "risk_level": level,
        "probability": probability_value,
        "classification_confidence": "borderline" if uncertainty_result["level"] == "needs_review" else "screening",
        "scam_category": category["category"],
        "category_details": category,
        "lexical_warning_indicators": indicators,
        "model_explanation": {
            "type": "global_feature_importance",
            "scope": "model-wide, not specific to this URL",
            "note": "Lexical indicators above are separate from model-level feature attribution.",
        },
        "uncertainty": uncertainty_result,
        "safe_actions": safe_recommendations(category["category"], level),
        "threshold": threshold,
        "disclaimer": "HTTPS and low risk are not guarantees of safety.",
    }
