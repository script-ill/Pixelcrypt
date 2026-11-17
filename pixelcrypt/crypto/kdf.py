"""Key derivation: PBKDF2-HMAC-SHA256/SHA512 and Argon2id (optional),
with optional keyfile mixing (HMAC-bound so keyfile order matters)."""
from __future__ import annotations

import hashlib
import hmac

from pixelcrypt.constants import KEY_SIZE
from pixelcrypt.exceptions import CryptoError


def _mix_material(password: str, keyfile: bytes) -> bytes:
    """Bind password and keyfile in order-sensitive way.

    HMAC(password_key, keyfile) prevents concat-reordering and length-extension
    ambiguities when both secrets are present.
    """
    pw_bytes = password.encode("utf-8")
    if not keyfile:
        return pw_bytes
    return hmac.new(pw_bytes, keyfile, hashlib.sha256).digest()


def derive_key_pbkdf2(password: str, keyfile: bytes, salt: bytes,
                      iterations: int = 600_000,
                      hash_name: str = "sha256") -> bytes:
    """PBKDF2-HMAC key derivation. SHA256 default; chacha backend may use sha512."""
    material = _mix_material(password, keyfile)
    return hashlib.pbkdf2_hmac(hash_name, material, salt, iterations, dklen=KEY_SIZE)


def derive_key_argon2(password: str, keyfile: bytes, salt: bytes,
                      iterations: int = 3) -> bytes:
    """Argon2id (memory-hard). Falls back to PBKDF2 if argon2-cffi missing."""
    try:
        from argon2.low_level import Type, hash_secret_raw
    except ImportError:
        # graceful fallback — log once at caller level
        return derive_key_pbkdf2(password, keyfile, salt, iterations=600_000)

    material = _mix_material(password, keyfile)
    return hash_secret_raw(
        material, salt,
        time_cost=iterations,        # 3 passes default
        memory_cost=262144,          # 256 MiB
        parallelism=4,
        hash_len=KEY_SIZE,
        type=Type.ID,
    )


def derive_key(password: str, keyfile: bytes, salt: bytes, kdf: str = "pbkdf2",
               iterations: int = 600_000) -> bytes:
    """Dispatch on KDF name. Unknown names raise CryptoError."""
    if kdf == "pbkdf2":
        return derive_key_pbkdf2(password, keyfile, salt, iterations)
    if kdf == "argon2":
        return derive_key_argon2(password, keyfile, salt)
    raise CryptoError(f"Unknown KDF: {kdf!r} (expected pbkdf2|argon2)")


def verify_key_strength(password: str) -> tuple[bool, list[str]]:
    """Cheap password strength heuristic → (ok, warnings)."""
    warnings = []
    if len(password) < 12:
        warnings.append("password shorter than 12 characters")
    if password.isalpha():
        warnings.append("no digits or symbols")
    if password.lower() == password:
        warnings.append("no uppercase characters")
    return (not warnings, warnings)