"""Original-vs-stego comparison (PSNR/MSE/chi2) + diff visualizations."""
from __future__ import annotations

import math
from pathlib import Path

from pixelcrypt.utils import dependencies as deps


def analyze_images(original: str, stego: str, out_dir: str = ".") -> dict:
    deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
    import numpy as np
    from PIL import Image

    o = np.array(Image.open(original).convert("RGB")).astype(np.int16)
    s = np.array(Image.open(stego).convert("RGB")).astype(np.int16)
    if o.shape != s.shape:
        raise ValueError(f"Dimension mismatch: {o.shape} vs {s.shape}")

    diff = np.abs(o - s)
    mse = float((diff ** 2).mean())
    psnr = 10 * math.log10(255 ** 2 / mse) if mse > 0 else float("inf")
    lsb_altered = int(((o & 1) != (s & 1)).sum())

    # diff map + LSB heatmap
    out = Path(out_dir)
    Image.fromarray(np.clip(diff * 8, 0, 255).astype("uint8")).save(out / "analysis_diffmap.png")
    heat = np.zeros(o.shape[:2], dtype="uint8")
    changed = ((o & 1) != (s & 1)).any(axis=2)
    heat[changed] = 255
    Image.fromarray(heat, "L").save(out / "analysis_lsb_heatmap.png")

    from pixelcrypt.analysis.chi_square import chi_square_test
    chi = chi_square_test(s.ravel().tolist())

    report = {
        "dimensions": f"{o.shape[1]}x{o.shape[0]}",
        "max_diff": int(diff.max()), "mse": mse, "psnr_db": round(psnr, 2),
        "lsb_altered": lsb_altered,
        "lsb_altered_pct": 100 * lsb_altered / o.size,
        "chi2_stego": chi.statistic, "chi2_verdict": chi.detail,
        "artifacts": [str(out / "analysis_diffmap.png"),
                      str(out / "analysis_lsb_heatmap.png")],
    }
    for k, v in report.items():
        print(f"  {k:<16}: {v}")
    return report


def analyze_audio(original: str, stego: str) -> dict:
    import wave
    with wave.open(original, "rb") as w:
        op, of = w.getparams(), w.readframes(w.getnframes())
    with wave.open(stego, "rb") as w:
        _sp, sf = w.readframes(w.getnframes())
    n = min(len(of), len(sf))
    diffs = [abs(a - b) for a, b in zip(of[:n], sf[:n])]
    lsb_altered = sum(1 for a, b in zip(of[:n], sf[:n]) if (a & 1) != (b & 1))
    report = {
        "duration_sec": round(op.nframes / op.framerate, 2),
        "sample_rate": op.framerate, "channels": op.nchannels,
        "max_diff": max(diffs), "mean_diff": sum(diffs) / n,
        "lsb_altered_pct": 100 * lsb_altered / n,
    }
    for k, v in report.items():
        print(f"  {k:<16}: {v}")
    return report