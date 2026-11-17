# pixelcrypt/operations/split.py
"""Shamir Secret Sharing — split a payload across N stego covers, k-of-N reconstruction."""
from __future__ import annotations

import os
import secrets
from dataclasses import dataclass

PRIME = 0x1FFFFF7          # 2^21 - 9, prime; keeps arithmetic in native ints


@dataclass
class Share:
    index: int              # x coordinate (1..n)
    data: bytes


def _eval_poly(coeffs: list[int], x: int) -> int:
    result = 0
    for c in reversed(coeffs):
        result = (result * x + c) % PRIME
    return result


def make_shares(secret: bytes, n: int, k: int) -> list[Share]:
    """Split secret into n shares; any k reconstruct. Per-byte GF arithmetic."""
    if not (1 <= k <= n):
        raise ValueError("require 1 <= k <= n")
    shares = [bytearray() for _ in range(n)]
    for byte in secret:
        coeffs = [byte] + [secrets.randbelow(PRIME) for _ in range(k - 1)]
        for i in range(1, n + 1):
            shares[i - 1].append(_eval_poly(coeffs, i))
    return [Share(i + 1, bytes(s)) for i, s in enumerate(shares)]


def combine_shares(shares: list[Share]) -> bytes:
    """Lagrange interpolation at x=0. Needs k shares; extra shares are ignored."""
    k = len(shares)
    out = bytearray()
    for j in range(len(shares[0].data)):
        # Lagrange basis over k points
        acc = 0
        for i in range(k):
            xi, yi = shares[i].index, shares[i].data[j]
            num = den = 1
            for m in range(k):
                if m == i:
                    continue
                xm = shares[m].index
                num = (num * (-xm)) % PRIME
                den = (den * (xi - xm)) % PRIME
            acc = (acc + yi * num * pow(den, PRIME - 2, PRIME)) % PRIME
        out.append(acc & 0xFF)
    return bytes(out)


def split_payload_across_covers(payload: bytes, cover_paths: list[str],
                                out_dir: str, k: int, cfg) -> list[str]:
    """High-level: Shamir-split then embed each share in its own cover.
    Returns list of stego output paths."""
    from pixelcrypt.core.encoder import encode
    from pathlib import Path
    n = len(cover_paths)
    if not (1 <= k <= n):
        raise ValueError("require 1 <= k <= n covers")
    shares = make_shares(payload, n, k)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    outs = []
    for cover, share in zip(cover_paths, shares):
        out = str(Path(out_dir) / f"{Path(cover).stem}_share{share.index}.png")
        encode(cover, share.data, out, cfg, show_pipeline=False)
        outs.append(out)
        print(f"  [✓] share {share.index}/{n} → {out}")
    return outs