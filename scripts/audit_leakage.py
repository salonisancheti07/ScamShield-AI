import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "backend" / "data" / "raw" / "phiusiil_phishing_url.csv"
REPORT_PATH = PROJECT_ROOT / "backend" / "data" / "processed" / "leakage_audit.json"
SPLIT_REPORT_PATH = PROJECT_ROOT / "backend" / "data" / "processed" / "split_report.json"

DERIVED_URL_FEATURES = [
    "url_length",
    "hostname_length",
    "dot_count",
    "subdomain_count",
    "hyphen_count",
    "digit_count",
    "special_char_count",
    "has_ip_hostname",
    "has_at_sign",
    "suspicious_keyword_count",
    "punycode_indicator",
    "unicode_indicator",
    "long_path_indicator",
    "query_parameter_count",
    "character_entropy",
    "https_indicator",
]


def main() -> None:
    frame = pd.read_csv(RAW_PATH, nrows=1)
    all_columns = list(frame.columns)
    allowed_source_columns = ["URL"]
    excluded_columns = sorted(set(all_columns) - set(allowed_source_columns) - {"label"})
    split_report = json.loads(SPLIT_REPORT_PATH.read_text(encoding="utf-8"))

    sms_overlap = split_report["sms"]["overlap"]
    url_overlap = split_report["url"]["overlap"]
    overlap_empty = all(not values for values in sms_overlap.values()) and all(
        not values for values in url_overlap.values()
    )

    report = {
        "allowed_source_columns": allowed_source_columns,
        "benign_external_source": "Tranco top-1m list",
        "tranco_usage": "Top 20,000 domains, excluding registrable domains observed among PhiUSIIL phishing-labelled rows",
        "derived_url_features": DERIVED_URL_FEATURES,
        "excluded_columns": excluded_columns,
        "excluded_feature_count": len(excluded_columns),
        "label_column": "label",
        "label_mapping": {
            "phiusiil_label_1": "legitimate/binary 0",
            "phiusiil_label_0": "phishing/binary 1",
        },
        "sms_duplicate_audit": split_report["sms"]["audit"],
        "sms_split_sizes": split_report["sms"]["sizes"],
        "url_split_sizes": split_report["url"]["sizes"],
        "domain_overlap": url_overlap,
        "sms_overlap": sms_overlap,
        "all_reported_overlap_empty": overlap_empty,
        "network_requests_for_submitted_urls": False,
        "submitted_urls_fetched": False,
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
