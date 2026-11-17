"""zlib (DEFLATE) compressor — the v4 default, universally available."""
from __future__ import annotations

import zlib

from pixelcrypt.compression.base import Compressor
from pixelcrypt.exceptions import CompressionError


class ZlibCompressor(Compressor):
    name = "zlib"
    extension_hint = ".z"

    def compress(self, data: bytes, level: int = 9) -> bytes:
        try:
            return zlib.compress(data, level=level)
        except zlib.error as e:
            raise CompressionError(f"zlib compression failed: {e}") from e

    def decompress(self, data: bytes) -> bytes:
        try:
            return zlib.decompress(data)
        except zlib.error as e:
            raise CompressionError(f"zlib decompression failed (corrupt or not zlib): {e}") from e

    @staticmethod
    def is_zlib(data: bytes) -> bool:
        """Auto-detect zlib stream header (0x78 0x01/0x5E/0x9C/0xDA)."""
        return len(data) >= 2 and data[0] == 0x78 and data[1] in (0x01, 0x5E, 0x9C, 0xDA)