"""bzip2 compressor — middle ground: better ratio than zlib, faster than LZMA."""
from __future__ import annotations

import bz2

from pixelcrypt.compression.base import Compressor
from pixelcrypt.exceptions import CompressionError


class BZ2Compressor(Compressor):
    name = "bz2"
    extension_hint = ".bz2"

    def compress(self, data: bytes, level: int = 9) -> bytes:
        try:
            return bz2.compress(data, compresslevel=min(level, 9))
        except (OSError, ValueError) as e:
            raise CompressionError(f"bz2 compression failed: {e}") from e

    def decompress(self, data: bytes) -> bytes:
        try:
            return bz2.decompress(data)
        except (OSError, ValueError) as e:
            raise CompressionError(f"bz2 decompression failed: {e}") from e