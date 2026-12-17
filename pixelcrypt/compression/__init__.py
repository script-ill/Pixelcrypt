"""Compression layer — pluggable compressors + stream auto-detection."""
from pixelcrypt.compression.base import Compressor
from pixelcrypt.compression.bz2_comp import BZ2Compressor
from pixelcrypt.compression.lzma_comp import LZMACompressor
from pixelcrypt.compression.zlib_comp import ZlibCompressor
from pixelcrypt.exceptions import CompressionError

COMPRESSORS: dict[str, Compressor] = {}


def register_compressor(comp: Compressor) -> None:
    if not comp.name:
        raise ValueError("Compressor must define a non-empty .name")
    COMPRESSORS[comp.name] = comp


def get_compressor(name: str) -> Compressor:
    try:
        return COMPRESSORS[name]
    except KeyError:
        known = ", ".join(sorted(COMPRESSORS)) or "<none>"
        raise CompressionError(
            f"Unknown compressor {name!r}. Available: {known}") from None


def detect_compressor(data: bytes) -> str | None:
    """Identify a compression format from magic bytes → name or None.

    Used by decoder fallback when header metadata is unavailable (v4 compat).
    """
    if len(data) >= 2:
        if data[0] == 0x78 and data[1] in (0x01, 0x5E, 0x9C, 0xDA):
            return "zlib"
        if data[:6] == b"\xfd7zXZ\x00":
            return "lzma"
        if data[:3] == b"BZh":
            return "bz2"
    return None


# Register built-ins
for _cls in (ZlibCompressor, LZMACompressor, BZ2Compressor):
    register_compressor(_cls())

__all__ = [
    "COMPRESSORS",
    "BZ2Compressor",
    "Compressor",
    "LZMACompressor",
    "ZlibCompressor",
    "detect_compressor",
    "get_compressor",
    "register_compressor",
]