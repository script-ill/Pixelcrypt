import os
import wave
import numpy as np
import pytest
from pixelcrypt.methods import get_method
from pixelcrypt.config import Config


@pytest.fixture
def cover_wav(tmp_path):
    sr = 16000
    p = tmp_path / "cover.wav"
    # tonal content (sine + noise) — phase coding needs non-silent audio
    t = np.arange(sr) / sr
    sig = 8000 * np.sin(2 * np.pi * 220 * t) + np.random.uniform(-500, 500, sr)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(sig.astype("<i2").tobytes())
    return str(p)


def test_phase_roundtrip(cover_wav, tmp_path):
    m = get_method("phase")
    payload = b"\xa5\x3c"                       # 16 bits → 16 segments
    bits = [int(b) for byte in payload for b in f"{byte:08b}"]
    out = str(tmp_path / "stego.wav")
    m.embed(cover_wav, bits, Config(), out)
    assert m.extract(out, len(bits), Config()) == payload


def test_phase_low_distortion(cover_wav, tmp_path):
    m = get_method("phase")
    out = str(tmp_path / "stego.wav")
    m.embed(cover_wav, [1] * 8, Config(), out)
    a = np.frombuffer(open(cover_wav, "rb").read()[44:], "<i2").astype(float)
    b = np.frombuffer(open(out, "rb").read()[44:], "<i2").astype(float)
    mse = ((a - b) ** 2).mean()
    psnr = 10 * np.log10(32768 ** 2 / mse)
    assert psnr > 30                            # inaudible-level distortion


def test_phase_capacity(cover_wav):
    m = get_method("phase")
    assert m.capacity_bits(cover_wav) == 16000 // 4096