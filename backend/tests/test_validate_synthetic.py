import pandas as pd

from scripts.validate_synthetic import REQUIRED_COLUMNS, validate


def _write_dataset(path, include_required_legitimate_types=True):
    rows = []
    for index in range(100):
        label = int(index >= 50)
        message_type = "sms"
        if include_required_legitimate_types and index == 0:
            message_type = "bank_notification"
        elif include_required_legitimate_types and index == 1:
            message_type = "otp"
        rows.append(
            {
                "message_id": f"IND-{index:03d}",
                "message": f"fictional distinct example {index}",
                "binary_label": label,
                "scam_category": "other",
                "language": "english",
                "message_type": message_type,
                "adversarial_type": "none",
            }
        )
    pd.DataFrame(rows, columns=REQUIRED_COLUMNS).to_csv(path, index=False)


def test_validate_accepts_balanced_dataset_with_required_legitimate_examples(tmp_path):
    path = tmp_path / "synthetic.csv"
    _write_dataset(path)

    result = validate(path)

    assert result["valid"] is True
    assert result["rows"] == 100


def test_validate_requires_legitimate_bank_and_otp_examples(tmp_path):
    path = tmp_path / "synthetic.csv"
    _write_dataset(path, include_required_legitimate_types=False)

    result = validate(path)

    assert result["valid"] is False
    assert any("legitimate bank_notification" in issue for issue in result["issues"])
    assert any("legitimate otp" in issue for issue in result["issues"])
