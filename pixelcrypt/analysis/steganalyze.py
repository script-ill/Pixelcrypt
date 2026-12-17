"""steganalyze() — heuristic suspicion scoring for one file, no original needed.

Combines: chi-square PoV, LSB run-ratio, LSB spatial autocorrelation.
Score 0–100: ≥60 stego likely, ≥30 suspicious, else likely clean.
"""
from __future__ import annotations

from itertools import pairwise
from pathlib import Path

from pixelcrypt.utils import dependencies as deps


def steganalyze(path: str) -> dict:
    ext = Path(path).suffix.lower()
    if ext in (".wav", ".wave"):
        return _audio(path)
    if ext in (".txt", ".md"):
        return _text(path)
    return _image(path)


def _verdict(score: int, findings: list[str]) -> dict:
    verdict = ("STEGO LIKELY" if score >= 60 else
               "SUSPICIOUS" if score >= 30 else "LIKELY CLEAN")
    return {"score": score, "verdict": verdict, "findings": findings}


def _image(path: str) -> dict:
    deps.require("PIL", "pillow"); deps.require("numpy", "numpy")
    import numpy as np
    from PIL import Image
    arr = np.array(Image.open(path).convert("RGB"))
    flat = arr.ravel()
    findings: list[str] = []
    score = 0

    # 1) Chi-square PoV on all channels
    from pixelcrypt.analysis.chi_square import chi_square_test
    chi = chi_square_test(flat.tolist())
    findings.append(chi.detail)
    if chi.suspicious:
        score += 40

    # 2) LSB run ratio — random bits flip ~50% of steps
    lsb = flat & 1
    runs = 1 + int((np.diff(lsb) != 0).sum())
    ratio = runs / len(lsb)
    findings.append(f"lsb_run_ratio={ratio:.4f} (natural images < ~0.49)")
    if ratio > 0.497:
        score += 30

    # 3) LSB spatial autocorrelation — adjacent pixels correlate naturally
    corr = float(np.corrcoef(lsb[:-1].astype(float),
                             lsb[1:].astype(float))[0, 1])
    findings.append(f"lsb_corr={corr:+.4f} (natural images ~0.1–0.5)")
    if abs(corr) < 0.02:
        score += 30

    result = _verdict(min(score, 100), findings)
    result["file"] = path
    return result


def _audio(path: str) -> dict:
    import wave
    with wave.open(path, "rb") as w:
        frames = w.readframes(w.getnframes())
        sw = w.getsampwidth()
    bits = [frames[i * sw] & 1 for i in range(len(frames) // sw)]
    flips = sum(1 for a, b in pairwise(bits) if a != b)
    ratio = flips / max(1, len(bits) - 1)
    score = 60 if ratio > 0.497 else 25 if ratio > 0.49 else 0
    result = _verdict(score, [f"lsb_run_ratio={ratio:.4f}"])
    result["file"] = path
    return result


def _text(path: str) -> dict:
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    zw = sum(text.count(c) for c in ("\u200b", "\u200c", "\u200d", "\ufeff"))
    trail_ws = sum(1 for line in text.splitlines()
                   if line != line.rstrip() and set(line[len(line.rstrip()):]) <= {" ", "\t"})
    findings = [f"zero_width_chars={zw}", f"trailing_ws_lines={trail_ws}"]
    score = (60 if zw > 8 else 30 if zw > 0 else 0) + (20 if trail_ws > 20 else 0)
    result = _verdict(min(score, 100), findings)
    result["file"] = path
    return result


def print_steganalyze(path: str) -> None:
    r = steganalyze(path)
    print(f"\n  ╔══ STEGANALYZE: {path} ══╗")
    for f in r["findings"]:
        print(f"  ║  {f}")
    print(f"  ║  Score: {r['score']}/100 → {r['verdict']}")
    print("  ╚══════════════════════════════════════╝")