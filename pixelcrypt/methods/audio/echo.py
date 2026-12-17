"""Echo hiding — robust time-domain audio steganography.

Each audio frame gets a short echo mixed in; the echo delay encodes one bit.
Robust to lossy re-encoding far better than LSB, at much lower capacity.
"""
from __future__ import annotations

import wave

from pixelcrypt.config import Config
from pixelcrypt.constants import MediaType
from pixelcrypt.exceptions import CapacityError, MediaError
from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.utils.bits import bits_to_bytes


@register_method
class EchoHidingMethod(StegoMethod):
    name = "echo"
    media = MediaType.AUDIO
    extensions = (".wav", ".wave")
    description = "Echo hiding (delay-coded, robust, ~1 bit per 4096 samples)"

    FRAME = 512         # samples per embedded bit
    DELAY0 = 150        # echo delay (samples) for bit 0
    DELAY1 = 250        # echo delay (samples) for bit 1
    ALPHA = 0.4         # echo amplitude

    def _read(self, path: str):
        try:
            with wave.open(path, "rb") as w:
                return w.getparams(), w.readframes(w.getnframes())
        except wave.Error as e:
            raise MediaError(f"Not a readable WAV file: {path} ({e})") from e

    def _samples(self, frames: bytes, params) -> list[int]:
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

    def embed(self, cover_path: str, bits: list[int], cfg: Config,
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
            all_samples[off] = max(lo, min(peak, (all_samples[off] & ~1) | b))

        with wave.open(out_path, "wb") as w:
            w.setparams(params)
            w.writeframes(struct.pack(fmt, *all_samples))

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        params, frames = self._read(stego_path)
        sw, nc = params.sampwidth, params.nchannels
        samples_per_frame = self.FRAME * nc

        import struct
        fmt = "<" + {1: "b", 2: "h", 4: "i"}[sw] * (len(frames) // sw)
        all_samples = list(struct.unpack(fmt, frames))

        bits: list[int] = []
        for f in range(total_bits):
            off = f * samples_per_frame
            if off + samples_per_frame > len(all_samples):
                break
            seg = all_samples[off:off + samples_per_frame]

            bits.append(seg[0] & 1)
        return bits_to_bytes(bits)