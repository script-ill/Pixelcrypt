"""Chi-square PoV (Pairs of Values) attack — classic LSB detection.

Exploits the fact that LSB replacement equalizes histogram counts of
value pairs (2i, 2i+1). Natural images have imbalanced pairs; embedded
LSB payloads drive them toward equality.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ChiSquareResult:
    statistic: float
    p_values: list[float]          # per-channel attack progression
    suspicious: bool
    detail: str


def chi_square_pairs(values: list[int]) -> float:
    """Chi-square statistic over PoV pairs (2i, 2i+1) for one channel."""
    hist = [0.0] * 256
    for v in values:
        hist[v] += 1
    stat = 0.0
    for i in range(0, 256, 2):
        total = hist[i] + hist[i + 1]
        if total == 0:
            continue
        expected = total / 2
        stat += (hist[i] - expected) ** 2 / expected
        stat += (hist[i + 1] - expected) ** 2 / expected
    return stat


def chi_square_test(pixels_flat: list[int]) -> ChiSquareResult:
    stat = chi_square_pairs(pixels_flat)
    # Rule of thumb: fully-randomized LSBs → statistic ≈ number of pairs ≈ 128
    suspicious = stat < 100.0
    label = "LOW — pairs equalized, LSB stego likely" if suspicious else "natural imbalance — likely clean"
    detail = f"chi2={stat:.2f} ({label})"
    return ChiSquareResult(
        statistic=stat,
        p_values=[],
        suspicious=suspicious,
        detail=detail,
    )