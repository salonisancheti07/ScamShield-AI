import argparse
import json
import re
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.ml.preprocessing import normalize_sms
from backend.ml.sms_model import word_only_pipeline
from backend.ml.url_features import extract_lexical_url_features
from scripts.train_sms import threshold_at_recall
from scripts.validate_synthetic import validate


PROCESSED_DIR = PROJECT_ROOT / "backend" / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "backend" / "models"
REPORT_DIR = PROJECT_ROOT / "backend" / "reports"

UNICODE_LOOKALIKES = str.maketrans(
    {
        "a": "\u0430",
        "c": "\u0441",
        "e": "\u0435",
        "i": "\u0456",
        "o": "\u043e",
        "p": "\u0440",
        "x": "\u0445",
        "y": "\u0443",
    }
)


def unicode_lookalike(text: str) -> str:
    return text.translate(UNICODE_LOOKALIKES)


def unusual_spacing(text: str) -> str:
    words = text.split()
    for index, word in enumerate(words):
        if len(word) >= 5:
            words[index] = word[:2] + " " + word[2:]
            break
    return " ".join(words)


def zero_width(text: str) -> str:
    return text.replace(" ", "\u200b", 1)


def changed_capitalization(text: str) -> str:
    return text.upper()


def misspell(text: str) -> str:
    replacements = {
        "account": "acount",
        "bank": "bannk",
        "payment": "paymnt",
        "verify": "verfy",
        "reward": "rewrd",
        "claim": "claime",
        "free": "fre",
        "urgent": "urgnt",
        "delivery": "delivry",
    }
    result = text
    for original, changed in replacements.items():
        result = result.replace(original, changed)
        result = result.replace(original.capitalize(), changed.capitalize())
    return result


def hinglish(text: str) -> str:
    replacements = {
        "your": "aapka",
        "you": "aap",
        "now": "abhi",
        "account": "khata",
        "please": "kripya",
        "claim": "le",
        "free": "mufat",
        "payment": "payment",
    }
    result = text
    for original, changed in replacements.items():
        result = result.replace(original, changed)
        result = result.replace(original.capitalize(), changed.capitalize())
    return result


TRANSFORMS = {
    "unicode_lookalike": unicode_lookalike,
    "unusual_spacing": unusual_spacing,
    "zero_width": zero_width,
    "changed_capitalization": changed_capitalization,
    "misspelling": misspell,
    "hinglish": hinglish,
}


def pr_auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    precision, recall, _ = precision_recall_curve(y_true, scores)
    return float(np.sum((recall[:-1] - recall[1:]) * precision[:-1]))


def sms_scores(model, texts: list) -> np.ndarray:
    probabilities = model.predict_proba(texts)
    index = int(np.where(model.classes_ == 1)[0][0])
    return probabilities[:, index]


