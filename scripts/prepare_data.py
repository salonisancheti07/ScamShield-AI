import argparse
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.ml.preprocessing import near_duplicate_key, normalize_sms
from backend.ml.url_features import safe_urlparse


RAW_DIR = PROJECT_ROOT / "backend" / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "backend" / "data" / "processed"


def sms_data() -> pd.DataFrame:
    archive = RAW_DIR / "sms_spam_collection.zip"
    with zipfile.ZipFile(archive) as handle:
        with handle.open("SMSSpamCollection") as file:
            frame = pd.read_csv(
                file,
                sep="\t",
                header=None,
                names=["label", "message"],
                encoding="utf-8",
                dtype=str,
            )
    frame["message"] = frame["message"].map(normalize_sms)
    frame["label"] = frame["label"].str.lower().map({"ham": 0, "spam": 1})
    frame = frame.dropna(subset=["label", "message"])
    frame["exact_key"] = frame["message"].map(normalize_sms)
    frame["near_key"] = frame["message"].map(near_duplicate_key)

    return frame


def assign_duplicate_groups(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    labels_by_near_key = frame.groupby("near_key")["label"].agg(lambda values: set(values))
    conflicting_keys = {
        key for key, labels in labels_by_near_key.items() if len(labels) > 1
    }

    raw_rows = len(frame)
    conflicting_rows = int(frame["near_key"].isin(conflicting_keys).sum())
    frame = frame[~frame["near_key"].isin(conflicting_keys)].copy()

    exact_duplicate_rows = int(frame.duplicated(subset=["exact_key"], keep="first").sum())
    exact_unique = frame.drop_duplicates(subset=["exact_key"], keep="first")
    near_duplicate_rows = int(exact_unique.duplicated(subset=["near_key"], keep="first").sum())
    frame = exact_unique.drop_duplicates(subset=["near_key"], keep="first").copy()
    frame["duplicate_group"] = frame["near_key"]

    audit = {
        "raw_rows": raw_rows,
        "exact_duplicate_rows_removed": exact_duplicate_rows,
        "near_duplicate_rows_removed_after_exact_deduplication": near_duplicate_rows,
        "conflicting_duplicate_rows_removed": conflicting_rows,
        "rows_retained_after_deduplication": len(frame),
        "duplicate_groups": int(frame["duplicate_group"].nunique()),
        "conflicting_duplicate_group_count": len(conflicting_keys),
        "exact_duplicate_overlap_after_deduplication": int(frame["exact_key"].duplicated().sum()),
        "near_duplicate_overlap_after_deduplication": int(frame["near_key"].duplicated().sum()),
    }
    return frame, audit


def group_split(frame: pd.DataFrame, group_column: str, seed: int = 42, label_column: str = "label"):
    groups = frame[group_column].drop_duplicates().tolist()
    group_labels = frame.drop_duplicates(group_column).set_index(group_column)[label_column].to_dict()
    train_groups, temp_groups = train_test_split(
        groups,
        test_size=0.30,
        random_state=seed,
        stratify=[group_labels[group] for group in groups],
    )
    temp_labels = [group_labels[group] for group in temp_groups]
    val_groups, test_groups = train_test_split(
        temp_groups,
        test_size=0.50,
        random_state=seed,
        stratify=temp_labels,
    )
    train = frame[frame[group_column].isin(train_groups)].copy()
    val = frame[frame[group_column].isin(val_groups)].copy()
    test = frame[frame[group_column].isin(test_groups)].copy()
    return train, val, test


def registrable_domain(hostname: str) -> str:
    host = hostname.lower().rstrip(".")
    if not host:
        return ""
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    if len(parts[-2]) <= 3 and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def url_data() -> pd.DataFrame:
    frame = pd.read_csv(RAW_DIR / "phiusiil_phishing_url.csv")
    required = {"URL", "label"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"PhiUSIIL columns missing: {sorted(missing)}")

    frame["url"] = frame["URL"].astype(str)
    frame["binary_label"] = frame["label"].map({1: 0, 0: 1})
    frame["hostname"] = frame["url"].map(lambda url: safe_urlparse(url).hostname or "")
    frame["domain_group"] = frame["hostname"].map(registrable_domain)
    frame = frame.dropna(subset=["binary_label", "url", "domain_group"])
    frame = frame[frame["domain_group"] != ""].copy()
    frame = frame.drop_duplicates(subset=["url"]).copy()
    phiusiil = frame[["url", "binary_label", "domain_group"]]

    tranco_archive = RAW_DIR / "tranco_top_1m.csv.zip"
    if tranco_archive.exists():
        with zipfile.ZipFile(tranco_archive) as handle:
            csv_name = next(name for name in handle.namelist() if name.endswith(".csv"))
            with handle.open(csv_name) as file:
                tranco = pd.read_csv(file, header=None, names=["rank", "domain"], nrows=20_000)

        phishing_domains = set(phiusiil.loc[phiusiil["binary_label"] == 1, "domain_group"])
        tranco["domain"] = tranco["domain"].astype(str).str.lower().str.strip(".")
        tranco = tranco[
            tranco["domain"].map(registrable_domain).isin(phishing_domains).eq(False)
        ].copy()
        tranco["url"] = "https://" + tranco["domain"]
        tranco["binary_label"] = 0
        tranco["domain_group"] = tranco["domain"].map(registrable_domain)
        tranco = tranco.drop_duplicates(subset=["url"])[
            ["url", "binary_label", "domain_group"]
        ]
        phiusiil = pd.concat([phiusiil, tranco], ignore_index=True)

    phiusiil = phiusiil.drop_duplicates(subset=["url"]).copy()
    return phiusiil


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare leakage-controlled SMS and URL splits.")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    sms, sms_audit = assign_duplicate_groups(sms_data())
    sms_train, sms_val, sms_test = group_split(sms, "duplicate_group", args.seed)
    for name, frame in (("train", sms_train), ("validation", sms_val), ("test", sms_test)):
        frame[["message", "label"]].to_csv(
            PROCESSED_DIR / f"sms_{name}.csv",
            index=False,
        )

    sms_overlap = {
        "train_validation_exact": sorted(set(sms_train["exact_key"]) & set(sms_val["exact_key"]))[:20],
        "train_test_exact": sorted(set(sms_train["exact_key"]) & set(sms_test["exact_key"]))[:20],
        "validation_test_exact": sorted(set(sms_val["exact_key"]) & set(sms_test["exact_key"]))[:20],
        "train_validation_near": sorted(set(sms_train["near_key"]) & set(sms_val["near_key"]))[:20],
        "train_test_near": sorted(set(sms_train["near_key"]) & set(sms_test["near_key"]))[:20],
        "validation_test_near": sorted(set(sms_val["near_key"]) & set(sms_test["near_key"]))[:20],
    }

    urls = url_data()
    url_train, url_val, url_test = group_split(
        urls,
        "domain_group",
        args.seed,
        label_column="binary_label",
    )
    for name, frame in (("train", url_train), ("validation", url_val), ("test", url_test)):
        frame[["url", "binary_label"]].to_csv(
            PROCESSED_DIR / f"url_{name}.csv",
            index=False,
        )

    url_overlap = {
        "train_validation_domain": sorted(set(url_train["domain_group"]) & set(url_val["domain_group"]))[:20],
        "train_test_domain": sorted(set(url_train["domain_group"]) & set(url_test["domain_group"]))[:20],
        "validation_test_domain": sorted(set(url_val["domain_group"]) & set(url_test["domain_group"]))[:20],
        "url_exact_overlap_train_test": sorted(set(url_train["url"]) & set(url_test["url"]))[:20],
    }

    report = {
        "seed": args.seed,
        "sms": {
            "audit": sms_audit,
            "sizes": {
                "train": len(sms_train),
                "validation": len(sms_val),
                "test": len(sms_test),
            },
            "overlap": sms_overlap,
        },
        "url": {
            "sizes": {
                "train": len(url_train),
                "validation": len(url_val),
                "test": len(url_test),
            },
            "unique_domains": int(urls["domain_group"].nunique()),
            "overlap": url_overlap,
            "label_mapping_documented": "PhiUSIIL label 1 is treated as legitimate (0); label 0 as phishing (1), based on UCI class distribution metadata.",
        },
    }

    (PROCESSED_DIR / "split_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
