"""PixelCrypt exception hierarchy."""


class PixelCryptError(Exception):
    """Base class for all PixelCrypt errors."""


class CapacityError(PixelCryptError):
    """Payload does not fit in the cover medium."""


class HeaderError(PixelCryptError):
    """Malformed, unknown, or unsupported stego header."""


class CryptoError(PixelCryptError):
    """Encryption/decryption failure (wrong password, corrupted blob)."""


class MethodNotFoundError(PixelCryptError):
    """Requested method/registry key does not exist."""


class MediaError(PixelCryptError):
    """Cover file unreadable, wrong format, or missing dependency."""


class ExtractionError(PixelCryptError):
    """No valid payload found in stego media."""

class CompressionError(PixelCryptError):
    """Compression or decompression failure."""
