"""LSB-scatter — pseudo-random LSB placement via password-seeded permutation."""
from __future__ import annotations

from typing import List

import numpy as np  # guarded by deps.require at call time

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils import dependencies as deps
from pixelcrypt.utils.bits import bits_to_bytes, prng_permutation
from pixelcrypt.exceptions import CapacityError


@register_method
class LSBScatterMethod(StegoMethod):
    """LSB bits placed at PRNG-permuted positions. Seed = password."""
    name = "lsb-scatter"
    media = MediaType.IMAGE
    extensions = (".png", ".bmp", ".tif", ".tiff")
    description = "PRNG-scattered LSB embedding (password-seeded permutation)"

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
        perm = prng_permutation(len(flat), cfg.password or "default")
        idx = np.asarray(perm[:len(bits)], dtype=np.intp)
        flat[idx] = (flat[idx] & 0xFE) | np.asarray(bits, dtype=np.uint8)
        Image.fromarray(flat.reshape(arr.shape), "RGB").save(
            out_path, format="PNG", optimize=True)

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        flat = np.array(Image.open(stego_path).convert("RGB")).ravel()
        if total_bits > len(flat):
            raise CapacityError(f"Requested {total_bits} bits, file holds {len(flat)}")
        perm = prng_permutation(len(flat), cfg.password or "default")
        idx = np.asarray(perm[:total_bits], dtype=np.intp)
        return bits_to_bytes((flat[idx] & 1).tolist())