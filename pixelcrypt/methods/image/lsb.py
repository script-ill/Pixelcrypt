"""LSB sequential embedding — the v4 classic, ported."""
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
class LSBMethod(StegoMethod):
    """Classic LSB replacement: 1 bit per channel, RGB, row-major scan."""
    name = "lsb"
    media = MediaType.IMAGE
    extensions = (".png", ".bmp", ".tif", ".tiff")
    description = "Sequential LSB replacement across all RGB channels"

    def capacity_bits(self, cover_path: str) -> int:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        return int(np.array(Image.open(cover_path).convert("RGB")).size)

    def embed(self, cover_path: str, bits: List[int], cfg: Config, out_path: str) -> None:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(cover_path).convert("RGB"))
        flat = arr.ravel()
        if len(bits) > len(flat):
            raise CapacityError(f"Payload needs {len(bits)} bits, capacity {len(flat)}")
        flat[:len(bits)] = (flat[:len(bits)] & 0xFE) | np.asarray(bits, dtype=np.uint8)
        Image.fromarray(flat.reshape(arr.shape), "RGB").save(
            out_path, format="PNG", optimize=True)

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        flat = np.array(Image.open(stego_path).convert("RGB")).ravel()
        if total_bits > len(flat):
            raise CapacityError(f"Requested {total_bits} bits, file holds {len(flat)}")
        return bits_to_bytes((flat[:total_bits] & 1).tolist())