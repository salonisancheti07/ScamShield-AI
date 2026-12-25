import json
import sys
from pathlib import Path

import joblib

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.train_url import load_split, positive_probability, probability_metrics, confusion


def main() -> None:
    x_test, y_test = load_split("test")
    artifact = joblib.load(PROJECT_ROOT / "backend" / "models" / "url.joblib")
    metrics_path = PROJECT_ROOT / "backend" / "reports" / "url_metrics.json"
    report = json.loads(metrics_path.read_text(encoding="utf-8"))

    scores = positive_probability(artifact["model"], x_test)
    test_metrics = probability_metrics(y_test, scores)
    test_metrics["frozen_validation_threshold"] = confusion(
        y_test,
        scores,
        float(artifact["threshold"]),
    )
    report["held_out_test"] = test_metrics
    report["selected_model"] = artifact["model_name"]
    report["selection_metric"] = "validation average precision"
    report["threshold_freeze_rule"] = (
        "Threshold selected only on validation data to achieve at least 95% recall "
        "while minimizing validation false-positive rate."
    )
    metrics_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "selected_model": report["selected_model"],
                "held_out_test": test_metrics,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
