import re


CATEGORY_PATTERNS = {
    "otp": (
        r"\b(share|send|tell|reveal|forward)\b.{0,40}\b(otp|one[- ]time password|pin)\b",
        r"\b(otp|pin)\b.{0,40}\b(call back|confirm|verify|activate)\b",
    ),
    "kyc": (
        r"\bkyc\b",
        r"\b(account|bank|wallet)\b.{0,30}\b(kyc|suspend|blocked|blocked|inactive)\b",
    ),
    "upi_payment": (
        r"\bupi\b",
        r"\bcollect request\b",
        r"\b(paytm|phonepe|gpay)\b.{0,30}\b(request|payment)\b",
    ),
    "lottery_reward": (
        r"\b(lottery|jackpot|lucky draw|won|winner|prize|reward|cashback)\b",
    ),
    "fake_job": (
        r"\b(job|internship|work from home|wfh)\b.{0,40}\b(registration fee|deposit|telegram|whatsapp)\b",
    ),
    "refund": (
        r"\b(refund|reimbursement|cashback)\b.{0,40}\b(click|link|pay|fee|verify)\b",
    ),
    "investment": (
        r"\b(investment|stock tip|trading|crypto|guaranteed return|double your money)\b",
    ),
    "bank_impersonation": (
        r"\b(bank|rbi|customer care|representative)\b.{0,40}\b(verify|update|urgent|suspend)\b",
    ),
    "delivery": (
        r"\b(delivery|parcel|courier|shipment)\b.{0,40}\b(fee|payment|customs|link|reschedule)\b",
    ),
}


def categorize_scam(text: str) -> dict:
    normalized = re.sub(r"\s+", " ", str(text).lower()).strip()
    matches = []
    for category, patterns in CATEGORY_PATTERNS.items():
        if any(re.search(pattern, normalized) for pattern in patterns):
            matches.append(category)

    if not matches:
        return {
            "category": "unknown",
            "confidence": "insufficient",
            "evidence": [],
            "method": "transparent_rule_based",
        }

    evidence = []
    for category in matches:
        for pattern in CATEGORY_PATTERNS[category]:
            found = re.search(pattern, normalized)
            if found:
                evidence.append({
                    "category": category,
                    "matched_text": normalized[max(0, found.start() - 10):min(len(normalized), found.end() + 10)],
                })

    return {
        "category": matches[0],
        "confidence": "rule_match",
        "evidence": evidence,
        "method": "transparent_rule_based",
    }
