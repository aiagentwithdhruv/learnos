"""Tests for auth endpoints."""

from __future__ import annotations


def test_health_check(client):
    """Test basic health check returns 200."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "timestamp" in data


def test_login_missing_body(client):
    """Test login with missing body returns 422."""
    response = client.post("/api/v1/auth/login", json={})
    assert response.status_code == 422


def test_signup_missing_body(client):
    """Test signup with missing body returns 422."""
    response = client.post("/api/v1/auth/signup", json={})
    assert response.status_code == 422


def test_me_unauthenticated(client):
    """Test /me without token returns 401."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
