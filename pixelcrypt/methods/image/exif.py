"""EXIF / container-metadata steganography.

Payload lives in the file's metadata container, NOT in pixel data:
  • PNG  → private tEXt chunk ("pixelcrypt-v5")
  • JPEG → COM (0xFFFE) marker segment inserted right after SOI

Payload is base64-encoded with a "PC5:" magic prefix, so:
  - arbitrary binary survives (no latin-1 / charset issues)
  - extraction can verify it found *our* metadata, not someone else's

Trade-off: zero image distortion, but metadata is stripped by most
social platforms, image optimizers, screenshot tools and some messengers.
Use this method for delivery over channels that preserve file metadata
(e-mail attachment, direct file transfer, zip, USB).
"""
from __future__ import annotations

import base64
import struct
from pathlib import Path
from typing import List

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils.bits import bits_to_bytes, bytes_to_bits
from pixelcrypt.exceptions import CapacityError, MediaError

TAG_KEY = "pixelcrypt-v5"
MAGIC = b"PC5:"
JPEG_COM = 0xFFFE
SOI = b"\xff\xd8"

# Capacity ceilings (raw payload bytes, excluding magic + base64 overhead)
PNG_MAX_RAW = 60_000          # tEXt chunk can hold far more; keep it plausible
JPEG_MAX_RAW = 48_000         # COM segment max 65533 → minus base64 inflation


def _b64_wrap(raw: bytes) -> str:
    return base64.b64encode(MAGIC + raw).decode("ascii")


def _b64_unwrap(text: str) -> bytes:
    try:
        blob = base64.b64decode(text.encode("ascii"), validate=True)
    except Exception as e:
        raise MediaError(f"Metadata is not valid base64: {e}") from e
    if not blob.startswith(MAGIC):
        raise MediaError("Metadata present but missing PC5 magic")
    return blob[len(MAGIC):]


@register_method
class EXIFMethod(StegoMethod):
    name = "exif"
    media = MediaType.IMAGE
    extensions = (".png", ".jpg", ".jpeg")
    description = "Metadata stego in PNG tEXt / JPEG COM (zero pixel change)"

    # ── capacity ──
    def capacity_bits(self, cover_path: str) -> int:
        ext = Path(cover_path).suffix.lower()
        if ext in (".jpg", ".jpeg"):
            return JPEG_MAX_RAW * 8
        if ext == ".png":
            return PNG_MAX_RAW * 8
        raise MediaError(f"exif method supports PNG/JPEG, not {ext}")

    # ── embed ──
    def embed(self, cover_path: str, bits: List[int], cfg: Config,
              out_path: str) -> None:
        ext = Path(cover_path).suffix.lower()
        raw = bits_to_bytes(bits)
        # core always hands us whole bytes; guard anyway
        if len(bits) % 8:
            raise MediaError("exif method requires whole-byte payloads")

        if ext == ".png":
            self._embed_png(cover_path, raw, out_path)
        elif ext in (".jpg", ".jpeg"):
            self._embed_jpeg(cover_path, raw, out_path)
        else:
            raise MediaError(f"exif method supports PNG/JPEG, not {ext}")

    # ── extract ──
    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        ext = Path(stego_path).suffix.lower()
        if ext == ".png":
            raw = self._extract_png(stego_path)
        elif ext in (".jpg", ".jpeg"):
            raw = self._extract_jpeg(stego_path)
        else:
            raise MediaError(f"exif method supports PNG/JPEG, not {ext}")
        if total_bits > len(raw) * 8:
            raise CapacityError(
                f"Metadata holds {len(raw) * 8} bits, {total_bits} requested")
        return bits_to_bytes(bytes_to_bits(raw)[:total_bits])

    # ─────────────────────────────────────────────────────────────
    # PNG — private tEXt chunk, all original text chunks preserved
    # ─────────────────────────────────────────────────────────────
    def _embed_png(self, cover: str, raw: bytes, out_path: str) -> None:
        from PIL import Image, PngImagePlugin
        if len(raw) > PNG_MAX_RAW:
            raise CapacityError(
                f"PNG metadata holds {PNG_MAX_RAW:,} B, payload is {len(raw):,} B")

        img = Image.open(cover)
        img.load()                                  # force full decode
        info = PngImagePlugin.PngInfo()
        for k, v in img.info.items():               # keep existing text chunks
            if isinstance(v, str) and k != TAG_KEY:
                try:
                    info.add_text(k, v)
                except Exception:
                    pass
        info.add_text(TAG_KEY, _b64_wrap(raw), zip=False)
        # save without touching pixel data (no conversion, no re-quantization)
        img.save(out_path, format="PNG", pnginfo=info, optimize=False)

    def _extract_png(self, path: str) -> bytes:
        from PIL import Image
        try:
            img = Image.open(path)
            text = img.info.get(TAG_KEY)
        except Exception as e:
            raise MediaError(f"Cannot read PNG: {e}") from e
        if not text:
            raise MediaError(f"No '{TAG_KEY}' tEXt chunk found in {path}")
        return _b64_unwrap(text)

    # ─────────────────────────────────────────────────────────────
    # JPEG — COM marker segment inserted immediately after SOI
    # ─────────────────────────────────────────────────────────────
    def _embed_jpeg(self, cover: str, raw: bytes, out_path: str) -> None:
        if len(raw) > JPEG_MAX_RAW:
            raise CapacityError(
                f"JPEG COM segment holds {JPEG_MAX_RAW:,} B, payload is {len(raw):,} B")
        data = Path(cover).read_bytes()
        if not data.startswith(SOI):
            raise MediaError("Not a JPEG file (missing SOI)")

        payload = _b64_wrap(raw).encode("ascii")
        seg_len = len(payload) + 2                  # length includes itself
        if seg_len > 0xFFFF:
            raise CapacityError(f"COM segment too long: {seg_len} bytes")
        segment = struct.pack(">H", JPEG_COM)[:0] + b"\xff\xfe" + \
                  struct.pack(">H", seg_len) + payload

        # strip any previous PC5 COM segment, then insert ours
        body = self._strip_pc5_com(data)
        Path(out_path).write_bytes(SOI + segment + body[2:])

    def _extract_jpeg(self, path: str) -> bytes:
        data = Path(path).read_bytes()
        if not data.startswith(SOI):
            raise MediaError("Not a JPEG file (missing SOI)")
        i = 2
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                break                                # left marker space
            marker = data[i + 1]
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
            seg = data[i + 4:i + 2 + seg_len]
            if marker == 0xFE and seg.startswith(MAGIC):
                return _b64_unwrap(seg.decode("ascii"))
            if marker == 0xDA:                       # start of scan → stop
                break
            i += 2 + seg_len
        raise MediaError(f"No PC5 COM segment found in {path}")

    @staticmethod
    def _strip_pc5_com(data: bytes) -> bytes:
        """Remove an existing PixelCrypt COM segment so re-embedding is clean."""
        i = 2
        out = bytearray(data[:2])
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                out += data[i:]
                return bytes(out)
            marker = data[i + 1]
            if marker == 0xDA:
                out += data[i:]
                return bytes(out)
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                out += data[i:i + 2]
                i += 2
                continue
            seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
            seg = data[i + 4:i + 2 + seg_len]
            if marker == 0xFE and seg.startswith(MAGIC):
                i += 2 + seg_len                     # drop it
                continue
            out += data[i:i + 2 + seg_len]
            i += 2 + seg_len
        return bytes(out)