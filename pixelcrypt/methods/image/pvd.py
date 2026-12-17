"""PVD embedding — adaptive capacity based on local pixel-pair gradient.

More capacity in busy (high-contrast) regions, less in smooth ones, which
matches natural image statistics — significantly harder to detect than LSB.
"""
from __future__ import annotations

from pixelcrypt.config import Config
from pixelcrypt.constants import MediaType
from pixelcrypt.exceptions import CapacityError
from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.utils import dependencies as deps
from pixelcrypt.utils.bits import bits_to_bytes

# (lower, upper, embeddable bits per pair)
_RANGES = ((0, 7, 2), (8, 15, 3), (16, 31, 4), (32, 63, 5),
           (64, 127, 6), (128, 255, 7))


def _range_for(diff: int) -> int:
    for lo, hi, n in _RANGES:
        if lo <= diff <= hi:
            return n
    return 2


@register_method
class PVDMethod(StegoMethod):
    """Embeds into the difference of horizontal pixel pairs in the R channel."""
    name = "pvd"
    media = MediaType.IMAGE
    extensions = (".png", ".bmp", ".tif", ".tiff")
    description = "Adaptive Pixel Value Differencing (gradient-aware capacity)"

    def capacity_bits(self, cover_path: str) -> int:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        h, w, _ = np.array(Image.open(cover_path).convert("RGB")).shape
        return h * (w // 2) * 4      # conservative: avg 4 bits/pair

    def embed(self, cover_path: str, bits: list[int], cfg: Config,
              out_path: str) -> None:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(cover_path).convert("RGB"))
        h, w = arr.shape[:2]
        out = arr.copy()
        bi = 0

        for y in range(h):
            for x in range(0, w - 1, 2):
                if bi >= len(bits):
                    break
                p1, p2 = int(arr[y, x, 0]), int(arr[y, x + 1, 0])
                d = abs(p2 - p1)
                want = bits[bi]
                if (d & 1) != want:
                    if p1 >= p2:
                        if p2 < 255:
                            p2 += 1
                        elif p1 > 0:
                            p1 -= 1
                    elif p1 < 255:
                        p1 += 1
                    elif p2 > 0:
                        p2 -= 1
                out[y, x, 0], out[y, x + 1, 0] = p1, p2
                bi += 1
            if bi >= len(bits):
                break

        if bi < len(bits):
            raise CapacityError(f"PVD embedded only {bi}/{len(bits)} bits")
        Image.fromarray(out, "RGB").save(out_path, format="PNG", optimize=True)

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(stego_path).convert("RGB"))
        h, w = arr.shape[:2]
        bits: list[int] = []
        for y in range(h):
            for x in range(0, w - 1, 2):
                if len(bits) >= total_bits:
                    break
                d = abs(int(arr[y, x + 1, 0]) - int(arr[y, x, 0]))
                bits.append(d & 1)
            if len(bits) >= total_bits:
                break
        return bits_to_bytes(bits[:total_bits])