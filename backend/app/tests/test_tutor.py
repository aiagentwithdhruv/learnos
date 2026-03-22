"""Tests for AI tutor endpoints."""

from __future__ import annotations


def test_tutor_conversations_unauthenticated(client):
    """Test listing conversations without auth returns 401."""
    response = client.get("/api/v1/tutor/conversations")
    assert response.status_code == 401


def test_tutor_completion_missing_body(client, student_headers):
    """Test tutor completion with missing body returns 422."""
    response = client.post(
        "/api/v1/tutor/completions",
        json={},
        headers=student_headers,
    )
    assert response.status_code == 422
