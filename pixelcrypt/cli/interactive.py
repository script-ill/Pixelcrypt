"""Interactive menu mode — guided encode/decode without remembering flags."""
from __future__ import annotations

from pathlib import Path

from pixelcrypt.config import Config
from pixelcrypt.core import decode, encode
from pixelcrypt.methods import REGISTRY

MENU = """
  ┌─────────────────────────────────────────┐
  │  1) Encode (hide data)                  │
  │  2) Decode (extract data)               │
  │  3) List methods                        │
  │  4) Capacity check                      │
  │  q) Quit                                │
  └─────────────────────────────────────────┘
"""


def _ask(prompt: str, default: str = "") -> str:
    val = input(f"  {prompt}").strip()
    return val or default


def run_interactive() -> int:
    print(MENU)
    while True:
        choice = _ask("choice> ").lower()
        if choice == "q":
            return 0
        if choice == "1":
            _do_encode()
        elif choice == "2":
            _do_decode()
        elif choice == "3":
            for n, m in sorted(REGISTRY.items()):
                print(f"  {n:<14} {m.description}")
        elif choice == "4":
            path = _ask("file> ")
            for n, m in sorted(REGISTRY.items()):
                try:
                    print(f"  {n:<14} {m.capacity_bits(path) // 8:,} bytes")
                except Exception:
                    pass
        else:
            print(MENU)


def _do_encode() -> None:
    cover = _ask("cover file> ")
    if not Path(cover).is_file():
        print("  [!] not found"); return
    print(f"  methods: {', '.join(sorted(REGISTRY))}")
    method = _ask("method [lsb]> ", "lsb")
    msg = _ask("message> ")
    out = _ask("output file> ") or "stego_out.png"
    password = _ask("password (enter=none)> ")
    cfg = Config(method=method, password=password, compress=bool(password))
    try:
        result = encode(cover, msg.encode("utf-8"), out, cfg)
        print(f"  [✓] → {out} ({result.capacity_used_pct:.2f}% capacity)")
    except Exception as e:
        print(f"  [✗] {e}")


def _do_decode() -> None:
    path = _ask("stego file> ")
    if not Path(path).is_file():
        print("  [!] not found"); return
    password = _ask("password (enter=none)> ")
    extract = _ask("extract to file (enter=print)> ")
    cfg = Config(password=password)
    try:
        result = decode(path, cfg)
        if extract:
            Path(extract).write_bytes(result.payload)
            print(f"  [✓] saved → {extract}")
        else:
            print(f"  payload: {result.payload.decode('utf-8', errors='replace')}")
    except Exception as e:
        print(f"  [✗] {e}")