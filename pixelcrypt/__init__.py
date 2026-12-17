"""PixelCrypt v5.0 — Multi-media steganography suite."""

__version__ = "5.0.0"
__author__ = "HackerAI — r3plicant"

from pixelcrypt.core.decoder import decode, verify
from pixelcrypt.core.encoder import encode
from pixelcrypt.crypto import CRYPTO_BACKENDS
from pixelcrypt.methods import REGISTRY

__all__ = ["CRYPTO_BACKENDS", "REGISTRY", "__version__", "decode", "encode", "verify"]