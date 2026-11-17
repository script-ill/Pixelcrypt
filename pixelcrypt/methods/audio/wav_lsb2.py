"""WAV LSB-2 — two bits per 16-bit sample. 4× capacity of wav-lsb.

Trades ~12 dB more embedding noise for capacity; use with music/ambient
audio rather than speech where the noise floor is already high.
"""
from __future__ import annotations

import wave
from typing import List

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils.bits import bits_to_bytes
from pixelcrypt.exceptions import CapacityError, MediaError


@register_method
class WAVLSB2Method(StegoMethod):
    name = "wav-lsb2"
    media = MediaType.AUDIO
    extensions = (".wav", ".wave")
    description = "2 bits per 16-bit PCM sample (4× wav-lsb capacity)"

    def _read(self, path: str):
        try:
            with wave.open(path, "rb") as w:
                return w.getparams(), bytearray(w.readframes(w.getnframes()))
        except wave.Error as e:
            raise MediaError(f"Not a readable WAV file: {path} ({e})") from e

    def capacity_bits(self, cover_path: str) -> int:
        params, frames = self._read(cover_path)
        return (len(frames) // params.sampwidth) * 2

    def embed(self, cover_path: str, bits: List[int], cfg: Config,
              out_path: str) -> None:
        params, frames = self._read(cover_path)
        sample_count = len(frames) // params.sampwidth
        if len(bits) > sample_count * 2:
            raise CapacityError(
                f"Payload needs {len(bits)} bits, audio holds {sample_count * 2}")

        bi = 0
        for i in range(0, sample_count * params.sampwidth, params.sampwidth):
            if bi >= len(bits):
                break
            b1 = bits[bi] if bi < len(bits) else 0
            b0 = bits[bi + 1] if bi + 1 < len(bits) else 0
            bi += 2
            # two LSBs of the low byte (little-endian sample start)
            frames[i] = (frames[i] & 0xFC) | (b1 << 1) | b0

        with wave.open(out_path, "wb") as w:
            w.setparams(params)
            w.writeframes(bytes(frames))

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        params, frames = self._read(stego_path)
        sample_count = len(frames) // params.sampwidth
        bits: List[int] = []
        for i in range(0, sample_count * params.sampwidth, params.sampwidth):
            if len(bits) >= total_bits:
                break
            byte = frames[i]
            bits.extend([(byte >> 1) & 1, byte & 1])
        return bits_to_bytes(bits[:total_bits])