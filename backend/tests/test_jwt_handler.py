"""Unit tests for JWT authentication helper."""

import sys
from datetime import timedelta
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from auth.jwt_handler import create_access_token, decode_access_token


def test_missing_secret_raises_runtime_error(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        create_access_token({"sub": "user@example.com"})


def test_token_round_trip(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "unit-test-secret-key-not-for-prod")
    token = create_access_token({"sub": "user@example.com", "role": "user"})
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "user@example.com"
    assert payload["role"] == "user"


def test_expired_token_returns_none(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "unit-test-secret-key-not-for-prod")
    token = create_access_token({"sub": "user@example.com"}, expires_delta=timedelta(seconds=-10))
    assert decode_access_token(token) is None


def test_wrong_secret_returns_none(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "secret-one")
    token = create_access_token({"sub": "user@example.com"})
    monkeypatch.setenv("JWT_SECRET_KEY", "secret-two")
    assert decode_access_token(token) is None
