"""Shared pytest fixtures."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

# Make `backend/` importable as the package root for tests run from anywhere.
BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

# Provide deterministic test settings BEFORE importing the app.
os.environ.setdefault("ANTHROPIC_API_KEY", "test-key")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:3000")


@pytest.fixture
def client():
    """Synchronous TestClient covering /health, /mcp and /api/chat."""
    from fastapi.testclient import TestClient

    from server import app
    from config import get_settings

    get_settings.cache_clear()  # type: ignore[attr-defined]
    with TestClient(app) as c:
        yield c
