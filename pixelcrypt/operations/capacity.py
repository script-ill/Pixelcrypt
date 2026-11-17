# pixelcrypt/operations/capacity.py
"""Capacity table per method for one or more covers."""
from __future__ import annotations

from pixelcrypt.methods import REGISTRY


def capacity_table(path: str) -> list[tuple[str, str, int]]:
    rows = []
    for name, m in sorted(REGISTRY.items()):
        try:
            rows.append((name, m.media.value, m.capacity_bits(path) // 8))
        except Exception:
            rows.append((name, m.media.value, -1))
    return rows


def print_capacity(path: str) -> None:
    print(f"\n  Capacity of {path}:")
    print(f"  {'METHOD':<14} {'MEDIA':<7} {'CAPACITY':>14}")
    print(f"  {'─' * 40}")
    for name, media, cap in capacity_table(path):
        cap_s = f"{cap:>10,} B" if cap >= 0 else "n/a"
        print(f"  {name:<14} {media:<7} {cap_s}")
    print()