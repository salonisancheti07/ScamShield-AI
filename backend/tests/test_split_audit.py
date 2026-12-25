import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
import sys

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.prepare_data import assign_duplicate_groups


def test_split_report_has_no_overlap():
    report_path = Path("backend/data/processed/split_report.json")
    if not report_path.exists():
        return

    report = json.loads(report_path.read_text(encoding="utf-8"))
    for values in report["sms"]["overlap"].values():
        assert not values
    for values in report["url"]["overlap"].values():
        assert not values


def test_duplicate_rows_are_removed_before_split():
    frame = pd.DataFrame(
        [
            {"message": "claim your prize", "label": 1},
            {"message": "CLAIM   YOUR PRIZE", "label": 1},
            {"message": "claim-your-prize", "label": 1},
            {"message": "meet me later", "label": 0},
        ]
    )
    from backend.ml.preprocessing import exact_duplicate_key, near_duplicate_key

    frame["exact_key"] = frame["message"].map(exact_duplicate_key)
    frame["near_key"] = frame["message"].map(near_duplicate_key)
    cleaned, audit = assign_duplicate_groups(frame)

    assert len(cleaned) == 2
    assert cleaned["exact_key"].is_unique
    assert cleaned["near_key"].is_unique
    assert audit["exact_duplicate_rows_removed"] == 1
    assert audit["near_duplicate_rows_removed_after_exact_deduplication"] == 1


def test_conflicting_near_duplicate_group_is_excluded():
    frame = pd.DataFrame(
        [
            {"message": "hello, friend", "label": 0},
            {"message": "hello friend", "label": 1},
            {"message": "normal distinct text", "label": 0},
        ]
    )
    from backend.ml.preprocessing import exact_duplicate_key, near_duplicate_key

    frame["exact_key"] = frame["message"].map(exact_duplicate_key)
    frame["near_key"] = frame["message"].map(near_duplicate_key)
    cleaned, audit = assign_duplicate_groups(frame)

    assert len(cleaned) == 1
    assert audit["conflicting_duplicate_group_count"] == 1
    assert audit["conflicting_duplicate_rows_removed"] == 2


def test_synthetic_template_has_required_header():
    path = Path("backend/data/synthetic/india_synthetic_template.csv")
    header = path.read_text(encoding="utf-8").strip()
    assert "message_id,message,binary_label,scam_category" in header
