# pixelcrypt/operations/split.py
"""Shamir Secret Sharing — split a payload across N stego covers, k-of-N reconstruction."""
from __future__ import annotations

import secrets
from dataclasses import dataclass

PRIME = 0x11D              # polynomial modulus for GF(256)
FIELD_SIZE = 256


@dataclass
class Share:
    index: int              # x coordinate (1..n)
    data: bytes


def _eval_poly(coeffs: list[int], x: int) -> int:
    result = 0
    for c in reversed(coeffs):
        result = _gf_mul(result, x) ^ c
    return result


def _gf_mul(a: int, b: int) -> int:
    result = 0
    for _ in range(8):
        if b & 1:
            result ^= a
        high = a & 0x80
        a = (a << 1) & 0xFF
        if high:
            a ^= 0x1D
        b >>= 1
    return result


def _gf_pow(a: int, power: int) -> int:
    result = 1
    while power:
        if power & 1:
            result = _gf_mul(result, a)
        a = _gf_mul(a, a)
        power >>= 1
    return result


def _gf_inv(a: int) -> int:
    if a == 0:
        raise ZeroDivisionError("zero has no multiplicative inverse")
    return _gf_pow(a, FIELD_SIZE - 2)


def make_shares(secret: bytes, n: int, k: int) -> list[Share]:
    """Split secret into n shares; any k reconstruct. Per-byte GF arithmetic."""
    if not (1 <= k <= n):
        raise ValueError("require 1 <= k <= n")
    shares = [bytearray() for _ in range(n)]
    for byte in secret:
        coeffs = [byte] + [secrets.randbelow(FIELD_SIZE) for _ in range(k - 1)]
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
                num = _gf_mul(num, xm)
                den = _gf_mul(den, xi ^ xm)
            acc ^= _gf_mul(yi, _gf_mul(num, _gf_inv(den)))
        out.append(acc)
    return bytes(out)


def split_payload_across_covers(payload: bytes, cover_paths: list[str],
                                out_dir: str, k: int, cfg) -> list[str]:
    """High-level: Shamir-split then embed each share in its own cover.
    Returns list of stego output paths."""
    from pathlib import Path

    from pixelcrypt.core.encoder import encode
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