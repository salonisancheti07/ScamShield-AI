import re
import unicodedata


ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\u2060\ufeff]")
WHITESPACE_RE = re.compile(r"\s+")


def normalize_unicode(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = ZERO_WIDTH_RE.sub("", text)
    return text


def normalize_sms(text: str) -> str:
    text = normalize_unicode(text)
    text = WHITESPACE_RE.sub(" ", text).strip().lower()
    return text


def exact_duplicate_key(text: str) -> str:
    return normalize_sms(text)


def near_duplicate_key(text: str) -> str:
    text = normalize_sms(text)
    text = re.sub(r"[^a-z0-9\u0080-\uffff]+", "", text)
    return text
