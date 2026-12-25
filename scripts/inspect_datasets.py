import json
import zipfile
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "backend" / "data" / "raw"


def inspect_sms() -> dict:
    archive = RAW_DIR / "sms_spam_collection.zip"
    if not archive.exists():
        return {"status": "missing", "path": str(archive)}

    with zipfile.ZipFile(archive) as handle:
        names = handle.namelist()
        text_name = next((name for name in names if name.endswith("SMSSpamCollection")), None)
        if text_name is None:
            return {"status": "error", "reason": "SMSSpamCollection file not found", "archive_files": names}
        with handle.open(text_name) as file:
            frame = pd.read_csv(file, sep="\t", header=None, names=["label", "message"], encoding="utf-8")

    return {
        "status": "ok",
        "rows": len(frame),
        "columns": list(frame.columns),
        "missing_values": frame.isna().sum().to_dict(),
        "label_counts": frame["label"].value_counts(dropna=False).to_dict(),
        "duplicate_exact_rows": int(frame.duplicated(subset=["label", "message"]).sum()),
    }


def inspect_url() -> dict:
    path = RAW_DIR / "phiusiil_phishing_url.csv"
    if not path.exists():
        return {"status": "missing", "path": str(path)}

    frame = pd.read_csv(path, nrows=5)
    full_frame = pd.read_csv(path)
    return {
        "status": "ok",
        "rows": len(full_frame),
        "columns": list(full_frame.columns),
        "missing_values": full_frame.isna().sum().to_dict(),
        "preview_columns": list(frame.columns),
        "label_counts": (
            full_frame["label"].value_counts(dropna=False).to_dict()
            if "label" in full_frame.columns
            else None
        ),
    }


def inspect_tranco() -> dict:
    path = RAW_DIR / "tranco_top_1m.csv.zip"
    if not path.exists():
        return {"status": "missing", "path": str(path)}

    with zipfile.ZipFile(path) as handle:
        csv_name = next(name for name in handle.namelist() if name.endswith(".csv"))
        with handle.open(csv_name) as file:
            frame = pd.read_csv(file, header=None, names=["rank", "domain"])

    return {
        "status": "ok",
        "rows": len(frame),
        "columns": list(frame.columns),
        "missing_values": frame.isna().sum().to_dict(),
        "duplicate_domains": int(frame["domain"].duplicated().sum()),
    }


def main() -> None:
    report = {
        "sms": inspect_sms(),
        "url": inspect_url(),
        "tranco": inspect_tranco(),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
