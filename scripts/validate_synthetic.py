import argparse
import re
import sys
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = [
    "message_id",
    "message",
    "binary_label",
    "scam_category",
    "language",
    "message_type",
    "adversarial_type",
]
SUPPORTED_CATEGORIES = {
    "kyc",
    "otp",
    "upi_payment",
    "lottery_reward",
    "fake_job",
    "refund",
    "investment",
    "bank_impersonation",
    "delivery",
    "other",
    "unknown",
}
SUPPORTED_LANGUAGES = {"english", "hinglish", "other"}
SUPPORTED_MESSAGE_TYPES = {
    "sms",
    "whatsapp",
    "bank_notification",
    "otp",
    "delivery",
    "normal",
}
SUPPORTED_ADVERSARIAL_TYPES = {
    "none",
    "unicode",
    "spacing",
    "zero_width",
    "capitalization",
    "misspelling",
    "hinglish",
    "obfuscated_link",
}


def normalize_near_duplicate(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", "", text)
    return re.sub(r"[^\w]", "", text)


def validate(path: Path, minimum_rows: int = 100) -> dict:
    if not path.exists():
        raise FileNotFoundError(path)
    frame = pd.read_csv(path)
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    issues = []
    if len(frame) < minimum_rows:
        issues.append(f"Expected at least {minimum_rows} rows, found {len(frame)}")
    if frame["message_id"].isna().any() or frame["message_id"].duplicated().any():
        issues.append("message_id contains missing or duplicate values")
    missing_values = [
        column for column in REQUIRED_COLUMNS
        if frame[column].isna().any()
    ]
    if missing_values:
        issues.append(f"Required columns contain missing values: {missing_values}")
    if frame["message"].fillna("").astype(str).str.strip().eq("").any():
        issues.append("message contains empty values")
    if not frame["binary_label"].isin([0, 1]).all():
        issues.append("binary_label must contain only 0 or 1")
    if frame["binary_label"].nunique() < 2:
        issues.append("Both legitimate (0) and scam (1) labels must be represented")
    if frame["scam_category"].notna().any():
        unknown = sorted(set(frame["scam_category"].dropna()) - SUPPORTED_CATEGORIES)
        if unknown:
            issues.append(f"Unsupported scam categories: {unknown}")
    for column, supported_values in (
        ("language", SUPPORTED_LANGUAGES),
        ("message_type", SUPPORTED_MESSAGE_TYPES),
        ("adversarial_type", SUPPORTED_ADVERSARIAL_TYPES),
    ):
        unknown = sorted(set(frame[column].dropna()) - supported_values)
        if unknown:
            issues.append(f"Unsupported {column} values: {unknown}")

    legitimate_types = set(
        frame.loc[frame["binary_label"] == 0, "message_type"].astype(str)
    )
    for required_type in ("bank_notification", "otp"):
        if required_type not in legitimate_types:
            issues.append(
                f"At least one legitimate {required_type} example is required"
            )

    near_keys = frame["message"].fillna("").map(normalize_near_duplicate)
    duplicate_count = int(near_keys.duplicated(keep=False).sum())
    if duplicate_count:
        issues.append(f"Near-duplicate messages found: {duplicate_count} rows")

    label_counts = frame["binary_label"].value_counts(dropna=False).to_dict()
    category_counts = frame["scam_category"].fillna("unknown").value_counts().to_dict()
    language_counts = frame["language"].value_counts(dropna=False).to_dict()

    return {
        "rows": len(frame),
        "label_counts": label_counts,
        "category_counts": category_counts,
        "language_counts": language_counts,
        "issues": issues,
        "valid": not issues,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate the India-style synthetic evaluation dataset.")
    parser.add_argument(
        "--path",
        type=Path,
        default=Path("backend/data/synthetic/india_synthetic_template.csv"),
    )
    parser.add_argument("--minimum-rows", type=int, default=100)
    args = parser.parse_args()
    result = validate(args.path, args.minimum_rows)
    print(result)
    if not result["valid"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
