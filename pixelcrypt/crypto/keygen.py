"""Keyfile & password generation utilities."""
from __future__ import annotations

import secrets
from pathlib import Path

from pixelcrypt.exceptions import CryptoError


def generate_keyfile(path: str, size: int = 64) -> bytes:
    """Generate a random keyfile (raw secret material to mix into KDF).

    Store this file separately from the password — two-factor secret.
    """
    if size < 16:
        raise CryptoError("Keyfile must be at least 16 bytes")
    data = secrets.token_bytes(size)
    Path(path).write_bytes(data)
    return data


def generate_password(length: int = 24, symbols: bool = True) -> str:
    """Cryptographically secure random password."""
    import string
    alphabet = string.ascii_letters + string.digits
    if symbols:
        alphabet += "!@#$%^&*()-_=+[]{};:,.?"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def load_keyfile(path: str) -> bytes:
    """Load keyfile bytes; raise if missing or empty."""
    p = Path(path)
    if not p.is_file():
        raise CryptoError(f"Keyfile not found: {path}")
    data = p.read_bytes()
    if not data:
        raise CryptoError(f"Keyfile is empty: {path}")
    return data