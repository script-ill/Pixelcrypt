"""ChaCha20-Poly1305 backend — constant-time software cipher,
preferred on systems without AES hardware acceleration."""
from __future__ import annotations

import os

from pixelcrypt.constants import NONCE_SIZE
from pixelcrypt.crypto.base import CryptoBackend
from pixelcrypt.crypto.kdf import derive_key_pbkdf2
from pixelcrypt.exceptions import CryptoError


class ChaChaBackend(CryptoBackend):
    name = "chacha20"

    def encrypt(self, plaintext: bytes, key: bytes) -> bytes:
        try:
            from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
        except ImportError as e:
            raise CryptoError("cryptography package required: pip install cryptography") from e
        nonce = os.urandom(NONCE_SIZE)
        return nonce + ChaCha20Poly1305(key).encrypt(nonce, plaintext, None)

    def decrypt(self, blob: bytes, key: bytes) -> bytes:
        try:
            from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
        except ImportError as e:
            raise CryptoError("cryptography package required: pip install cryptography") from e
        if len(blob) < NONCE_SIZE + 16:
            raise CryptoError("Ciphertext too short (nonce+tag minimum 28 bytes)")
        try:
            return ChaCha20Poly1305(key).decrypt(blob[:NONCE_SIZE], blob[NONCE_SIZE:], None)
        except Exception as e:
            raise CryptoError("Decryption failed — wrong password or corrupted data") from e

    @staticmethod
    def derive_key(password: str, keyfile: bytes, salt: bytes,
                   kdf: str = "pbkdf2", iterations: int = 600_000) -> bytes:
        # SHA-512 variant pairs naturally with ChaCha's 512-bit design lineage
        return derive_key_pbkdf2(password, keyfile, salt, iterations,
                                 hash_name="sha512")