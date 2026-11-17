"""LSB Matching — anti-steganalysis embedding.

Unlike LSB replacement (which flips bits and creates the histogram-pair
equalization that chi-square attacks detect), LSB matching moves the pixel
value ±1 randomly. Histogram pairs stay naturally imbalanced.
"""
from __future__ import annotations

import random
from typing import List

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils import dependencies as deps
from pixelcrypt.utils.bits import bits_to_bytes
from pixelcrypt.exceptions import CapacityError


@register_method
class LSBMatchMethod(StegoMethod):
    name = "lsb-match"
    media = MediaType.IMAGE
    extensions = (".png", ".bmp", ".tif", ".tiff")
    description = "LSB matching (±1 embedding) — resists chi-square steganalysis"

    def capacity_bits(self, cover_path: str) -> int:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        return int(np.array(Image.open(cover_path).convert("RGB")).size)

    def embed(self, cover_path: str, bits: List[int], cfg: Config,
              out_path: str) -> None:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(cover_path).convert("RGB"))
        flat = arr.ravel().copy()
        if len(bits) > len(flat):
            raise CapacityError(f"Payload needs {len(bits)} bits, capacity {len(flat)}")

        rng = random.Random(cfg.password or "pixelcrypt-lsbm")
        target = np.asarray(bits, dtype=np.uint8)
        region = flat[:len(bits)]

        mismatch = region & 1 != target
        plus_or_minus = np.array([rng.choice((-1, 1)) for _ in range(int(mismatch.sum()))],
                                 dtype=np.int16)
        region = region.astype(np.int16)
        region[mismatch] += plus_or_minus
        np.clip(region, 0, 255, out=region)
        flat[:len(bits)] = region.astype(np.uint8)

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