from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_returns_ok() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_question_validation_rejects_too_short_input() -> None:
    client = TestClient(app)

    response = client.post("/api/v1/ask", json={"question": "hi"})

    assert response.status_code == 422
