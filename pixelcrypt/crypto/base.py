"""CryptoBackend ABC — all cipher backends implement this interface."""
from __future__ import annotations

from abc import ABC, abstractmethod


class CryptoBackend(ABC):
    """A AEAD cipher backend.

    Contract:
      - encrypt() returns nonce(12) + ciphertext + tag (self-contained blob)
      - decrypt() verifies the auth tag; wrong key/corruption → CryptoError
      - key must be exactly 32 bytes (KEY_SIZE)
    """
    name: str = ""

    @abstractmethod
    def encrypt(self, plaintext: bytes, key: bytes) -> bytes:
        """Encrypt → nonce ‖ ciphertext‖tag."""

    @abstractmethod
    def decrypt(self, blob: bytes, key: bytes) -> bytes:
        """Decrypt nonce ‖ ciphertext‖tag → plaintext."""

    @staticmethod
    @abstractmethod
    def derive_key(password: str, keyfile: bytes, salt: bytes, kdf: str = "pbkdf2",
                   iterations: int = 600_000) -> bytes:
        """Derive a 32-byte key from password + optional keyfile + salt."""