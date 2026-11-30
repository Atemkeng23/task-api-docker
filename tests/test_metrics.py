from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_metrics_endpoint_exposes_request_counter():
    client.get("/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert 'http_requests_total{method="GET",route="/health",status="200"}' in response.text

def test_unknown_urls_do_not_create_new_series():
    client.get("/some/random/path/123")
    response = client.get("/metrics")
    assert 'route="unmatched"' in response.text
    