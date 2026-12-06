"""Fernet (AES-256) encryption helpers for cookies, tokens, and proxy credentials."""

import json
from typing import Any
from cryptography.fernet import Fernet, InvalidToken
from app.core.config import settings


def _get_fernet() -> Fernet:
    return Fernet(settings.ENCRYPTION_KEY.encode("utf-8"))


def encrypt_text(plaintext: str) -> str:
    """Encrypt a UTF-8 string and return a URL-safe base64 token."""
    if not plaintext:
        return ""
    return _get_fernet().encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_text(ciphertext: str) -> str:
    """Decrypt a Fernet token back to a UTF-8 string."""
    if not ciphertext:
        return ""
    try:
        return _get_fernet().decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Unable to decrypt stored secret; invalid key or corrupted data.") from exc


def encrypt_json(payload: Any) -> str:
    """Serialize any JSON-compatible object and encrypt it."""
    return encrypt_text(json.dumps(payload, ensure_ascii=False))


def decrypt_json(ciphertext: str) -> Any:
    """Decrypt and deserialize a JSON payload."""
    raw = decrypt_text(ciphertext)
    if not raw:
        return None
    return json.loads(raw)


def mask_secret(value: str, visible_chars: int = 4) -> str:
    """Return a masked representation safe for API responses and logs."""
    if not value:
        return ""
    if len(value) <= visible_chars * 2:
        return "*" * len(value)
    return f"{value[:visible_chars]}...{value[-visible_chars:]}"
