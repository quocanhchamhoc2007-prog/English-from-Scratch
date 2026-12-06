from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt

from app.core.config import get_settings


@pytest.mark.asyncio
async def test_register_and_login_flow(client):
    res = await client.post(
        "/api/auth/register",
        json={
            "username": "new_student",
            "email": "student@example.com",
            "password": "Password123",
            "confirm_password": "Password123",
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["user"]["username"] == "new_student"
    assert "access_token" in data
    assert "refresh_token" in data

    # Duplicate email
    dup_email = await client.post(
        "/api/auth/register",
        json={
            "username": "other_name",
            "email": "student@example.com",
            "password": "Password123",
            "confirm_password": "Password123",
        },
    )
    assert dup_email.status_code == 409

    # Duplicate username
    dup_user = await client.post(
        "/api/auth/register",
        json={
            "username": "new_student",
            "email": "other@example.com",
            "password": "Password123",
            "confirm_password": "Password123",
        },
    )
    assert dup_user.status_code == 409

    # Login by username & email
    login_ok = await client.post(
        "/api/auth/login",
        json={"identifier": "new_student", "password": "Password123"},
    )
    assert login_ok.status_code == 200

    # Wrong password
    login_bad = await client.post(
        "/api/auth/login",
        json={"identifier": "new_student", "password": "WrongPassword1"},
    )
    assert login_bad.status_code == 401


@pytest.mark.asyncio
async def test_refresh_and_logout_revocation(client):
    login_res = await client.post(
        "/api/auth/login",
        json={"identifier": "learner1", "password": "LearnerPass1"},
    )
    assert login_res.status_code == 200
    tokens = login_res.json()

    refresh_res = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refresh_res.status_code == 200
    new_tokens = refresh_res.json()

    # Old refresh token must be revoked after rotation
    reuse_old = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert reuse_old.status_code == 401

    # Logout revokes current refresh token
    logout_res = await client.post(
        "/api/auth/logout",
        json={"refresh_token": new_tokens["refresh_token"]},
        headers={"Authorization": f"Bearer {new_tokens['access_token']}"},
    )
    assert logout_res.status_code == 200

    after_logout = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": new_tokens["refresh_token"]},
    )
    assert after_logout.status_code == 401


@pytest.mark.asyncio
async def test_token_security_and_rbac(client, learner_headers, admin_headers):
    # Unauthenticated
    no_auth = await client.get("/api/dashboard")
    assert no_auth.status_code == 401

    # Expired token
    settings = get_settings()
    expired_token = jwt.encode(
        {
            "sub": "1",
            "role": "USER",
            "type": "access",
            "exp": int((datetime.now(timezone.utc) - timedelta(minutes=5)).timestamp()),
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    exp_res = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert exp_res.status_code == 401

    # USER accessing ADMIN endpoint -> 403
    user_to_admin = await client.get("/api/admin/dashboard", headers=learner_headers)
    assert user_to_admin.status_code == 403

    # ADMIN accessing ADMIN endpoint -> 200
    admin_ok = await client.get("/api/admin/dashboard", headers=admin_headers)
    assert admin_ok.status_code == 200
