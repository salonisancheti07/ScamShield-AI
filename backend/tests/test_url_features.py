from backend.ml.url_features import extract_lexical_url_features


def test_valid_url_features():
    features = extract_lexical_url_features("https://login.example.com/verify?id=1")
    assert features["https_indicator"] == 1
    assert features["dot_count"] == 2
    assert features["query_parameter_count"] == 1
    assert features["suspicious_keyword_count"] >= 1


def test_malformed_url_is_handled():
    features = extract_lexical_url_features("not a url")
    assert features["url_length"] > 0
    assert features["hostname_length"] == 0


def test_ip_address_and_at_sign():
    features = extract_lexical_url_features("http://192.168.1.10/login@account")
    assert features["has_ip_hostname"] == 1
    assert features["has_at_sign"] == 1
