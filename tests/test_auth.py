"""Health check, registration, login and token handling."""

from conftest import PASSWORD, unique_email
from helpers import error_fields


def test_health_endpoint_reports_healthy(anon):
    response = anon.get("/health")
    assert response.status_code == 200
    assert response.text == "Healthy"


def test_api_rejects_requests_without_a_token(anon):
    assert anon.get("/api/projects").status_code == 401


def test_api_rejects_a_forged_token(anon):
    response = anon.get("/api/projects", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401


def test_login_returns_bearer_tokens(alice):
    tokens = alice.login(alice.email, PASSWORD)
    assert tokens["tokenType"] == "Bearer"
    assert tokens["accessToken"] and tokens["refreshToken"]
    assert tokens["expiresIn"] > 0


def test_login_with_wrong_password_is_rejected(anon, alice):
    response = anon.post("/api/auth/login", json={"email": alice.email, "password": "Wrong-passw0rd"})
    assert response.status_code == 401


def test_register_rejects_a_weak_password(anon):
    response = anon.post("/api/auth/register", json={"email": unique_email("weak"), "password": "short"})
    assert response.status_code == 400
    assert "passwordtooshort" in error_fields(response)


def test_refresh_token_issues_a_new_access_token(alice):
    tokens = alice.login(alice.email, PASSWORD)
    response = alice.post("/api/auth/refresh", json={"refreshToken": tokens["refreshToken"]})
    assert response.status_code == 200, response.text
    assert response.json()["accessToken"]
