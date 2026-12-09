"""Tests for user registration, duplicate email handling, login, JWT auth, and profile updates."""


def test_register_login_and_profile(client):
    reg_payload = {
        "full_name": "Ananya Verma",
        "email": "ananya@example.com",
        "password": "Password123",
        "confirm_password": "Password123",
        "role": "recruiter",
    }
    res = client.post("/api/auth/register", json=reg_payload)
    assert res.status_code == 201
    data = res.json()
    assert "access_token" in data
    assert data["user"]["email"] == "ananya@example.com"
    assert data["user"]["role"] == "recruiter"
    assert "password_hash" not in data["user"]

    # Duplicate email handling
    dup = client.post("/api/auth/register", json=reg_payload)
    assert dup.status_code == 409

    # Invalid login credentials
    bad_login = client.post("/api/auth/login", json={"email": "ananya@example.com", "password": "WrongPassword1"})
    assert bad_login.status_code == 401

    # Valid login
    login_res = client.post("/api/auth/login", json={"email": "ananya@example.com", "password": "Password123"})
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    # Protected route without token
    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    # Protected route with token
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["full_name"] == "Ananya Verma"

    # Update profile
    upd = client.put(
        "/api/users/profile",
        json={"full_name": "Ananya V. Sharma", "role": "candidate"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert upd.status_code == 200
    assert upd.json()["full_name"] == "Ananya V. Sharma"
    assert upd.json()["role"] == "candidate"
