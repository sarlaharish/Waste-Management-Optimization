from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "wastewise"


def test_login_endpoint_returns_role_based_profile() -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "john", "password": "citizen123"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["user"]["role"] == "citizen"
    assert payload["user"]["name"] == "John Carter"
