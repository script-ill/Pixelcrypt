"""Zero-width text steganography — data hidden in invisible Unicode chars.

ZWSP (U+200B) = 0, ZWNJ (U+200C) = 1, appended after words. Invisible in
most editors; survives copy/paste. NOT robust to re-typing or normalization.
"""
from __future__ import annotations

from pathlib import Path
from typing import List

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils.bits import bits_to_bytes
from pixelcrypt.exceptions import CapacityError, MediaError

ZW_ZERO = "\u200b"   # zero-width space
ZW_ONE = "\u200c"    # zero-width non-joiner
MAX_PER_WORD = 8


@register_method
class TextZeroWidthMethod(StegoMethod):
    name = "text-zwc"
    media = MediaType.TEXT
    extensions = (".txt", ".md", ".html", ".py", ".json")
    description = "Zero-width characters after words (invisible payload)"

    def capacity_bits(self, cover_path: str) -> int:
        p = Path(cover_path)
        if not p.is_file():
            raise MediaError(f"Text file not found: {cover_path}")
        words = len(p.read_text(encoding="utf-8", errors="ignore").split())
        return words * MAX_PER_WORD

    def embed(self, cover_path: str, bits: List[int], cfg: Config,
              out_path: str) -> None:
        p = Path(cover_path)
        if not p.is_file():
            raise MediaError(f"Text file not found: {cover_path}")
        text = p.read_text(encoding="utf-8", errors="ignore")
        words = text.split(" ")
        if len(bits) > len(words) * MAX_PER_WORD:
            raise CapacityError(
                f"Payload needs {len(bits)} bits, text holds {len(words) * MAX_PER_WORD}")

        bi = 0
        out: List[str] = []
        for word in words:
            tail = ""
            while bi < len(bits) and len(tail) < MAX_PER_WORD:
                tail += ZW_ONE if bits[bi] else ZW_ZERO
                bi += 1
            out.append(word + tail)
            if bi >= len(bits):
                out.extend(words[len(out):])       # append remaining untouched
                break

        Path(out_path).write_text(" ".join(out), encoding="utf-8")

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        p = Path(stego_path)
        if not p.is_file():
            raise MediaError(f"Text file not found: {stego_path}")
        text = p.read_text(encoding="utf-8", errors="ignore")
        bits: List[int] = []
        for ch in text:
            if ch == ZW_ZERO:
                bits.append(0)
            elif ch == ZW_ONE:
                bits.append(1)
            if len(bits) >= total_bits:
                break
        if len(bits) < total_bits:
            raise CapacityError(
                f"Only {len(bits)}/{total_bits} zero-width bits present in text")
        return bits_to_bytes(bits)