def metrics(y_true: np.ndarray, scores: np.ndarray, threshold: float) -> dict:
    predicted = (scores >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, predicted, labels=[0, 1]).ravel()
    return {
        "average_precision": float(average_precision_score(y_true, scores)),
        "pr_auc_trapezoidal": pr_auc(y_true, scores),
        "precision": float(precision_score(y_true, predicted, zero_division=0)),
        "recall": float(recall_score(y_true, predicted, zero_division=0)),
        "f1": float(f1_score(y_true, predicted, zero_division=0)),
        "false_positive_rate": float(fp / (fp + tn)) if fp + tn else 0.0,
        "false_negative_rate": float(fn / (fn + tp)) if fn + tp else 0.0,
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def url_adversarial(url: str) -> str:
    if "://" not in url:
        return url
    prefix, remainder = url.split("://", 1)
    if "." in remainder:
        host, separator, suffix = remainder.partition("/")
        obfuscated_host = host.replace("o", "\u043e").replace("e", "\u0435")
        return f"{prefix}://{obfuscated_host}{separator}{suffix}"
    return url


def evaluate_synthetic(path: Path) -> dict:
    if not path.exists():
        return {
            "status": "pending",
            "reason": "The user-authored India-style dataset is not present.",
            "standard_vs_india_comparison": "not executed",
        }

    validation = validate(path)
    if not validation["valid"]:
        return {
            "status": "pending",
            "reason": "The India-style synthetic dataset did not pass validation.",
            "validation": validation,
            "standard_vs_india_comparison": "not executed",
        }

    frame = pd.read_csv(path)
    artifact = joblib.load(MODEL_DIR / "sms.joblib")
    texts = [normalize_sms(text) for text in frame["message"].tolist()]
    labels = frame["binary_label"].to_numpy(dtype=int)
    scores = sms_scores(artifact["model"], texts)
    sms_test = pd.read_csv(PROCESSED_DIR / "sms_test.csv")
    standard_texts = [normalize_sms(text) for text in sms_test["message"].fillna("").tolist()]
    standard_labels = sms_test["label"].to_numpy(dtype=int)
    standard_scores = sms_scores(artifact["model"], standard_texts)
    synthetic_metrics = metrics(labels, scores, float(artifact["threshold"]))
    standard_metrics = metrics(
        standard_labels,
        standard_scores,
        float(artifact["threshold"]),
    )
    return {
        "status": "executed",
        "validation": validation,
        "rows": len(frame),
        "metrics": synthetic_metrics,
        "standard_vs_india_comparison": {
            "standard_test": standard_metrics,
            "india_synthetic_test": synthetic_metrics,
            "precision_difference": (
                synthetic_metrics["precision"] - standard_metrics["precision"]
            ),
            "recall_difference": synthetic_metrics["recall"] - standard_metrics["recall"],
            "pr_auc_difference": (
                synthetic_metrics["pr_auc_trapezoidal"]
                - standard_metrics["pr_auc_trapezoidal"]
            ),
            "fpr_difference": (
                synthetic_metrics["false_positive_rate"]
                - standard_metrics["false_positive_rate"]
            ),
        },
        "threshold_source": "SMS validation-selected frozen threshold",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run reproducible SMS and URL adversarial evaluations.")
    parser.add_argument(
        "--synthetic",
        type=Path,
        default=PROJECT_ROOT / "backend" / "data" / "synthetic" / "india_synthetic_template.csv",
    )
    args = parser.parse_args()

    sms_test = pd.read_csv(PROCESSED_DIR / "sms_test.csv")
    clean_texts = [normalize_sms(text) for text in sms_test["message"].fillna("").tolist()]
    clean_labels = sms_test["label"].to_numpy(dtype=int)

    sms_artifact = joblib.load(MODEL_DIR / "sms.joblib")
    sms_threshold = float(sms_artifact["threshold"])
    clean_scores = sms_scores(sms_artifact["model"], clean_texts)

    clean_result = metrics(clean_labels, clean_scores, sms_threshold)
    adversarial_results = {}
    for name, transform in TRANSFORMS.items():
        transformed_texts = [normalize_sms(transform(text)) for text in sms_test["message"].fillna("").tolist()]
        transformed_scores = sms_scores(sms_artifact["model"], transformed_texts)
        adversarial_results[name] = metrics(clean_labels, transformed_scores, sms_threshold)

    # Test genuine keyword-containing examples without changing their ham labels.
    keyword_mask = sms_test["message"].str.lower().apply(
        lambda text: any(
            re.search(rf"\b{re.escape(keyword)}\b", text)
            for keyword in ("otp", "bank", "refund", "kyc")
        )
    )
    keyword_clean = sms_test[keyword_mask & (sms_test["label"] == 0)]
    legitimate_keyword_results = []
    for _, row in keyword_clean.iterrows():
        score = sms_scores(
            sms_artifact["model"],
            [normalize_sms(row["message"])],
        )[0]
        predicted = int(score >= sms_threshold)
        legitimate_keyword_results.append(
            {
                "score": float(score),
                "predicted_spam": bool(predicted),
            }
        )

    train_sms = pd.read_csv(PROCESSED_DIR / "sms_train.csv")
    val_sms = pd.read_csv(PROCESSED_DIR / "sms_validation.csv")
    word_model = word_only_pipeline(c_value=4.0)
    word_model.fit(train_sms["message"].fillna("").tolist(), train_sms["label"].to_numpy(dtype=int))
    val_word_scores = sms_scores(word_model, val_sms["message"].fillna("").tolist())
    word_threshold, _, _ = threshold_at_recall(
        val_sms["label"].to_numpy(dtype=int),
        val_word_scores,
    )
    unicode_texts = [unicode_lookalike(text) for text in sms_test["message"].fillna("").tolist()]
    unicode_raw_scores = sms_scores(word_model, unicode_texts)
    unicode_normalized_texts = [normalize_sms(text) for text in unicode_texts]
    unicode_normalized_word_scores = sms_scores(word_model, unicode_normalized_texts)
    unicode_normalized_combined_scores = sms_scores(
        sms_artifact["model"],
        unicode_normalized_texts,
    )
    unicode_ablation = {
        "threshold_selection": "Each word-only threshold selected on validation; combined threshold loaded from saved artifact.",
        "raw_word_only_without_inference_normalization": metrics(
            clean_labels,
            unicode_raw_scores,
            word_threshold,
        ),
        "word_only_with_unicode_normalization": metrics(
            clean_labels,
            unicode_normalized_word_scores,
            word_threshold,
        ),
        "word_and_character_with_unicode_normalization": metrics(
            clean_labels,
            unicode_normalized_combined_scores,
            sms_threshold,
        ),
    }

    url_test = pd.read_csv(PROCESSED_DIR / "url_test.csv")
    url_artifact = joblib.load(MODEL_DIR / "url.joblib")
    url_threshold = float(url_artifact["threshold"])
    url_model = url_artifact["model"]

    def url_scores(urls: list) -> np.ndarray:
        frame = pd.DataFrame([extract_lexical_url_features(url) for url in urls])
        probabilities = url_model.predict_proba(frame)
        index = int(np.where(url_model.classes_ == 1)[0][0])
        return probabilities[:, index]

    url_clean_urls = url_test["url"].fillna("").tolist()
    url_labels = url_test["binary_label"].to_numpy(dtype=int)
    url_clean_scores = url_scores(url_clean_urls)
    url_obfuscated_urls = [url_adversarial(url) for url in url_clean_urls]
    url_obfuscated_scores = url_scores(url_obfuscated_urls)

    report = {
        "status": "executed",
        "threshold_source": "Validation-selected thresholds loaded from saved artifacts",
        "sms": {
            "clean_held_out_test": clean_result,
            "adversarial_held_out_test": adversarial_results,
            "unicode_normalization_character_ngram_ablation": unicode_ablation,
            "legitimate_scam_keyword_examples": {
                "count": len(legitimate_keyword_results),
                "false_positives": sum(item["predicted_spam"] for item in legitimate_keyword_results),
            },
        },
        "url": {
            "clean_held_out_test": metrics(url_labels, url_clean_scores, url_threshold),
            "obfuscated_unicode_lookalike": metrics(url_labels, url_obfuscated_scores, url_threshold),
        },
        "india_synthetic": evaluate_synthetic(args.synthetic),
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "adversarial_metrics.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
