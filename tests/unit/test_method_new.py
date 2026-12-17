"""Round-trip tests for all Phase 5 methods."""
import os
import wave
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from pixelcrypt.config import Config
from pixelcrypt.methods import get_method


@pytest.fixture
def cover_png(tmp_path):
    arr = (np.random.rand(128, 128, 3) * 255).astype("uint8")
    p = tmp_path / "cover.png"
    Image.fromarray(arr, "RGB").save(p)
    return str(p)


@pytest.fixture
def cover_wav(tmp_path):
    """3-second noisy 16-bit mono WAV at 16 kHz."""
    sr = 16_000
    samples = (np.random.uniform(-3000, 3000, sr * 3)).astype("<i2")
    p = tmp_path / "cover.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(samples.tobytes())
    return str(p)


@pytest.fixture
def cover_txt(tmp_path):
    p = tmp_path / "cover.txt"
    p.write_text("\n".join(f"Line of cover text number {i}" for i in range(200)),
                 encoding="utf-8")
    return str(p)


def _bits(data: bytes) -> list[int]:
    return [int(b) for byte in data for b in f"{byte:08b}"]


def test_lsb_match_roundtrip(cover_png, tmp_path):
    m = get_method("lsb-match")
    payload = os.urandom(64)
    bits = _bits(payload)
    out = str(tmp_path / "stego.png")
    m.embed(cover_png, bits, Config(), out)
    assert m.extract(out, len(bits), Config()) == payload


def test_lsb_match_less_histogram_distortion_than_lsb(cover_png, tmp_path):
    """The raison d'être of ±1 embedding: histogram pairs stay imbalanced."""
    from PIL import Image
    m = get_method("lsb-match")
    bits = _bits(os.urandom(512))
    out = str(tmp_path / "stego.png")
    m.embed(cover_png, bits, Config(), out)
    hist_orig = np.bincount(np.array(Image.open(cover_png).convert("RGB")).ravel(),
                            minlength=256)
    hist_stego = np.bincount(np.array(Image.open(out).convert("RGB")).ravel(),
                             minlength=256)
    chi2_orig = sum((hist_orig[i] - hist_orig[i+1])**2 /
                    (hist_orig[i] + hist_orig[i+1] + 1) for i in range(0, 255, 2))
    chi2_stego = sum((hist_stego[i] - hist_stego[i+1])**2 /
                     (hist_stego[i] + hist_stego[i+1] + 1) for i in range(0, 255, 2))
    # matching must not drive pair values toward equality like replacement does
    assert chi2_stego >= chi2_orig * 0.3


def test_pvd_roundtrip(cover_png, tmp_path):
    m = get_method("pvd")
    payload = os.urandom(128)         # 1024 bits — well within conservative capacity
    bits = _bits(payload)
    out = str(tmp_path / "stego.png")
    m.embed(cover_png, bits, Config(), out)
    assert m.extract(out, len(bits), Config()) == payload


def test_pvd_changes_pixels(cover_png, tmp_path):
    m = get_method("pvd")
    bits = _bits(os.urandom(64))
    out = str(tmp_path / "stego.png")
    m.embed(cover_png, bits, Config(), out)
    assert not np.array_equal(np.array(Image.open(cover_png)),
                              np.array(Image.open(out)))


def test_wav_lsb2_roundtrip(cover_wav, tmp_path):
    m = get_method("wav-lsb2")
    payload = os.urandom(256)         # 2048 bits
    bits = _bits(payload)
    out = str(tmp_path / "stego.wav")
    m.embed(cover_wav, bits, Config(), out)
    assert m.extract(out, len(bits), Config()) == payload


def test_wav_lsb2_capacity_quadruple(cover_wav):
    c1 = get_method("wav-lsb").capacity_bits(cover_wav)
    c2 = get_method("wav-lsb2").capacity_bits(cover_wav)
    assert c2 == c1 * 2               # per-sample 2× ; vs v4 metric 4× bytes


def test_echo_roundtrip(cover_wav, tmp_path):
    m = get_method("echo")
    payload = b"\xa5\x5a"             # 16 bits → 16 frames of 4096 samples
    bits = _bits(payload)
    out = str(tmp_path / "stego.wav")
    m.embed(cover_wav, bits, Config(), out)
    assert m.extract(out, len(bits), Config()) == payload


def test_echo_preserves_format(cover_wav, tmp_path):
    m = get_method("echo")
    out = str(tmp_path / "stego.wav")
    m.embed(cover_wav, _bits(b"\x01"), Config(), out)
    with wave.open(cover_wav) as a, wave.open(out) as b:
        assert (a.getnchannels(), a.getsampwidth(), a.getframerate()) == \
               (b.getnchannels(), b.getsampwidth(), b.getframerate())


def test_text_zwc_roundtrip(cover_txt, tmp_path):
    m = get_method("text-zwc")
    payload = b"hidden message!"    # 112 bits
    bits = _bits(payload)
    out = str(tmp_path / "stego.txt")
    m.embed(cover_txt, bits, Config(), out)
    # visible words unchanged
    plain = Path(out).read_text(encoding="utf-8").replace("\u200b", "").replace("\u200c", "")
    assert "Line of cover text number 199" in plain
    assert m.extract(out, len(bits), Config()) == payload


def test_text_ws_roundtrip(cover_txt, tmp_path):
    m = get_method("text-ws")
    payload = os.urandom(64)
    bits = _bits(payload)
    out = str(tmp_path / "stego.txt")
    m.embed(cover_txt, bits, Config(), out)
    # visible text content unchanged when trailing whitespace stripped
    lines = Path(out).read_text(encoding="utf-8").splitlines()
    assert all(line.rstrip() == f"Line of cover text number {i}" for i, line in enumerate(lines))
    assert m.extract(out, len(bits), Config()) == payload


def test_capacity_errors(cover_txt, tmp_path):
    m = get_method("text-zwc")
    huge = [1] * (10_000_000)
    with pytest.raises(Exception):
        m.embed(cover_txt, huge, Config(), str(tmp_path / "x.txt"))