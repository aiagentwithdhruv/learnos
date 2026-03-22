"""Test fixtures for LearnOS backend."""

from __future__ import annotations

import os
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

# Set test environment variables before importing app
os.environ.setdefault("SUPABASE_URL", "https://test.supabase.co")
os.environ.setdefault("SUPABASE_ANON_KEY", "test-anon-key")
os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "test-service-key")
os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost/test")
os.environ.setdefault("OPENAI_API_KEY", "sk-test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379")
os.environ.setdefault("JWT_SECRET", "test-jwt-secret-key-for-testing")
os.environ.setdefault("APP_ENV", "development")


@pytest.fixture
def app():
    """Create test FastAPI app."""
    from app.main import app
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def auth_headers():
    """Create auth headers with a test JWT."""
    from jose import jwt
    from datetime import datetime, timedelta, timezone

    payload = {
        "sub": "test-user-id",
        "auth_id": "test-auth-id",
        "email": "test@example.com",
        "role": "admin",
        "organization_id": "test-org-id",
        "display_name": "Test User",
        "type": "access",
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    token = jwt.encode(payload, "test-jwt-secret-key-for-testing", algorithm="HS256")
    return {
        "Authorization": f"Bearer {token}",
        "X-Organization-Id": "test-org-id",
    }


@pytest.fixture
def student_headers():
    """Create auth headers for a student."""
    from jose import jwt
    from datetime import datetime, timedelta, timezone

    payload = {
        "sub": "test-student-id",
        "auth_id": "test-student-auth-id",
        "email": "student@example.com",
        "role": "student",
        "organization_id": "test-org-id",
        "display_name": "Test Student",
        "type": "access",
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    token = jwt.encode(payload, "test-jwt-secret-key-for-testing", algorithm="HS256")
    return {
        "Authorization": f"Bearer {token}",
        "X-Organization-Id": "test-org-id",
    }
