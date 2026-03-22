"""Tests for course endpoints."""

from __future__ import annotations


def test_list_courses_unauthenticated(client):
    """Test listing courses without auth returns 401."""
    response = client.get("/api/v1/courses")
    assert response.status_code == 401


def test_create_course_missing_fields(client, auth_headers):
    """Test creating course with missing required fields returns 422."""
    response = client.post(
        "/api/v1/courses",
        json={"title": "Test"},
        headers=auth_headers,
    )
    assert response.status_code == 422
