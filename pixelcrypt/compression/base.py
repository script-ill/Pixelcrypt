"""Compressor ABC — pluggable payload compression backends."""
from __future__ import annotations

from abc import ABC, abstractmethod


class Compressor(ABC):
    """Contract:
      - compress() is deterministic for a given (data, level) pair
      - decompress(compress(data)) == data (exact round-trip)
      - invalid/corrupt input → CompressionError
    """
    name: str = ""
    extension_hint: str = ""     # cosmetic, for reports

    @abstractmethod
    def compress(self, data: bytes, level: int = 9) -> bytes:
        """Compress bytes. Higher level = better ratio, slower."""

    @abstractmethod
    def decompress(self, data: bytes) -> bytes:
        """Decompress bytes. Raise CompressionError on corrupt input."""