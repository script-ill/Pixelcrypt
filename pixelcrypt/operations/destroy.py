# pixelcrypt/operations/destroy.py
"""Multi-pass secure file destruction (ported from v4)."""
from __future__ import annotations

import os
from pathlib import Path

CHUNK = 8192


def secure_destroy(paths: list[str], passes: int = 3,
                   confirm: bool = True) -> list[str]:
    if confirm:
        reply = input(f"  [⚠] Permanently destroy {len(paths)} file(s)? [yes/no] ")
        if reply.strip().lower() != "yes":
            print("  [i] Aborted.")
            return []
    patterns = [b"\xff", b"\x00", None]      # None → random
    destroyed = []
    for fpath in paths:
        p = Path(fpath)
        if not p.is_file():
            print(f"  [!] Not found: {fpath}")
            continue
        size = p.stat().st_size
        print(f"  [→] Wiping {fpath} ({size:,} bytes), {passes} passes")
        with open(p, "wb") as f:
            for pas in range(passes):
                pat = patterns[pas % len(patterns)]
                block = (os.urandom(CHUNK) if pat is None else pat * CHUNK)
                remaining = size
                f.seek(0)
                while remaining > 0:
                    n = min(CHUNK, remaining)
                    f.write(block[:n]); remaining -= n
                f.flush(); os.fsync(f.fileno())
        rand = p.parent / (os.urandom(8).hex() + ".del")
        p.rename(rand); os.remove(rand)
        destroyed.append(fpath)
        print(f"  [✓] Destroyed: {fpath}")
    return destroyed