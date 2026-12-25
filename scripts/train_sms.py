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

from backend.ml.sms_model import (
    combined_pipeline,
    naive_bayes_pipeline,
    word_only_pipeline,
)


PROCESSED_DIR = PROJECT_ROOT / "backend" / "data" / "processed"
MODEL_DIR = PROJECT_ROOT / "backend" / "models"
REPORT_DIR = PROJECT_ROOT / "backend" / "reports"


def load_split(name: str) -> tuple[list, np.ndarray]:
    frame = pd.read_csv(PROCESSED_DIR / f"sms_{name}.csv")
    return frame["message"].fillna("").tolist(), frame["label"].to_numpy(dtype=int)


def positive_probability(model, text: list) -> np.ndarray:
    probabilities = model.predict_proba(text)
    classes = model.classes_
    index = int(np.where(classes == 1)[0][0])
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
        (threshold, recall[index], precision[index])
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
    return float(threshold), float(achieved_recall), float(achieved_precision)


def calibration_curve(y_true: np.ndarray, scores: np.ndarray, bins: int = 10) -> dict:
    edges = np.linspace(0.0, 1.0, bins + 1)
    points = []
    for low, high in zip(edges[:-1], edges[1:]):
        if high == 1.0:
            selected = (scores >= low) & (scores <= high)
        else:
            selected = (scores >= low) & (scores < high)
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
    precision, recall, thresholds = precision_recall_curve(y_true, scores)
    points = [
        {"recall": float(r), "precision": float(p)}
        for r, p in zip(recall, precision)
    ]
    if len(points) > max_points:
        indices = np.linspace(0, len(points) - 1, max_points, dtype=int)
        points = [points[index] for index in indices]
    return {
        "interpolation": "stepwise points sampled from the held-out precision-recall curve",
        "points": points,
    }


def evaluate_model(name: str, model, train_text, train_y, val_text, val_y):
    model.fit(train_text, train_y)
    val_scores = positive_probability(model, val_text)

    return {
        "name": name,
        "model": model,
        "validation_scores": val_scores,
        "validation": {
            "average_precision": float(average_precision_score(val_y, val_scores)),
            "pr_auc_trapezoidal": pr_auc(val_y, val_scores),
            "roc_auc": float(roc_auc_score(val_y, val_scores)),
            "brier_score": float(brier_score_loss(val_y, val_scores)),
            "calibration": calibration_curve(val_y, val_scores),
        },
    }


def main() -> None:
    train_text, train_y = load_split("train")
    val_text, val_y = load_split("validation")
    test_text, test_y = load_split("test")

    candidates = []

    dummy = DummyClassifier(strategy="prior", random_state=42)
    candidates.append(
        evaluate_model(
            "dummy_prior",
            dummy,
            train_text,
            train_y,
            val_text,
            val_y,
        )
    )

    nb_alphas = [0.1, 0.5, 1.0]
    nb_results = []
    for alpha in nb_alphas:
        nb_results.append(
            evaluate_model(
                f"multinomial_nb_alpha_{alpha}",
                naive_bayes_pipeline(alpha),
                train_text,
                train_y,
                val_text,
                val_y,
            )
        )
    candidates.extend(nb_results)

    c_values = [0.25, 1.0, 4.0]
    word_results = []
    combined_results = []
    for c_value in c_values:
        word_results.append(
            evaluate_model(
                f"word_lr_c_{c_value}",
                word_only_pipeline(c_value),
                train_text,
                train_y,
                val_text,
                val_y,
            )
        )
        combined_results.append(
            evaluate_model(
                f"combined_lr_c_{c_value}",
                combined_pipeline(c_value),
                train_text,
                train_y,
                val_text,
                val_y,
            )
        )
    candidates.extend(word_results)
    candidates.extend(combined_results)

    final_candidates = [
        candidate
        for candidate in candidates
        if candidate["name"].startswith(("combined_lr_", "word_lr_", "multinomial_nb_", "dummy"))
    ]
    best = max(
        final_candidates,
        key=lambda candidate: candidate["validation"]["average_precision"],
    )

    best_val_scores = positive_probability(
        best["model"],
        val_text,
    )
    threshold, val_recall, val_precision = threshold_at_recall(val_y, best_val_scores)
    test_scores = positive_probability(best["model"], test_text)

    test_metrics = {
        "average_precision": float(average_precision_score(test_y, test_scores)),
        "pr_auc_trapezoidal": pr_auc(test_y, test_scores),
        "roc_auc": float(roc_auc_score(test_y, test_scores)),
        "brier_score": float(brier_score_loss(test_y, test_scores)),
        "calibration": calibration_curve(test_y, test_scores),
        "precision_recall_curve": pr_curve_points(test_y, test_scores),
        "frozen_validation_threshold": confusion(test_y, test_scores, threshold),
    }

    # Candidate comparisons use validation data only; the held-out test is used once below.
    comparison = []
    for candidate in candidates:
        val_scores = candidate["validation_scores"]
        candidate_threshold, candidate_val_recall, _ = threshold_at_recall(
            val_y,
            val_scores,
        )
        comparison.append(
            {
                "name": candidate["name"],
                "validation_average_precision": candidate["validation"]["average_precision"],
                "validation_pr_auc_trapezoidal": candidate["validation"]["pr_auc_trapezoidal"],
                "validation_roc_auc": candidate["validation"]["roc_auc"],
                "validation_brier_score": candidate["validation"]["brier_score"],
                "validation_threshold_at_95_recall": candidate_threshold,
                "validation_recall_at_threshold": candidate_val_recall,
            }
        )

    report = {
        "task": "sms",
        "status": "executed",
        "dataset_sizes": {
            "train": len(train_text),
            "validation": len(val_text),
            "test": len(test_text),
        },
        "label_mapping": {"ham": 0, "spam": 1},
        "baseline_and_candidate_comparison": comparison,
        "ablation": {
            "word_only_models": [
                item for item in comparison if item["name"].startswith("word_lr_")
            ],
            "combined_word_char_models": [
                item for item in comparison if item["name"].startswith("combined_lr_")
            ],
        },
        "selected_model": best["name"],
        "selection_metric": "validation average precision",
        "validation": {
            **best["validation"],
            "operating_threshold_95_recall": {
                "threshold": threshold,
                "achieved_recall": val_recall,
                "achieved_precision": val_precision,
                "metrics": confusion(val_y, best_val_scores, threshold),
            },
        },
        "held_out_test": test_metrics,
        "threshold_freeze_rule": "Threshold selected only on validation data to achieve at least 95% recall while minimizing validation false-positive rate.",
        "synthetic_india_test": {
            "status": "pending",
            "reason": "The challenge requires the user to author at least 100 fictional Indian-context messages.",
        },
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": best["model"],
            "threshold": threshold,
            "model_name": best["name"],
            "task": "sms",
        },
        MODEL_DIR / "sms.joblib",
        compress=3,
    )
    (REPORT_DIR / "sms_metrics.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
