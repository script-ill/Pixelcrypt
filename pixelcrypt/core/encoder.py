"""PixelCrypt encoding pipeline."""

from __future__ import annotations

import os
from dataclasses import dataclass

from pixelcrypt.compression import get_compressor
from pixelcrypt.config import Config
from pixelcrypt.constants import SALT_SIZE
from pixelcrypt.crypto import get_backend
from pixelcrypt.crypto.kdf import derive_key
from pixelcrypt.crypto.keygen import load_keyfile
from pixelcrypt.exceptions import CapacityError
from pixelcrypt.methods import get_method
from pixelcrypt.models.header import StegoHeader


@dataclass
class EncodeResult:
    output: str
    header: StegoHeader
    payload_bytes: int
    capacity_used_pct: float
    method: str


def encode(cover: str, payload: bytes, output: str, cfg: Config,
           show_pipeline: bool | None = None) -> EncodeResult:
    method = get_method(cfg.method)
    processed = payload
    encrypted = cfg.has_secret

    if cfg.compress:
        processed = get_compressor(cfg.compression).compress(processed)

    if encrypted:
        salt = os.urandom(SALT_SIZE)
        keyfile = load_keyfile(cfg.keyfile) if cfg.keyfile else b""
        key = derive_key(cfg.password, keyfile, salt, cfg.kdf, cfg.kdf_iters)
        backend = get_backend(cfg.cipher)
        processed = salt + backend.encrypt(processed, key)

    header = StegoHeader(
        method=cfg.method,
        encrypted=encrypted,
        compressed=cfg.compress,
        cipher=cfg.cipher,
        kdf=cfg.kdf,
        compression=cfg.compression,
        meta_encrypted=cfg.meta_encrypted,
    )
    blob = header.pack(processed)
    bits = [int(bit) for byte in blob for bit in f"{byte:08b}"]

    capacity = method.capacity_bits(cover)
    if len(bits) > capacity:
        raise CapacityError(
            f"Payload needs {len(bits)} bits, cover holds {capacity}"
        )

    method.embed(cover, bits, cfg, output)
    return EncodeResult(
        output=output,
        header=header,
        payload_bytes=len(payload),
        capacity_used_pct=(len(bits) / capacity * 100.0) if capacity else 0.0,
        method=cfg.method,
    )
