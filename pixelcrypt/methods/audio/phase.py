"""Phase Coding — DFT-domain audio steganography.

Splits the signal into segments, transforms each with the DFT, and encodes
one bit per segment by forcing the phase difference between the first two
frequency bins to π/2 (bit=1) or 0 (bit=0), then reconstructs with the
inverse DFT. Phase modifications are largely inaudible (human hearing is
phase-insensitive at low frequencies) and survive lossless transforms.

Trade-offs:
  - Very low capacity (1 bit per segment, segment = 4096 samples)
  - Audible only as a barely-perceptible "smoothness" change
  - Not robust to time-stretch/pitch-shift, but survives re-encode
"""
from __future__ import annotations

import wave

from pixelcrypt.config import Config
from pixelcrypt.constants import MediaType
from pixelcrypt.exceptions import CapacityError, MediaError
from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.utils.bits import bits_to_bytes

SEGMENT = 4096          # samples per embedded bit
TARGET_PHASE_0 = 0.0            # bit 0 → phase diff 0
TARGET_PHASE_1 = 3.141592653589793 / 2   # bit 1 → phase diff π/2


@register_method
class PhaseCodingMethod(StegoMethod):
    name = "phase"
    media = MediaType.AUDIO
    extensions = (".wav", ".wave")
    description = "DFT phase coding (inaudible, 1 bit per 4096-sample segment)"

    def _read(self, path: str):
        try:
            with wave.open(path, "rb") as w:
                return w.getparams(), w.readframes(w.getnframes())
        except wave.Error as e:
            raise MediaError(f"Not a readable WAV file: {path} ({e})") from e

    def capacity_bits(self, cover_path: str) -> int:
        params, frames = self._read(cover_path)
        total = len(frames) // (params.sampwidth * params.nchannels)
        return total // SEGMENT

    def embed(self, cover_path: str, bits: list[int], cfg: Config,
              out_path: str) -> None:
        deps_guard()
        import numpy as np
        params, frames = self._read(cover_path)
        sw, nc = params.sampwidth, params.nchannels
        samples_per_frame = SEGMENT * nc
        frame_bytes = samples_per_frame * sw
        n_segments = len(frames) // frame_bytes
        if len(bits) > n_segments:
            raise CapacityError(
                f"Payload needs {len(bits)} bits, audio holds {n_segments} segments")

        if sw != 2:
            raise MediaError(f"phase method requires 16-bit PCM, got {sw * 8}-bit")

        # Decode interleaved samples → float per channel 0
        raw = np.frombuffer(frames, dtype="<i2")
        usable = raw.size - (raw.size % (SEGMENT * nc))
        raw = raw[:usable]
        chan = raw.reshape(-1, SEGMENT, nc)[:, :, 0].astype(np.float64)

        for seg_i, b in enumerate(bits):
            spectrum = np.fft.rfft(chan[seg_i])
            # encode in the first two bins' phase relationship
            mag0, mag1 = abs(spectrum[0]), abs(spectrum[1])
            target = TARGET_PHASE_1 if b else TARGET_PHASE_0
            ph0 = np.angle(spectrum[0])
            spectrum[0] = mag0 * np.exp(1j * ph0)
            spectrum[1] = mag1 * np.exp(1j * (ph0 + target))
            chan[seg_i] = np.fft.irfft(spectrum, n=SEGMENT)

        # write back all channels (channel 0 modified, others untouched)
        out = raw.reshape(-1, SEGMENT, nc).copy()
        out[:, :, 0] = np.clip(np.round(chan), -32768, 32767).astype("<i2")
        with wave.open(out_path, "wb") as w:
            w.setparams(params)
            w.writeframes(out.tobytes())

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps_guard()
        import numpy as np
        params, frames = self._read(stego_path)
        sw, nc = params.sampwidth, params.nchannels
        frame_bytes = SEGMENT * nc * sw
        n_segments = len(frames) // frame_bytes
        raw = np.frombuffer(frames[:n_segments * frame_bytes], dtype="<i2")
        chan = raw.reshape(n_segments, SEGMENT, nc)[:, :, 0].astype(np.float64)

        bits: list[int] = []
        for seg_i in range(min(total_bits, n_segments)):
            spectrum = np.fft.rfft(chan[seg_i])
            phase_diff = np.angle(spectrum[1]) - np.angle(spectrum[0])
            # normalize to (-π, π]
            phase_diff = (phase_diff + np.pi) % (2 * np.pi) - np.pi
            bits.append(1 if abs(phase_diff - TARGET_PHASE_1) <
                        abs(phase_diff - TARGET_PHASE_0) else 0)
        if len(bits) < total_bits:
            raise CapacityError(
                f"Only {len(bits)}/{total_bits} segments available in audio")
        return bits_to_bytes(bits)


def deps_guard():
    try:
        import numpy  # noqa: F401
    except ImportError as e:
        raise MediaError("numpy required: pip install numpy") from e