"""Bitplane embedding — configurable bit index, R+G channels only."""
from __future__ import annotations

from pixelcrypt.config import Config
from pixelcrypt.constants import MediaType
from pixelcrypt.exceptions import CapacityError
from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.utils import dependencies as deps
from pixelcrypt.utils.bits import bits_to_bytes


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

    def embed(self, cover_path: str, bits: list[int], cfg: Config, out_path: str) -> None:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(cover_path).convert("RGB"))
        plane = max(0, min(7, cfg.plane))
        mask = np.uint8(0xFF ^ (1 << plane))
        capacity = arr.shape[0] * arr.shape[1] * 2
        if len(bits) > capacity:
            raise CapacityError(f"Payload needs {len(bits)} bits, capacity {capacity}")
        bit_values = np.asarray(bits, dtype=np.uint8)
        for i, bit in enumerate(bit_values):
            y, x_channel = divmod(i, arr.shape[1] * 2)
            y_channel = x_channel // arr.shape[1]
            x = x_channel % arr.shape[1]
            arr[y, x, y_channel] = (arr[y, x, y_channel] & mask) | (int(bit) << plane)
        Image.fromarray(arr, "RGB").save(out_path, format="PNG", optimize=True)

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        import numpy as np
        from PIL import Image
        arr = np.array(Image.open(stego_path).convert("RGB"))
        plane = max(0, min(7, cfg.plane))
        capacity = arr.shape[0] * arr.shape[1] * 2
        if total_bits > capacity:
            raise CapacityError(f"Requested {total_bits} bits, file holds {capacity}")
        extracted: list[int] = []
        for i in range(total_bits):
            y, x_channel = divmod(i, arr.shape[1] * 2)
            channel = x_channel // arr.shape[1]
            x = x_channel % arr.shape[1]
            extracted.append(int((arr[y, x, channel] >> plane) & 1))
        return bits_to_bytes(extracted)