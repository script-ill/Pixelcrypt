# pixelcrypt/analysis/histogram.py
"""Histogram export (matplotlib optional — always writes raw CSV)."""
from __future__ import annotations

from pathlib import Path

from pixelcrypt.utils import dependencies as deps


def export_histogram(image_path: str, out_csv: str, out_png: str = "") -> str:
    deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
    import numpy as np
    from PIL import Image
    flat = np.array(Image.open(image_path).convert("RGB")).ravel()
    hist = np.bincount(flat, minlength=256)
    Path(out_csv).write_text(
        "value,count\n" + "\n".join(f"{i},{c}" for i, c in enumerate(hist)),
        encoding="utf-8")
    if out_png:
        try:
            import matplotlib.pyplot as plt
            plt.figure(figsize=(10, 4)); plt.bar(range(256), hist)
            plt.title(f"Histogram: {Path(image_path).name}")
            plt.savefig(out_png, dpi=120); plt.close()
        except ImportError:
            pass   # CSV only
    return out_csv