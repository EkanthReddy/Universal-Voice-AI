from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_list_agent():
    created = client.post(
        "/api/v1/agents",
        json={"name": "Telugu Demo Agent", "language": "te-IN", "industry": "general"},
    )
    assert created.status_code == 201
    assert created.json()["language"] == "te-IN"

    listed = client.get("/api/v1/agents")
    assert listed.status_code == 200
    assert any(agent["id"] == created.json()["id"] for agent in listed.json())


def test_reject_unsupported_language():
    response = client.post(
        "/api/v1/agents",
        json={"name": "Unsupported Language", "language": "fr-FR"},
    )
    assert response.status_code == 422
