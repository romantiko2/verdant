from app.core.config import settings
from app.services import google
from conftest import client


def test_register_login_and_me():
    email = "student1@example.com"
    registered = client.post(
        "/api/auth/register",
        json={"email": email, "password": "secret123", "full_name": "Juan Dela Cruz"},
    )
    assert registered.status_code == 201, registered.text
    token = registered.json()["access_token"]

    duplicate = client.post(
        "/api/auth/register",
        json={"email": email, "password": "secret123", "full_name": "Juan Dela Cruz"},
    )
    assert duplicate.status_code == 409

    wrong = client.post("/api/auth/login", json={"email": email, "password": "wrong"})
    assert wrong.status_code == 401

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == email


def test_google_sign_in_creates_user(monkeypatch):
    email = "google-user@example.com"
    monkeypatch.setattr(settings, "google_client_id", "test-google-client-id")
    monkeypatch.setattr(
        google.id_token,
        "verify_oauth2_token",
        lambda *args, **kwargs: {
            "email": email,
            "email_verified": True,
            "name": "Google User",
            "sub": "google-user-id",
        },
    )

    response = client.post("/api/auth/google", json={"id_token": "dummy-google-token"})
    assert response.status_code == 200, response.text
    assert response.json()["user"]["email"] == email
    assert response.json()["access_token"]
