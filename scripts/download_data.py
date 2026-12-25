import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "backend" / "data" / "raw"
METADATA_PATH = RAW_DIR / "download_metadata.json"

SOURCES = {
    "sms": {
        "url": "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip",
        "filename": "sms_spam_collection.zip",
    },
    "url": {
        "url": "https://archive.ics.uci.edu/static/public/967/data.csv",
        "filename": "phiusiil_phishing_url.csv",
    },
    "tranco": {
        "url": "https://tranco-list.eu/top-1m.csv.zip",
        "filename": "tranco_top_1m.csv.zip",
    },
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(url: str, destination: Path, timeout: int = 300) -> dict:
    with requests.get(url, stream=True, timeout=(30, timeout)) as response:
        response.raise_for_status()
        destination.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256()
        size = 0
        with destination.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)
                    digest.update(chunk)
                    size += len(chunk)

    return {
        "url": url,
        "filename": destination.name,
        "bytes": size,
        "sha256": digest.hexdigest(),
        "content_type": response.headers.get("Content-Type"),
        "last_modified": response.headers.get("Last-Modified"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Download ScamShield evaluation datasets.")
    parser.add_argument(
        "--datasets",
        nargs="+",
        choices=["sms", "url", "tranco", "all"],
        default=["all"],
    )
    args = parser.parse_args()

    selected = set(args.datasets)
    if "all" in selected:
        selected = set(SOURCES)

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    metadata = {
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {},
    }

    for name in sorted(selected):
        source = SOURCES[name]
        destination = RAW_DIR / source["filename"]
        print(f"Downloading {name}: {source['url']}")
        result = download_file(source["url"], destination)
        result["hostname"] = urlparse(source["url"]).hostname
        metadata["sources"][name] = result
        print(f"Saved {destination} ({result['bytes']} bytes)")

    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Wrote metadata: {METADATA_PATH}")


if __name__ == "__main__":
    main()
