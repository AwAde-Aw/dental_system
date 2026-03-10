"""
AES-GCM field encryption helpers.
"""
import base64
import hashlib
import os
from django.conf import settings

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception:  # pragma: no cover - graceful fallback if dependency missing
    AESGCM = None


_PREFIX = "aesgcm:"


def _build_key():
    secret = getattr(settings, "AES_SECRET_KEY", "") or ""
    if not secret:
        return None
    return hashlib.sha256(secret.encode("utf-8")).digest()


def encrypt_text(text):
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    if not text:
        return ""
    if text.startswith(_PREFIX):
        return text
    key = _build_key()
    if AESGCM is None or key is None:
        return text
    nonce = os.urandom(12)
    cipher = AESGCM(key).encrypt(nonce, text.encode("utf-8"), None)
    payload = base64.urlsafe_b64encode(nonce + cipher).decode("utf-8")
    return _PREFIX + payload


def decrypt_text(text):
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    if not text or not text.startswith(_PREFIX):
        return text
    key = _build_key()
    if AESGCM is None or key is None:
        return text
    try:
        payload = text[len(_PREFIX):]
        raw = base64.urlsafe_b64decode(payload.encode("utf-8"))
        nonce, cipher = raw[:12], raw[12:]
        plain = AESGCM(key).decrypt(nonce, cipher, None)
        return plain.decode("utf-8")
    except Exception:
        return text
