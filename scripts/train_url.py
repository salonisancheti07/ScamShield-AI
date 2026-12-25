import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.ml.url_features import extract_lexical_url_features
from backend.ml.url_model import logistic_pipeline, random_forest_model


PROCESSED_DIR = PROJECT_ROOT / "backend" / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "backend" / "models"
REPORT_DIR = PROJECT_ROOT / "backend" / "reports"


def load_split(name: str):
    frame = pd.read_csv(PROCESSED_DIR / f"url_{name}.csv")
    matrix = pd.DataFrame(
        [extract_lexical_url_features(url) for url in frame["url"].fillna("")]
    )
    return matrix, frame["binary_label"].to_numpy(dtype=int)


def positive_probability(model, matrix: pd.DataFrame) -> np.ndarray:
    probabilities = model.predict_proba(matrix)
    index = int(np.where(model.classes_ == 1)[0][0])
    return probabilities[:, index]


def pr_auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    precision, recall, _ = precision_recall_curve(y_true, scores)
    return float(np.sum((recall[:-1] - recall[1:]) * precision[:-1]))


def confusion(y_true: np.ndarray, scores: np.ndarray, threshold: float) -> dict:
    predicted = (scores >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, predicted, labels=[0, 1]).ravel()
    return {
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
        "precision": float(precision_score(y_true, predicted, zero_division=0)),
        "recall": float(recall_score(y_true, predicted, zero_division=0)),
        "f1": float(f1_score(y_true, predicted, zero_division=0)),
        "false_positive_rate": float(fp / (fp + tn)) if fp + tn else 0.0,
        "false_negative_rate": float(fn / (fn + tp)) if fn + tp else 0.0,
    }


def threshold_at_recall(y_true: np.ndarray, scores: np.ndarray, target_recall: float = 0.95):
    precision, recall, thresholds = precision_recall_curve(y_true, scores)
    eligible = [
        (float(threshold), float(recall[index]), float(precision[index]))
        for index, threshold in enumerate(thresholds)
        if recall[index] >= target_recall
    ]
    if not eligible:
        return 0.0, 0.0, 1.0

    threshold, achieved_recall, achieved_precision = min(
        eligible,
        key=lambda item: (
            confusion(y_true, scores, item[0])["false_positive_rate"],
            -item[0],
        ),
    )
    return threshold, achieved_recall, achieved_precision


def calibration(y_true: np.ndarray, scores: np.ndarray, bins: int = 10) -> dict:
    edges = np.linspace(0.0, 1.0, bins + 1)
    points = []
    for low, high in zip(edges[:-1], edges[1:]):
        selected = (scores >= low) & (scores <= high if high == 1.0 else scores < high)
        if selected.any():
            points.append(
                {
                    "mean_predicted_probability": float(scores[selected].mean()),
                    "fraction_positive": float(y_true[selected].mean()),
                    "count": int(selected.sum()),
                }
            )
    return {"bins": points}


def pr_curve_points(y_true: np.ndarray, scores: np.ndarray, max_points: int = 120) -> dict:
    precision, recall, _ = precision_recall_curve(y_true, scores)
    points = [{"recall": float(r), "precision": float(p)} for r, p in zip(recall, precision)]
    if len(points) > max_points:
        indices = np.linspace(0, len(points) - 1, max_points, dtype=int)
        points = [points[index] for index in indices]
    return {
        "interpolation": "stepwise points sampled from the held-out precision-recall curve",
        "points": points,
    }


def probability_metrics(y_true: np.ndarray, scores: np.ndarray) -> dict:
    return {
        "average_precision": float(average_precision_score(y_true, scores)),
        "pr_auc_trapezoidal": pr_auc(y_true, scores),
        "roc_auc": float(roc_auc_score(y_true, scores)),
        "brier_score": float(brier_score_loss(y_true, scores)),
        "calibration": calibration(y_true, scores),
        "precision_recall_curve": pr_curve_points(y_true, scores),
    }


def evaluate(name: str, model, train_x, train_y, val_x, val_y):
    model.fit(train_x, train_y)
    val_scores = positive_probability(model, val_x)
    return {
        "name": name,
        "model": model,
        "scores": val_scores,
        "metrics": {
            "average_precision": float(average_precision_score(val_y, val_scores)),
            "pr_auc_trapezoidal": pr_auc(val_y, val_scores),
            "roc_auc": float(roc_auc_score(val_y, val_scores)),
            "brier_score": float(brier_score_loss(val_y, val_scores)),
            "calibration": calibration(val_y, val_scores),
        },
    }


