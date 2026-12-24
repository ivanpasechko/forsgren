from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_work():
    response = client.get("/api/work")
    assert response.status_code == 200
    assert response.headers["X-Request-ID"]

def test_failure(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    assert client.get("/api/work?fail=true").status_code == 503
    assert 'forsgren_requests_total{status="503"}' in client.get("/metrics").text

def test_disabled(monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "false")
    assert client.get("/api/work?fail=true").status_code == 403

def test_delay_limit():
    assert client.get("/api/work?delay_ms=2001").status_code == 422
