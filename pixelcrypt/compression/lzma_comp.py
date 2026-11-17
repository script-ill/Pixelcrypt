"""LZMA2 (.xz) compressor — best ratio, slower; ideal for large binary payloads."""
from __future__ import annotations

import lzma

from pixelcrypt.compression.base import Compressor
from pixelcrypt.exceptions import CompressionError


class LZMACompressor(Compressor):
    name = "lzma"
    extension_hint = ".xz"

    def compress(self, data: bytes, level: int = 9) -> bytes:
        try:
            return lzma.compress(data, format=lzma.FORMAT_XZ,
                                 preset=min(level, 9))
        except lzma.LZMAError as e:
            raise CompressionError(f"lzma compression failed: {e}") from e

    def decompress(self, data: bytes) -> bytes:
        try:
            return lzma.decompress(data)
        except lzma.LZMAError as e:
            raise CompressionError(f"lzma decompression failed: {e}") from e