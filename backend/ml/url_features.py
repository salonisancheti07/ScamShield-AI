import math
import re
from collections import Counter
from urllib.parse import parse_qs, urlparse


SUSPICIOUS_KEYWORDS = (
    "login",
    "verify",
    "secure",
    "account",
    "update",
    "bank",
    "payment",
    "pay",
    "kyc",
    "bonus",
    "reward",
    "free",
)


def safe_urlparse(raw_url: str):
    text = str(raw_url).strip()
    if not text or any(char.isspace() for char in text):
        return urlparse("")
    if "://" not in text:
        text = "//" + text
    parsed = urlparse(text)
    return parsed


def char_entropy(text: str) -> float:
    if not text:
        return 0.0
    counts = Counter(text)
    length = len(text)
    return -sum((count / length) * math.log2(count / length) for count in counts.values())


def is_ip_hostname(hostname: str) -> int:
    if not hostname:
        return 0
    parts = hostname.split(".")
    return int(len(parts) == 4 and all(part.isdigit() and 0 <= int(part) <= 255 for part in parts))


def extract_lexical_url_features(raw_url: str) -> dict:
    parsed = safe_urlparse(raw_url)
    hostname = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""
    text = str(raw_url).strip()
    special_count = sum(not char.isalnum() and not char.isspace() for char in text)
    unicode_indicator = int(any(ord(char) > 127 for char in text))

    return {
        "url_length": len(text),
        "hostname_length": len(hostname),
        "dot_count": hostname.count("."),
        "subdomain_count": max(hostname.count(".") - 1, 0),
        "hyphen_count": text.count("-"),
        "digit_count": sum(char.isdigit() for char in text),
        "special_char_count": special_count,
        "has_ip_hostname": is_ip_hostname(hostname),
        "has_at_sign": int("@" in text),
        "suspicious_keyword_count": sum(keyword in text.lower() for keyword in SUSPICIOUS_KEYWORDS),
        "punycode_indicator": int("xn--" in text.lower()),
        "unicode_indicator": unicode_indicator,
        "long_path_indicator": int(len(path) > 75),
        "query_parameter_count": len(parse_qs(query, keep_blank_values=True)),
        "character_entropy": char_entropy(text),
        "https_indicator": int(parsed.scheme.lower() == "https"),
    }
