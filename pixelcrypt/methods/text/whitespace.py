"""Whitespace steganography — bits encoded as trailing spaces/tabs at
line ends. Survives plain-text round-trips but NOT editors that strip
trailing whitespace. Each line holds up to 7 bits.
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

_SPACE = " "   # 0
_TAB = "\t"    # 1
_MAX_PER_LINE = 7   # keep visually plausible


@register_method
class WhitespaceMethod(StegoMethod):
    name = "text-ws"
    media = MediaType.TEXT
    extensions = (".txt", ".md", ".csv", ".log")
    description = "Trailing whitespace encoding at line ends (SNOW-style)"

    def capacity_bits(self, cover_path: str) -> int:
        p = Path(cover_path)
        if not p.is_file():
            raise MediaError(f"Text file not found: {cover_path}")
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        return len(lines) * _MAX_PER_LINE

    def embed(self, cover_path: str, bits: List[int], cfg: Config,
              out_path: str) -> None:
        p = Path(cover_path)
        if not p.is_file():
            raise MediaError(f"Text file not found: {cover_path}")
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        if len(bits) > len(lines) * _MAX_PER_LINE:
            raise CapacityError(
                f"Payload needs {len(bits)} bits, text holds {len(lines) * _MAX_PER_LINE}")

        bi = 0
        out: List[str] = []
        for line in lines:
            if bi >= len(bits):
                out.append(line)
                continue
            take = min(_MAX_PER_LINE, len(bits) - bi)
            # group bits into 3-bit chunks → one space/tab marker per chunk count
            suffix = "".join(_TAB if b else _SPACE for b in bits[bi:bi + take])
            bi += take
            out.append(line.rstrip() + suffix)

        Path(out_path).write_text("\n".join(out) + "\n", encoding="utf-8")

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        p = Path(stego_path)
        if not p.is_file():
            raise MediaError(f"Text file not found: {stego_path}")
        bits: List[int] = []
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            stripped = line.rstrip()
            suffix = line[len(stripped):]
            for ch in suffix:
                bits.append(1 if ch == _TAB else 0)
                if len(bits) >= total_bits:
                    break
            if len(bits) >= total_bits:
                break
        if len(bits) < total_bits:
            raise CapacityError(
                f"Only {len(bits)}/{total_bits} whitespace bits present in text")
        return bits_to_bytes(bits[:total_bits])