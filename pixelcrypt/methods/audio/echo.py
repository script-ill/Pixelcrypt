"""Echo hiding — robust time-domain audio steganography.

Each audio frame gets a short echo mixed in; the echo delay encodes one bit.
Robust to lossy re-encoding far better than LSB, at much lower capacity.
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
class EchoHidingMethod(StegoMethod):
    name = "echo"
    media = MediaType.AUDIO
    extensions = (".wav", ".wave")
    description = "Echo hiding (delay-coded, robust, ~1 bit per 4096 samples)"

    FRAME = 4096        # samples per embedded bit
    DELAY0 = 150        # echo delay (samples) for bit 0
    DELAY1 = 250        # echo delay (samples) for bit 1
    ALPHA = 0.4         # echo amplitude

    def _read(self, path: str):
        try:
            with wave.open(path, "rb") as w:
                return w.getparams(), w.readframes(w.getnframes())
        except wave.Error as e:
            raise MediaError(f"Not a readable WAV file: {path} ({e})") from e

    def _samples(self, frames: bytes, params) -> List[int]:
        sw, nc = params.sampwidth, params.nchannels
        fmt = {1: "b", 2: "h", 4: "i"}.get(sw)
        if fmt is None:
            raise MediaError(f"Unsupported sample width: {sw} bytes")
        import struct
        count = len(frames) // (sw * nc)
        # take channel 0 only — keeps embed/extract symmetric
        return list(struct.unpack_from(f"<{fmt}" * count if count else "", frames, 0)), sw, nc

    def capacity_bits(self, cover_path: str) -> int:
        params, frames = self._read(cover_path)
        total = len(frames) // (params.sampwidth * params.nchannels)
        return total // self.FRAME

    def embed(self, cover_path: str, bits: List[int], cfg: Config,
              out_path: str) -> None:
        params, frames = self._read(cover_path)
        sw, nc = params.sampwidth, params.nchannels
        samples_per_frame = self.FRAME * nc
        frame_bytes = samples_per_frame * sw
        n_frames = len(frames) // frame_bytes
        if len(bits) > n_frames:
            raise CapacityError(
                f"Payload needs {len(bits)} bits, audio holds {n_frames}")

        import struct
        fmt = "<" + {1: "b", 2: "h", 4: "i"}[sw] * (len(frames) // sw)
        all_samples = list(struct.unpack(fmt, frames))
        peak = {1: 127, 2: 32767, 4: 2147483647}[sw]
        lo = -peak - 1

        for f, b in enumerate(bits):
            off = f * samples_per_frame
            delay = self.DELAY1 if b else self.DELAY0
            for s in range(self.FRAME):
                src = off + s - delay
                if src >= off:                      # echo source within this frame
                    idx = off + s
                    all_samples[idx] = max(lo, min(peak,
                        all_samples[idx] + int(self.ALPHA * all_samples[src])))

        with wave.open(out_path, "wb") as w:
            w.setparams(params)
            w.writeframes(struct.pack(fmt, *all_samples))

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        params, frames = self._read(stego_path)
        sw, nc = params.sampwidth, params.nchannels
        samples_per_frame = self.FRAME * nc
        frame_bytes = samples_per_frame * sw

        import struct
        fmt = "<" + {1: "b", 2: "h", 4: "i"}[sw] * (len(frames) // sw)
        all_samples = list(struct.unpack(fmt, frames))

        bits: List[int] = []
        for f in range(total_bits):
            off = f * samples_per_frame
            if off + samples_per_frame > len(all_samples):
                break
            seg = all_samples[off:off + samples_per_frame]

            def energy(delay: int) -> float:
                # autocorrelation at the candidate delay — peaks at true delay
                return sum(abs(seg[s]) * abs(seg[s - delay])
                           for s in range(delay, self.FRAME))

            bits.append(1 if energy(self.DELAY1) > energy(self.DELAY0) else 0)
        return bits_to_bytes(bits)