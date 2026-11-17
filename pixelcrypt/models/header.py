"""StegoHeader v2 — self-describing binary header.

Layout (big-endian):
    MAGIC(4) | VERSION(1) | FLAGS(1) | META_LEN(2) | CRC32(4) | PAYLOAD_LEN(4)
    META (JSON) | PAYLOAD

Meta records method/cipher/kdf/compression — decode never has to guess.
CRC32 covers the payload; verified on unpack.
"""
from __future__ import annotations

import json
import struct
import time
import zlib
from typing import Dict, Optional, Tuple

from pixelcrypt.constants import (MAGIC, VERSION, HEADER_FIXED_SIZE,
                                  FLAG_ENCRYPTED, FLAG_COMPRESSED,
                                  FLAG_META_ENCRYPTED)
from pixelcrypt.exceptions import HeaderError


class StegoHeader:
    def __init__(self, method: str, encrypted: bool, compressed: bool,
                 cipher: str, kdf: str, compression: str = "zlib",
                 meta_encrypted: bool = False, meta: Optional[Dict] = None,
                 payload_len: int = 0):
        self.method = method
        self.encrypted = encrypted
        self.compressed = compressed
        self.cipher = cipher
        self.kdf = kdf
        self.compression = compression
        self.meta_encrypted = meta_encrypted
        self.meta: Dict = meta or {}
        self.payload_len = payload_len

    # ── Serialize ──
    def pack(self, payload: bytes, encrypt_meta_fn=None) -> bytes:
        self.payload_len = len(payload)
        self.meta.update({
            "method": self.method,
            "cipher": self.cipher,
            "kdf": self.kdf,
            "compression": self.compression,
            "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "payload_len": self.payload_len,
        })
        meta_bytes = json.dumps(self.meta, separators=(",", ":")).encode("utf-8")
        if self.meta_encrypted and encrypt_meta_fn:
            meta_bytes = encrypt_meta_fn(meta_bytes)
        if len(meta_bytes) > 0xFFFF:
            raise HeaderError("Metadata too large for header (max 65535 bytes)")

        flags = 0
        if self.encrypted:     flags |= FLAG_ENCRYPTED
        if self.compressed:    flags |= FLAG_COMPRESSED
        if self.meta_encrypted: flags |= FLAG_META_ENCRYPTED

        crc = zlib.crc32(payload) & 0xFFFFFFFF
        fixed = struct.pack("!IBBHII", MAGIC, VERSION, flags,
                            len(meta_bytes), crc, self.payload_len)
        return fixed + meta_bytes + payload

    # ── Deserialize ──
    @staticmethod
    def unpack(blob: bytes, decrypt_meta_fn=None) -> Tuple["StegoHeader", bytes]:
        if len(blob) < HEADER_FIXED_SIZE:
            raise HeaderError(f"Blob too short for header: {len(blob)} bytes")
        magic, ver, flags, mlen, crc, plen = struct.unpack("!IBBHII", blob[:HEADER_FIXED_SIZE])
        if magic != MAGIC:
            raise HeaderError(f"Bad magic 0x{magic:08X} — not a PixelCrypt v5 payload")
        if ver != VERSION:
            raise HeaderError(f"Unsupported header version {ver} (expected {VERSION})")

        meta_raw = blob[HEADER_FIXED_SIZE:HEADER_FIXED_SIZE + mlen]
        meta_encrypted = bool(flags & FLAG_META_ENCRYPTED)
        if meta_encrypted:
            if not decrypt_meta_fn:
                raise HeaderError("Header metadata is encrypted — password required")
            meta_raw = decrypt_meta_fn(meta_raw)

        try:
            meta = json.loads(meta_raw.decode("utf-8"))
        except Exception as e:
            raise HeaderError(f"Corrupt metadata (wrong password?): {e}") from e

        payload = blob[HEADER_FIXED_SIZE + mlen: HEADER_FIXED_SIZE + mlen + plen]
        actual = zlib.crc32(payload) & 0xFFFFFFFF
        if actual != crc:
            raise HeaderError(f"Payload CRC32 mismatch: stored {crc:08X} ≠ computed {actual:08X}")

        return StegoHeader(
            method=meta.get("method", "lsb"),
            encrypted=bool(flags & FLAG_ENCRYPTED),
            compressed=bool(flags & FLAG_COMPRESSED),
            cipher=meta.get("cipher", "aes-gcm"),
            kdf=meta.get("kdf", "pbkdf2"),
            compression=meta.get("compression", "zlib"),
            meta_encrypted=meta_encrypted,
            meta=meta,
            payload_len=plen,
        ), payload