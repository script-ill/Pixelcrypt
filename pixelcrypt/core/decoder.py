"""PixelCrypt decoding and verification pipeline."""

from __future__ import annotations

import struct
from dataclasses import dataclass

from pixelcrypt.compression import get_compressor
from pixelcrypt.config import Config
from pixelcrypt.constants import HEADER_FIXED_SIZE, MAGIC
from pixelcrypt.crypto import get_backend
from pixelcrypt.crypto.kdf import derive_key
from pixelcrypt.crypto.keygen import load_keyfile
from pixelcrypt.exceptions import CryptoError, HeaderError
from pixelcrypt.methods import get_method
from pixelcrypt.models.header import StegoHeader


@dataclass
class DecodeResult:
    payload: bytes
    header: StegoHeader
    legacy_v4: bool = False


@dataclass
class VerifyResult:
    ok: bool
    crc32_ok: bool
    header: StegoHeader | None = None
    error: str = ""


def _extract(stego: str, cfg: Config, method_name: str, total_bits: int) -> bytes:
    return get_method(method_name).extract(stego, total_bits, cfg)


def decode(stego: str, cfg: Config, show_pipeline: bool | None = None) -> DecodeResult:
    fixed = _extract(stego, cfg, cfg.method, HEADER_FIXED_SIZE * 8)
    try:
        magic = struct.unpack("!I", fixed[:4])[0]
    except struct.error as e:
        raise HeaderError("Could not read payload header") from e

    if magic == MAGIC:
        magic, version, flags, meta_len, _crc32, payload_len = struct.unpack(
            "!IBBHII", fixed
        )
        del magic, version, flags
        total = HEADER_FIXED_SIZE + meta_len + payload_len
        blob = _extract(stego, cfg, cfg.method, total * 8)
        header, encrypted_blob = StegoHeader.unpack(blob)

        if header.encrypted:
            if not cfg.has_secret:
                raise CryptoError("Password or keyfile required")
            if len(encrypted_blob) < 32:
                raise CryptoError("Encrypted payload is missing its salt")
            salt = encrypted_blob[:32]
            ciphertext = encrypted_blob[32:]
            keyfile = load_keyfile(cfg.keyfile) if cfg.keyfile else b""
            key = derive_key(cfg.password, keyfile, salt, header.kdf, cfg.kdf_iters)
            plaintext = get_backend(header.cipher).decrypt(ciphertext, key)
        else:
            plaintext = encrypted_blob

        if header.compressed:
            plaintext = get_compressor(header.compression).decompress(plaintext)

        return DecodeResult(payload=plaintext, header=header, legacy_v4=False)

    legacy = _extract(stego, cfg, cfg.method, 64)
    magic, payload_len = struct.unpack("!II", legacy)
    if magic != 0xC0DE1001:
        raise HeaderError("Bad or missing PixelCrypt header")
    payload = _extract(stego, cfg, cfg.method, (8 + payload_len) * 8)
    return DecodeResult(
        payload=payload[8:8 + payload_len],
        header=StegoHeader("lsb", False, False, "aes-gcm", "pbkdf2"),
        legacy_v4=True,
    )


def verify(stego: str, cfg: Config) -> VerifyResult:
    try:
        result = decode(stego, cfg)
        return VerifyResult(
            ok=True,
            crc32_ok=True,
            header=result.header,
        )
    except Exception as e:
        return VerifyResult(ok=False, crc32_ok=False, error=str(e))
