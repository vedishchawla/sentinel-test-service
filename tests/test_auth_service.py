import pytest
from src.auth import AuthService


def test_parse_auth_header_valid_token():
    """should fix the original bug: valid Bearer header returns token dict"""
    service = AuthService()
    result = service.parse_auth_header("Bearer abc123")
    assert result == {"token": "abc123", "valid": True}


def test_parse_auth_header_missing_header():
    """should handle missing header: None raises ValueError"""
    service = AuthService()
    with pytest.raises(ValueError) as exc:
        service.parse_auth_header(None)
    assert "Authorization header missing" in str(exc.value)


def test_parse_auth_header_malformed_format():
    """should handle malformed header format: only token type raises ValueError"""
    service = AuthService()
    with pytest.raises(ValueError) as exc:
        service.parse_auth_header("Bearer")
    assert "Invalid Authorization header format" in str(exc.value)


def test_parse_auth_header_non_bearer_token():
    """should reject non‑Bearer token types: raises ValueError"""
    service = AuthService()
    with pytest.raises(ValueError) as exc:
        service.parse_auth_header("Token abc123")
    assert "Only Bearer tokens are supported" in str(exc.value)
