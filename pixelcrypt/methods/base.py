"""StegoMethod ABC — the contract every stego plugin implements."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from pixelcrypt.config import Config
from pixelcrypt.constants import MediaType


class StegoMethod(ABC):
    """A steganographic embedding method for one media type.

    Contract:
      - capacity_bits(): worst-case embeddable bits for a cover file
      - embed(): write `bits` into cover → out_path (raises CapacityError if too big)
      - extract(): read exactly `total_bits` from stego file → bytes
      - Embed/extract must be exact inverses: extract(embed(bits)) == bits
      - Must NOT modify header framing — core/ owns the header
    """
    name: str = ""
    media: MediaType = MediaType.IMAGE
    extensions: tuple[str, ...] = ()
    description: str = ""

    @abstractmethod
    def capacity_bits(self, cover_path: str) -> int:
        """Maximum number of payload bits this method can embed in the cover."""

    @abstractmethod
    def embed(self, cover_path: str, bits: List[int], cfg: Config, out_path: str) -> None:
        """Embed bits into cover and write result to out_path."""

    @abstractmethod
    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        """Extract total_bits bits from stego_path, return as bytes."""