"""Optional dependency detection — single source of truth for availability."""
from __future__ import annotations


def _try(import_fn):
    try:
        import_fn()
        return True
    except ImportError:
        return False


HAS_PIL = _try(lambda: __import__("PIL.Image"))
HAS_NUMPY = _try(lambda: __import__("numpy"))
HAS_CV2 = _try(lambda: __import__("cv2"))
HAS_SCIPY = _try(lambda: __import__("scipy.fftpack"))


def require(module: str, pip_name: str) -> None:
    """Raise MediaError with install hint if a required dep is missing."""
    available = {
        "PIL": HAS_PIL, "numpy": HAS_NUMPY,
        "cv2": HAS_CV2, "scipy": HAS_SCIPY,
    }.get(module, False)
    if not available:
        from pixelcrypt.exceptions import MediaError
        raise MediaError(f"'{module}' required for this method. Install: pip install {pip_name}")