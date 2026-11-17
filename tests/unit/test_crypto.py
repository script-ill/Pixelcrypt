"""Unit tests for the crypto layer."""
import os
import pytest

from pixelcrypt.crypto import (CRYPTO_BACKENDS, get_backend, derive_key,
                               generate_password, generate_keyfile, load_keyfile)
from pixelcrypt.exceptions import CryptoError

ALL_BACKENDS = ["aes-gcm", "chacha20"]
if "aes-gcm-argon2" in CRYPTO_BACKENDS:
    ALL_BACKENDS.append("aes-gcm-argon2")


@pytest.mark.parametrize("name", ALL_BACKENDS)
def test_roundtrip(name):
    backend = get_backend(name)
    key = os.urandom(32)
    pt = b"PixelCrypt test payload " + os.urandom(256)
    blob = backend.encrypt(pt, key)
    assert backend.decrypt(blob, key) == pt
    assert pt not in blob                    # no plaintext leakage


@pytest.mark.parametrize("name", ALL_BACKENDS)
def test_wrong_key_fails(name):
    backend = get_backend(name)
    blob = backend.encrypt(b"secret", os.urandom(32))
    with pytest.raises(CryptoError):
        backend.decrypt(blob, os.urandom(32))


@pytest.mark.parametrize("name", ALL_BACKENDS)
def test_corrupted_ciphertext_fails(name):
    backend = get_backend(name)
    key = os.urandom(32)
    blob = bytearray(backend.encrypt(b"secret", key))
    blob[-1] ^= 0xFF                          # flip last tag byte
    with pytest.raises(CryptoError):
        backend.decrypt(bytes(blob), key)


@pytest.mark.parametrize("kdf", ["pbkdf2", "argon2"])
def test_kdf_deterministic(kdf):
    salt = os.urandom(32)
    k1 = derive_key("pass", b"", salt, kdf=kdf)
    k2 = derive_key("pass", b"", salt, kdf=kdf)
    assert k1 == k2 and len(k1) == 32
    assert derive_key("wrong", b"", salt, kdf=kdf) != k1


def test_keyfile_changes_key():
    salt = os.urandom(32)
    kf = os.urandom(64)
    no_kf = derive_key("pass", b"", salt)
    with_kf = derive_key("pass", kf, salt)
    assert no_kf != with_kf
    # order-sensitive: a modified keyfile must yield a different key
    tampered = bytearray(kf); tampered[0] ^= 1
    assert derive_key("pass", bytes(tampered), salt) != with_kf


def test_keyfile_roundtrip(tmp_path):
    kf_path = str(tmp_path / "secret.key")
    data = generate_keyfile(kf_path, size=64)
    assert len(data) == 64
    assert load_keyfile(kf_path) == data


def test_generated_password_strength():
    pw = generate_password(24)
    assert len(pw) == 24
    assert any(c.isdigit() for c in pw)


def test_unknown_backend_raises():
    with pytest.raises(CryptoError):
        get_backend("rot13")