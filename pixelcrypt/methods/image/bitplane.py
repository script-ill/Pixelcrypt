"""Bitplane embedding — configurable bit index, R+G channels only."""
from __future__ import annotations

from typing import List

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils import dependencies as deps
from pixelcrypt.utils.bits import bits_to_bytes
from pixelcrypt.exceptions import CapacityError


@register_method
class BitplaneMethod(StegoMethod):
    """Embeds into bit-plane N of R & G channels; B untouched for deniability."""
    name = "bitplane"
    media = MediaType.IMAGE
    extensions = (".png", ".bmp", ".tif", ".tiff")
    description = "Fixed bit-plane embedding (R+G channels, plane configurable)"

    def capacity_bits(self, cover_path: str) -> int:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        h, w, _ = np.array(Image.open(cover_path).convert("RGB")).shape
        return h * w * 2

    def embed(self, cover_path: str, bits: List[int], cfg: Config, out_path: str) -> None:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(cover_path).convert("RGB"))
        plane = max(0, min(7, cfg.plane))
        mask = np.uint8(0xFF ^ (1 << plane))
        positions = arr[:, :, :2]                       # R and G only
        flat = positions.ravel()
        if len(bits) > len(flat):
            raise CapacityError(f"Payload needs {len(bits)} bits, capacity {len(flat)}")
        flat[:len(bits)] = (flat[:len(bits)] & mask) | (np.asarray(bits, dtype=np.uint8) << plane)
        Image.fromarray(arr, "RGB").save(out_path, format="PNG", optimize=True)

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(stego_path).convert("RGB"))
        plane = max(0, min(7, cfg.plane))
        flat = arr[:, :, :2].ravel()
        if total_bits > len(flat):
            raise CapacityError(f"Requested {total_bits} bits, file holds {len(flat)}")
        return bits_to_bytes(((flat[:total_bits] >> plane) & 1).tolist())