# tests/conftest.py
"""Shared fixtures."""
import wave
import numpy as np
import pytest
from PIL import Image


@pytest.fixture
def cover_png(tmp_path):
    arr = (np.random.rand(256, 256, 3) * 255).astype("uint8")
    p = tmp_path / "cover.png"
    Image.fromarray(arr, "RGB").save(p)
    return str(p)


@pytest.fixture
def cover_wav(tmp_path):
    sr = 16000
    p = tmp_path / "cover.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.random.uniform(-3000, 3000, sr)).astype("<i2").tobytes())
    return str(p)


@pytest.fixture
def cover_txt(tmp_path):
    p = tmp_path / "cover.txt"
    p.write_text(" ".join(f"word{i}" for i in range(300)), encoding="utf-8")
    return str(p)