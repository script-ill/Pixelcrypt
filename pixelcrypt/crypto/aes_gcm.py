"""AES-256-GCM backend."""
from __future__ import annotations

import os

from pixelcrypt.constants import NONCE_SIZE
from pixelcrypt.crypto.base import CryptoBackend
from pixelcrypt.crypto.kdf import derive_key_argon2, derive_key_pbkdf2
from pixelcrypt.exceptions import CryptoError


class AESGCMBackend(CryptoBackend):
    name = "aes-gcm"

    def encrypt(self, plaintext: bytes, key: bytes) -> bytes:
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        except ImportError as e:
            raise CryptoError("cryptography package required: pip install cryptography") from e
        nonce = os.urandom(NONCE_SIZE)
        return nonce + AESGCM(key).encrypt(nonce, plaintext, None)

    def decrypt(self, blob: bytes, key: bytes) -> bytes:
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        except ImportError as e:
            raise CryptoError("cryptography package required: pip install cryptography") from e
        if len(blob) < NONCE_SIZE + 16:
            raise CryptoError("Ciphertext too short (nonce+tag minimum 28 bytes)")
        try:
            return AESGCM(key).decrypt(blob[:NONCE_SIZE], blob[NONCE_SIZE:], None)
        except Exception as e:
            raise CryptoError("Decryption failed — wrong password or corrupted data") from e

    @staticmethod
    def derive_key(password: str, keyfile: bytes, salt: bytes,
                   kdf: str = "pbkdf2", iterations: int = 600_000) -> bytes:
        if kdf == "argon2":
            return derive_key_argon2(password, keyfile, salt)
        return derive_key_pbkdf2(password, keyfile, salt, iterations)


class Argon2AESGCMBackend(AESGCMBackend):
    """Same AES-GCM cipher; advertises Argon2id as the default KDF."""
    name = "aes-gcm-argon2"