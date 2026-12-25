from backend.app import create_app


def test_health_endpoint():
    client = create_app().test_client()
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.get_json()
    assert body["ok"] is True
    assert body["data"]["network_access_for_submitted_urls"] is False


def test_root_endpoint_points_to_health_check():
    client = create_app().test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["health"] == "/api/health"


def test_empty_sms_input():
    client = create_app().test_client()
    response = client.post("/api/analyze/sms", json={"text": "  "})
    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_missing_sms_input():
    client = create_app().test_client()
    response = client.post("/api/analyze/sms", json={})
    assert response.status_code == 400


def test_oversized_sms_input():
    client = create_app().test_client()
    response = client.post("/api/analyze/sms", json={"text": "x" * 5001})
    assert response.status_code == 400


def test_sms_response_schema():
    client = create_app().test_client()
    response = client.post(
        "/api/analyze/sms",
        json={"text": "Your KYC is suspended. Verify now at example.com"},
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["ok"] is True
    data = body["data"]
    assert 0 <= data["risk_score"] <= 100
    assert data["risk_level"] in {"Low", "Medium", "High"}
    assert "scam_category" in data
    assert "safe_actions" in data
    assert "uncertainty" in data


def test_malformed_url_handled():
    client = create_app().test_client()
    response = client.post("/api/analyze/url", json={"text": "not a url"})
    assert response.status_code == 200
    body = response.get_json()
    assert body["ok"] is True
    assert 0 <= body["data"]["risk_score"] <= 100


def test_whatsapp_disclosure():
    client = create_app().test_client()
    response = client.post(
        "/api/analyze/whatsapp",
        json={"text": "Hello, are we meeting tomorrow"},
    )
    assert response.status_code == 200
    assert "WhatsApp-specific" in response.get_json()["data"]["whatsapp_training_disclosure"]


def test_metrics_endpoint():
    client = create_app().test_client()
    response = client.get("/api/metrics")
    assert response.status_code == 200
    body = response.get_json()
    assert body["data"]["sms"]["status"] == "executed"
    assert body["data"]["url"]["status"] == "executed"
