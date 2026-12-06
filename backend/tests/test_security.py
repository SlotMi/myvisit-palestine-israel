"""Tests for core security encryption and masking utilities."""

import pytest
from app.core.security import decrypt_json, decrypt_text, encrypt_json, encrypt_text, mask_secret


def test_encrypt_decrypt_text_roundtrip():
    secret = "session_id=abc123; auth_token=xyz789"
    token = encrypt_text(secret)
    assert token != secret
    assert decrypt_text(token) == secret


def test_encrypt_decrypt_json_roundtrip():
    payload = {"cookies": [{"name": "SID", "value": "secret_val"}], "headers": {"User-Agent": "Almunasseq/Android"}}
    token = encrypt_json(payload)
    assert decrypt_json(token) == payload


def test_decrypt_invalid_token_raises():
    with pytest.raises(ValueError):
        decrypt_text("not-a-valid-fernet-token")


def test_mask_secret():
    assert mask_secret("1234567890abcdef", 4) == "1234...cdef"
    assert mask_secret("short", 4) == "*****"
    assert mask_secret("") == ""