def main() -> None:
    train_x, train_y = load_split("train")
    val_x, val_y = load_split("validation")
    test_x, test_y = load_split("test")

    results = []

    dummy = DummyClassifier(strategy="prior", random_state=42)
    dummy.fit(train_x, train_y)
    dummy_scores = positive_probability(dummy, val_x)
    results.append(
        {
            "name": "dummy_prior",
            "model": dummy,
            "scores": dummy_scores,
            "metrics": {
                "average_precision": float(average_precision_score(val_y, dummy_scores)),
                "pr_auc_trapezoidal": pr_auc(val_y, dummy_scores),
                "roc_auc": float(roc_auc_score(val_y, dummy_scores)),
                "brier_score": float(brier_score_loss(val_y, dummy_scores)),
                "calibration": calibration(val_y, dummy_scores),
            },
        }
    )

    for c_value in (0.25, 1.0, 4.0):
        results.append(
            evaluate(
                f"logistic_c_{c_value}",
                logistic_pipeline(c_value),
                train_x,
                train_y,
                val_x,
                val_y,
            )
        )

    for depth in (12, 18):
        results.append(
            evaluate(
                f"random_forest_depth_{depth}",
                random_forest_model(max_depth=depth),
                train_x,
                train_y,
                val_x,
                val_y,
            )
        )

    best = max(results, key=lambda item: item["metrics"]["average_precision"])
    val_scores = positive_probability(best["model"], val_x)
    threshold, val_recall, val_precision = threshold_at_recall(val_y, val_scores)

    test_scores = positive_probability(best["model"], test_x)
    test_report = {
        **probability_metrics(test_y, test_scores),
        "frozen_validation_threshold": confusion(test_y, test_scores, threshold),
    }

    comparison = []
    for item in results:
        item_threshold, item_recall, _ = threshold_at_recall(val_y, item["scores"])
        comparison.append(
            {
                "name": item["name"],
                **item["metrics"],
                "validation_threshold_at_95_recall": item_threshold,
                "validation_recall_at_threshold": item_recall,
            }
        )

    global_feature_importance = []
    if hasattr(best["model"], "feature_importances_"):
        global_feature_importance = [
            {
                "feature": feature,
                "importance": float(importance),
            }
            for feature, importance in sorted(
                zip(train_x.columns, best["model"].feature_importances_),
                key=lambda item: item[1],
                reverse=True,
            )
        ]
    elif hasattr(best["model"], "named_steps"):
        classifier = best["model"].named_steps["classifier"]
        if hasattr(classifier, "coef_"):
            global_feature_importance = [
                {
                    "feature": feature,
                    "coefficient": float(coefficient),
                }
                for feature, coefficient in sorted(
                    zip(train_x.columns, classifier.coef_[0]),
                    key=lambda item: abs(item[1]),
                    reverse=True,
                )
            ]

    report = {
        "task": "url",
        "status": "executed",
        "dataset_sizes": {
            "train": len(train_x),
            "validation": len(val_x),
            "test": len(test_x),
        },
        "feature_source": "raw URL lexical features only",
        "network_requests_for_submitted_urls": False,
        "baseline_and_candidate_comparison": comparison,
        "global_feature_attribution": {
            "scope": "model-level global attribution, not a per-URL explanation",
            "features": global_feature_importance,
        },
        "selected_model": best["name"],
        "selection_metric": "validation average precision",
        "validation": {
            **best["metrics"],
            "operating_threshold_95_recall": {
                "threshold": threshold,
                "achieved_recall": val_recall,
                "achieved_precision": val_precision,
                "metrics": confusion(val_y, val_scores, threshold),
            },
        },
        "held_out_test": test_report,
        "threshold_freeze_rule": "Threshold selected only on validation data to achieve at least 95% recall while minimizing validation false-positive rate.",
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": best["model"],
            "threshold": threshold,
            "model_name": best["name"],
            "task": "url",
            "feature_names": list(train_x.columns),
        },
        MODEL_DIR / "url.joblib",
        compress=3,
    )
    (REPORT_DIR / "url_metrics.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
