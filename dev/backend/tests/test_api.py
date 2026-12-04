from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

Base.metadata.create_all(bind=engine)
client = TestClient(app)


def create_account(label: str):
    email = f"{label}-{uuid4().hex[:10]}@example.test"
    response = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": "Correct-Horse-Battery-42!", "workspace_name": f"{label} workspace"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def auth_headers(account):
    return {"Authorization": f"Bearer {account['access_token']}"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.headers["x-content-type-options"] == "nosniff"


def test_agent_api_requires_authentication():
    assert client.get("/api/v1/agents").status_code == 401
    assert client.post("/api/v1/agents", json={"name": "Protected Agent"}).status_code == 401


def test_signup_login_and_agent_crud():
    account = create_account("agent-test")
    headers = auth_headers(account)
    created = client.post(
        "/api/v1/agents",
        headers=headers,
        json={"name": "Telugu Demo Agent", "language": "te-IN", "industry": "general"},
    )
    assert created.status_code == 201, created.text
    assert created.json()["tenant_id"] == account["workspace"]["id"]

    listed = client.get("/api/v1/agents", headers=headers)
    assert listed.status_code == 200
    assert any(agent["id"] == created.json()["id"] for agent in listed.json())

    fetched = client.get(f"/api/v1/agents/{created.json()['id']}", headers=headers)
    assert fetched.status_code == 200

    login = client.post(
        "/api/v1/auth/login",
        json={"email": account["user"]["email"], "password": "Correct-Horse-Battery-42!"},
    )
    assert login.status_code == 200
    assert login.json()["user"]["email"] == account["user"]["email"]


def test_workspace_isolation_hides_other_workspace_agents():
    first = create_account("first")
    second = create_account("second")
    created = client.post(
        "/api/v1/agents",
        headers=auth_headers(first),
        json={"name": "Private Workspace Agent"},
    )
    assert created.status_code == 201

    other_list = client.get("/api/v1/agents", headers=auth_headers(second))
    assert other_list.status_code == 200
    assert all(agent["id"] != created.json()["id"] for agent in other_list.json())

    other_get = client.get(
        f"/api/v1/agents/{created.json()['id']}",
        headers=auth_headers(second),
    )
    assert other_get.status_code == 404


def test_reject_unsupported_language():
    account = create_account("language-test")
    response = client.post(
        "/api/v1/agents",
        headers=auth_headers(account),
        json={"name": "Unsupported Language", "language": "fr-FR"},
    )
    assert response.status_code == 422


def test_duplicate_signup_is_rejected():
    account = create_account("duplicate")
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": account["user"]["email"],
            "password": "Correct-Horse-Battery-42!",
            "workspace_name": "Duplicate workspace",
        },
    )
    assert response.status_code == 409
