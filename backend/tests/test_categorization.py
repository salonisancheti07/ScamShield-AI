from backend.ml.categorization import categorize_scam


def test_otp_scam_category():
    result = categorize_scam("Please share OTP immediately to activate your prize")
    assert result["category"] == "otp"
    assert result["method"] == "transparent_rule_based"


def test_legitimate_otp_message_is_not_scam_category():
    result = categorize_scam("Your OTP is 123456 for SBI account login. Never share it with anyone.")
    assert result["category"] == "unknown"


def test_legitimate_bank_refund_is_not_category():
    result = categorize_scam("Bank refund of Rs.250 will be credited to your account tomorrow")
    assert result["category"] == "unknown"


def test_unknown_category():
    result = categorize_scam("Please call me after dinner")
    assert result["category"] == "unknown"
