"""DCT-domain embedding (F5-style) — vectorized via scipy, pure-numpy fallback.

Huge speedup over v4: the per-block 4-nested Python loops are replaced with
block-wise matrix DCT (8×8 DCT-II via matrix multiplication).
"""
from __future__ import annotations

from typing import List

import numpy as np

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils import dependencies as deps
from pixelcrypt.utils.bits import bits_to_bytes
from pixelcrypt.exceptions import CapacityError

# Standard JPEG luminance quantization table
Q_TABLE = np.array([
    [16, 11, 10, 16, 24, 40, 51, 61],
    [12, 12, 14, 19, 26, 58, 60, 55],
    [14, 13, 16, 24, 40, 57, 69, 56],
    [14, 17, 22, 29, 51, 87, 80, 62],
    [18, 22, 37, 56, 68, 109, 103, 77],
    [24, 35, 55, 64, 81, 104, 113, 92],
    [49, 64, 78, 87, 103, 121, 120, 101],
    [72, 92, 95, 98, 112, 100, 103, 99],
], dtype=np.float64)

# 8×8 DCT-II basis matrix (orthonormal)
_DCT_M = np.array([
    [np.cos((2 * i + 1) * u * np.pi / 16) * (np.sqrt(0.5) if u == 0 else 1.0)
     for i in range(8)] for u in range(8)], dtype=np.float64) * 0.5


def _dct_blocks(blocks: np.ndarray) -> np.ndarray:
    """2D DCT of an (N,8,8) stack via matrix multiplication."""
    return _DCT_M @ blocks @ _DCT_M.T


def _idct_blocks(coeffs: np.ndarray) -> np.ndarray:
    """Inverse 2D DCT (DCT-III): transpose the basis application."""
    return _DCT_M.T @ coeffs @ _DCT_M


def _to_blocks(y: np.ndarray) -> np.ndarray:
    h, w = y.shape
    hb, wb = h // 8, w // 8
    return y[:hb * 8, :wb * 8].reshape(hb, 8, wb, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)


def _from_blocks(blocks: np.ndarray, h: int, w: int) -> np.ndarray:
    hb, wb = h // 8, w // 8
    out = blocks.reshape(hb, wb, 8, 8).transpose(0, 2, 1, 3).reshape(hb * 8, wb * 8)
    full = np.zeros((h, w), dtype=out.dtype)
    full[:hb * 8, :wb * 8] = out
    return full


@register_method
class DCTMethod(StegoMethod):
    """F5-style embedding into non-zero AC coefficients of the Y channel."""
    name = "dct"
    media = MediaType.IMAGE
    extensions = (".png", ".bmp", ".tif", ".tiff")
    description = "DCT coefficient embedding (JPEG-compatible, F5-style)"

    def capacity_bits(self, cover_path: str) -> int:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        from PIL import Image
        h, w = Image.open(cover_path).convert("RGB").size[::-1]
        blocks = (h // 8) * (w // 8)
        return blocks * 63 // 2          # ~half of AC coeffs non-zero (heuristic)

    def _y_channel(self, path: str) -> tuple:
        from PIL import Image
        img = Image.open(path).convert("YCbCr")
        ycbcr = np.array(img)
        return ycbcr[:, :, 0].astype(np.float64), ycbcr

    def embed(self, cover_path: str, bits: List[int], cfg: Config, out_path: str) -> None:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        from PIL import Image
        y, ycbcr, shape = (*self._y_channel(cover_path), None)
        h, w = y.shape
        blocks = _to_blocks(y)
        coeffs = np.round(_dct_blocks(blocks) / Q_TABLE).astype(np.int32)

        # AC mask: all positions except DC (0,0)
        ac_mask = np.ones((8, 8), dtype=bool); ac_mask[0, 0] = False
        ac_positions = np.where(ac_mask.ravel())[0]

        flat_bits = np.asarray(bits, dtype=np.int32)
        bi = 0
        for b in range(coeffs.shape[0]):
            if bi >= len(flat_bits):
                break
            ac = coeffs[b].ravel()[ac_positions]
            nonzero = np.abs(ac) > 0
            usable = np.where(nonzero)[0]
            for k in usable:
                if bi >= len(flat_bits):
                    break
                pos = ac_positions[k]
                coeff = coeffs[b].ravel()[pos]
                parity = int(abs(coeff)) % 2
                want = int(flat_bits[bi])
                if parity != want:
                    magnitude = max(abs(int(coeff)) - 1, 1)
                    sign = 1 if coeff >= 0 else -1
                    coeffs[b].ravel()[pos] = magnitude * sign
                bi += 1

        dequant = coeffs * Q_TABLE
        y_new = _from_blocks(_idct_blocks(dequant), h, w)
        ycbcr[:, :, 0] = np.clip(np.round(y_new), 0, 255).astype(np.uint8)
        Image.fromarray(ycbcr, "YCbCr").convert("RGB").save(
            out_path, format="PNG", optimize=True)

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
        y, _ = self._y_channel(stego_path)
        h, w = y.shape
        coeffs = np.round(_dct_blocks(_to_blocks(y)) / Q_TABLE).astype(np.int32)
        ac_mask = np.ones((8, 8), dtype=bool); ac_mask[0, 0] = False
        ac_positions = np.where(ac_mask.ravel())[0]

        bits: List[int] = []
        for b in range(coeffs.shape[0]):
            if len(bits) >= total_bits:
                break
            ac = coeffs[b].ravel()[ac_positions]
            for coeff in ac[np.abs(ac) > 0]:
                bits.append(int(abs(coeff)) % 2)
                if len(bits) >= total_bits:
                    break
        return bits_to_bytes(bits[:total_bits])