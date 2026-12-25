from backend.ml.preprocessing import exact_duplicate_key, near_duplicate_key, normalize_sms, normalize_unicode


def test_unicode_normalization():
    assert normalize_unicode("ＡＰＰＹ") == "APPY"


def test_zero_width_removal():
    assert normalize_sms("pay\u200bm ent") == "paym ent"


def test_duplicate_keys():
    assert exact_duplicate_key("Hello   Friend") == exact_duplicate_key("hello friend")
    assert near_duplicate_key("Claim $100  NOW!") == near_duplicate_key("Claim $100 NOW!")
