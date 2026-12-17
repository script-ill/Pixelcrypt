"""Crypto layer — pluggable AEAD backends + KDF."""
from pixelcrypt.crypto.aes_gcm import AESGCMBackend, Argon2AESGCMBackend
from pixelcrypt.crypto.base import CryptoBackend
from pixelcrypt.crypto.chacha20 import ChaChaBackend
from pixelcrypt.crypto.kdf import derive_key, derive_key_argon2, derive_key_pbkdf2
from pixelcrypt.crypto.keygen import generate_keyfile, generate_password, load_keyfile

CRYPTO_BACKENDS: dict[str, CryptoBackend] = {}


def register_crypto(backend: CryptoBackend) -> None:
    """Register (or replace) a backend by its .name."""
    if not backend.name:
        raise ValueError("Backend must define a non-empty .name")
    CRYPTO_BACKENDS[backend.name] = backend


def get_backend(name: str) -> CryptoBackend:
    try:
        return CRYPTO_BACKENDS[name]
    except KeyError:
        from pixelcrypt.exceptions import CryptoError
        known = ", ".join(sorted(CRYPTO_BACKENDS)) or "<none>"
        raise CryptoError(f"Unknown cipher backend {name!r}. Available: {known}") from None


# Register built-ins
for _cls in (AESGCMBackend, ChaChaBackend, Argon2AESGCMBackend):
    register_crypto(_cls())

__all__ = [
    "CRYPTO_BACKENDS",
    "AESGCMBackend",
    "Argon2AESGCMBackend",
    "ChaChaBackend",
    "CryptoBackend",
    "derive_key",
    "derive_key_argon2",
    "derive_key_pbkdf2",
    "generate_keyfile",
    "generate_password",
    "get_backend",
    "load_keyfile",
    "register_crypto",
]