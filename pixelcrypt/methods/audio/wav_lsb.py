"""WAV LSB — 1 bit per PCM sample (ported from v4, vectorized)."""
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
class WAVLSBMethod(StegoMethod):
    name = "wav-lsb"
    media = MediaType.AUDIO
    extensions = (".wav", ".wave")
    description = "1 bit per PCM sample LSB (16-bit WAV)"

    def _read(self, path: str):
        try:
            with wave.open(path, "rb") as w:
                return w.getparams(), bytearray(w.readframes(w.getnframes()))
        except wave.Error as e:
            raise MediaError(f"Not a readable WAV file: {path} ({e})") from e

    def capacity_bits(self, cover_path: str) -> int:
        params, frames = self._read(cover_path)
        return len(frames) // params.sampwidth   # 1 bit per sample

    def embed(self, cover_path: str, bits: List[int], cfg: Config, out_path: str) -> None:
        params, frames = self._read(cover_path)
        step = params.sampwidth * params.nchannels
        sample_count = len(frames) // params.sampwidth
        if len(bits) > sample_count:
            raise CapacityError(f"Payload needs {len(bits)} bits, audio holds {sample_count}")
        # LSB byte of each sample (little-endian first byte)
        idx = [i * params.sampwidth for i in range(min(len(bits), sample_count))]
        for i, b in zip(idx, bits):
            frames[i] = (frames[i] & 0xFE) | b
        with wave.open(out_path, "wb") as w:
            w.setparams(params)
            w.writeframes(bytes(frames))

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        params, frames = self._read(stego_path)
        sample_count = len(frames) // params.sampwidth
        if total_bits > sample_count:
            raise CapacityError(f"Requested {total_bits} bits, audio holds {sample_count}")
        bits = [frames[i * params.sampwidth] & 1 for i in range(total_bits)]
        return bits_to_bytes(bits)