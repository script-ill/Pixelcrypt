"""Video frame-sampled LSB (ported from v4)."""
from __future__ import annotations

from typing import List

from pixelcrypt.methods import register_method
from pixelcrypt.methods.base import StegoMethod
from pixelcrypt.constants import MediaType
from pixelcrypt.config import Config
from pixelcrypt.utils import dependencies as deps
from pixelcrypt.utils.bits import bits_to_bytes
from pixelcrypt.exceptions import CapacityError, MediaError


@register_method
class VideoFrameMethod(StegoMethod):
    name = "video-frame"
    media = MediaType.VIDEO
    extensions = (".mp4", ".avi", ".mov", ".mkv", ".webm")
    description = "LSB embedding in every Nth video frame"

    def _cap(self, path: str):
        deps.require("cv2", "opencv-python")
        import cv2
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            raise MediaError(f"Could not open video: {path}")
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        return w, h, n

    def capacity_bits(self, cover_path: str) -> int:
        w, h, n = self._cap(cover_path)
        frames_used = max(1, n // 10)
        return frames_used * w * h * 3

    def embed(self, cover_path: str, bits: List[int], cfg: Config, out_path: str) -> None:
        deps.require("cv2", "opencv-python")
        import cv2
        cap = cv2.VideoCapture(cover_path)
        if not cap.isOpened():
            raise MediaError(f"Could not open video: {cover_path}")
        fps = cap.get(cv2.CAP_PROP_FPS)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))

        skip = max(1, cfg.frame_skip)
        bit_idx, frame_no = 0, 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_no % skip == 0 and bit_idx < len(bits):
                flat = frame.ravel()
                take = min(len(bits) - bit_idx, len(flat))
                flat[:take] = (flat[:take] & 0xFE) | np_bits(bits[bit_idx:bit_idx + take])
                bit_idx += take
            writer.write(frame)
            frame_no += 1
        cap.release(); writer.release()
        if bit_idx < len(bits):
            raise CapacityError(
                f"Video capacity exhausted: embedded {bit_idx}/{len(bits)} bits")

    def extract(self, stego_path: str, total_bits: int, cfg: Config) -> bytes:
        deps.require("cv2", "opencv-python")
        import cv2
        cap = cv2.VideoCapture(stego_path)
        if not cap.isOpened():
            raise MediaError(f"Could not open video: {stego_path}")
        skip = max(1, cfg.frame_skip)
        bits: List[int] = []
        frame_no = 0
        while len(bits) < total_bits:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_no % skip == 0:
                flat = frame.ravel()
                take = min(total_bits - len(bits), len(flat))
                bits.extend((flat[:take] & 1).tolist())
            frame_no += 1
        cap.release()
        if len(bits) < total_bits:
            raise CapacityError(f"Only {len(bits)}/{total_bits} bits recoverable from video")
        return bits_to_bytes(bits)


def np_bits(chunk: List[int]):
    import numpy as np
    return np.asarray(chunk, dtype=np.uint8)