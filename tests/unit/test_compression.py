"""Unit tests for the compression layer."""
import os
import pytest

from pixelcrypt.compression import (COMPRESSORS, get_compressor,
                                    detect_compressor)
from pixelcrypt.exceptions import CompressionError

NAMES = ["zlib", "lzma", "bz2"]


@pytest.fixture
def payloads():
    return [
        b"hello world",
        b"A" * 100_000,                       # highly compressible
        os.urandom(1024),                     # incompressible
        b"".join(b"pattern%d\n" % i for i in range(5000)),  # mixed
    ]


@pytest.mark.parametrize("name", NAMES)
def test_roundtrip(name, payloads):
    comp = get_compressor(name)
    for p in payloads:
        blob = comp.compress(p)
        assert comp.decompress(blob) == p


@pytest.mark.parametrize("name", NAMES)
def test_empty_input(name):
    comp = get_compressor(name)
    assert comp.decompress(comp.compress(b"")) == b""


@pytest.mark.parametrize("name", NAMES)
def test_corrupt_input_raises(name):
    comp = get_compressor(name)
    blob = comp.compress(b"valid payload" * 10)
    corrupted = blob[:-4] + bytes(4)          # trash tail
    with pytest.raises(CompressionError):
        comp.decompress(corrupted)


def test_incompressible_not_larger_check():
    """Random data compresses poorly — compressor must never crash on it."""
    comp = get_compressor("zlib")
    data = os.urandom(4096)
    assert comp.decompress(comp.compress(data)) == data


def test_level_affects_ratio():
    comp = get_compressor("zlib")
    data = b"repetition " * 5000
    assert len(comp.compress(data, level=1)) >= len(comp.compress(data, level=9))


def test_detect_compressor():
    assert detect_compressor(get_compressor("zlib").compress(b"x" * 100)) == "zlib"
    assert detect_compressor(get_compressor("lzma").compress(b"x" * 100)) == "lzma"
    assert detect_compressor(get_compressor("bz2").compress(b"x" * 100)) == "bz2"
    assert detect_compressor(b"\x00\x01\x02plain data") is None
    assert detect_compressor(b"") is None


def test_unknown_compressor_raises():
    with pytest.raises(CompressionError):
        get_compressor("brotli")