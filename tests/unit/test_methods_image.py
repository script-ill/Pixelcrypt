# tests/unit/test_methods_image.py (excerpt — full suite in Phase 7)
import os
import numpy as np
import pytest
from PIL import Image

from pixelcrypt.methods import REGISTRY, get_method, methods_for
from pixelcrypt.config import Config
from pixelcrypt.exceptions import MethodNotFoundError


@pytest.fixture
def cover_png(tmp_path):
    arr = (np.random.rand(128, 128, 3) * 255).astype("uint8")
    p = tmp_path / "cover.png"
    Image.fromarray(arr, "RGB").save(p)
    return str(p)


def test_registry_discovery():
    for expected in ("lsb", "lsb-scatter", "bitplane", "dct",
                     "wav-lsb", "video-frame"):
        assert expected in REGISTRY, f"{expected} not registered"


def test_methods_for_image(cover_png):
    names = methods_for(cover_png)
    assert "lsb" in names and "dct" in names
    assert "wav-lsb" not in names


def test_unknown_method():
    with pytest.raises(MethodNotFoundError):
        get_method("nonexistent")


@pytest.mark.parametrize("name", ["lsb", "lsb-scatter", "bitplane"])
def test_image_roundtrip(name, cover_png, tmp_path):
    m = get_method(name)
    cfg = Config(method=name, password="s3cret" if name == "lsb-scatter" else "")
    payload = os.urandom(64)                      # 512 bits
    bits = [int(b) for byte in payload for b in f"{byte:08b}"]
    out = str(tmp_path / f"stego_{name}.png")
    m.embed(cover_png, bits, cfg, out)
    extracted = m.extract(out, len(bits), cfg)
    assert extracted == payload