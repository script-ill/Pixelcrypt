"""PixelCrypt v5.0 — Multi-media steganography suite."""

__version__ = "5.0.0"
__author__ = "HackerAI — r3plicant"

from pixelcrypt.methods import REGISTRY          # noqa: F401  (triggers plugin discovery)
from pixelcrypt.crypto import CRYPTO_BACKENDS    # noqa: F401
from pixelcrypt.core.encoder import encode       # noqa: F401
from pixelcrypt.core.decoder import decode       # noqa: F401

__all__ = ["encode", "decode", "REGISTRY", "CRYPTO_BACKENDS", "__version__"]