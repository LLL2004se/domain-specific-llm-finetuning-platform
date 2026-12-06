from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_model_info():
    response = client.get("/model-info")
    assert response.status_code == 200
    assert "backend" in response.json()

def test_predict_returns_schema():
    response = client.post("/predict", json={
        "ticket_id": "T-1",
        "text": "payment_service returns HTTP 500 and customers cannot complete checkout after deployment."
    })
    assert response.status_code == 200
    data = response.json()
    assert data["ticket_id"] == "T-1"
    assert set(data["prediction"]) == {"category", "severity", "affected_component", "summary"}
    assert data["prediction"]["category"] in {"backend", "frontend", "database", "network", "security", "infrastructure"}

def test_rejects_short_text():
    response = client.post("/predict", json={"text": "bad"})
    assert response.status_code == 422

def test_batch_predict():
    response = client.post("/predict/batch", json={"items": [
        {"text": "Database queries time out and the connection pool is exhausted."},
        {"text": "Kubernetes pods repeatedly restart due to memory limits."}
    ]})
    assert response.status_code == 200
    assert len(response.json()) == 2
