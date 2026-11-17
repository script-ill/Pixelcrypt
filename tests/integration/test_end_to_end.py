"""End-to-end: encode → decode across layers, all methods, v4 compat."""
import os
import struct
import wave
import numpy as np
import pytest
from PIL import Image

from pixelcrypt import encode, decode, verify
from pixelcrypt.config import Config
from pixelcrypt.exceptions import CryptoError, CapacityError


@pytest.fixture
def cover_png(tmp_path):
    arr = (np.random.rand(256, 256, 3) * 255).astype("uint8")
    p = tmp_path / "cover.png"
    Image.fromarray(arr, "RGB").save(p)
    return str(p)


def _msg(n=512):
    return os.urandom(n)


# ── Plaintext round-trips ──
@pytest.mark.parametrize("method", ["lsb", "lsb-scatter", "bitplane", "lsb-match"])
def test_roundtrip_plaintext(method, cover_png, tmp_path):
    cfg = Config(method=method, password="s3cret" if method == "lsb-scatter" else "")
    payload = _msg()
    out = str(tmp_path / "stego.png")
    encode(cover_png, payload, out, cfg, show_pipeline=False)
    result = decode(out, cfg, show_pipeline=False)
    assert result.payload == payload
    assert result.legacy_v4 is False


# ── Full stack: compress + encrypt ──
@pytest.mark.parametrize("cipher", ["aes-gcm", "chacha20"])
def test_roundtrip_full_stack(cipher, cover_png, tmp_path):
    cfg = Config(method="lsb", password="hunter2!", cipher=cipher,
                 compress=True, compression="zlib")
    payload = b"TOP SECRET " * 100          # compresses well
    out = str(tmp_path / "stego.png")
    encode(cover_png, payload, out, cfg, show_pipeline=False)
    result = decode(out, cfg, show_pipeline=False)
    assert result.payload == payload
    assert result.header.encrypted and result.header.compressed
    assert result.header.cipher == cipher


def test_roundtrip_lzma(cover_png, tmp_path):
    cfg = Config(method="lsb", compress=True, compression="lzma")
    payload = _msg(4096)
    out = str(tmp_path / "stego.png")
    encode(cover_png, payload, out, cfg, show_pipeline=False)
    assert decode(out, cfg, show_pipeline=False).payload == payload


# ── Keyfile two-factor ──
def test_keyfile_required(tmp_path, cover_png):
    from pixelcrypt.crypto.keygen import generate_keyfile
    kf = str(tmp_path / "kf.bin")
    generate_keyfile(kf)
    payload = _msg(64)
    cfg_enc = Config(method="lsb", password="pw", keyfile=kf)
    out = str(tmp_path / "stego.png")
    encode(cover_png, payload, out, cfg_enc, show_pipeline=False)

    # right password, wrong keyfile → fail
    kf2 = str(tmp_path / "kf2.bin")
    generate_keyfile(kf2)
    with pytest.raises(CryptoError):
        decode(out, Config(method="lsb", password="pw", keyfile=kf2),
               show_pipeline=False)
    # both correct → success
    ok = decode(out, cfg_enc, show_pipeline=False)
    assert ok.payload == payload


def test_wrong_password_fails(cover_png, tmp_path):
    cfg = Config(method="lsb", password="right")
    out = str(tmp_path / "stego.png")
    encode(cover_png, b"secret message", out, cfg, show_pipeline=False)
    with pytest.raises(CryptoError):
        decode(out, Config(method="lsb", password="wrong"), show_pipeline=False)


# ── Capacity guard ──
def test_capacity_error(cover_png, tmp_path):
    huge = os.urandom(256 * 256 * 3 // 8 + 100)   # exceed capacity
    with pytest.raises(CapacityError):
        encode(cover_png, huge, str(tmp_path / "x.png"),
               Config(method="lsb"), show_pipeline=False)


# ── Verify ──
def test_verify_ok(cover_png, tmp_path):
    cfg = Config(method="lsb", password="pw", compress=True)
    out = str(tmp_path / "stego.png")
    encode(cover_png, _msg(128), out, cfg, show_pipeline=False)
    vr = verify(out, cfg)
    assert vr.ok and vr.crc32_ok


def test_verify_detects_wrong_password(cover_png, tmp_path):
    cfg = Config(method="lsb", password="right")
    out = str(tmp_path / "stego.png")
    encode(cover_png, b"data", out, cfg, show_pipeline=False)
    assert verify(out, Config(method="lsb", password="bad")).ok is False


# ── Legacy v4 compatibility ──
def test_decode_legacy_v4(cover_png, tmp_path):
    """Hand-craft a v4-format payload inside an lsb image; decoder must fall back."""
    from pixelcrypt.methods import get_method
    payload = b"legacy v4 secret"
    header = struct.pack("!II", 0xC0DE1001, len(payload))   # v4 lsb magic
    full = header + payload
    bits = [int(b) for byte in full for b in f"{byte:08b}"]
    stego = str(tmp_path / "v4.png")
    get_method("lsb").embed(cover_png, bits, Config(), stego)

    result = decode(stego, Config(method="lsb"), show_pipeline=False)
    assert result.legacy_v4 is True
    assert result.payload == payload


# ── Auto method detection (no hint) ──
def test_auto_method_detection(cover_png, tmp_path):
    payload = _msg(128)
    out = str(tmp_path / "stego.png")
    encode(cover_png, payload, out, Config(method="lsb"), show_pipeline=False)
    # cfg.method left default 'lsb' → candidate list from extension, works
    assert decode(out, Config(method="lsb"), show_pipeline=False).payload == payload