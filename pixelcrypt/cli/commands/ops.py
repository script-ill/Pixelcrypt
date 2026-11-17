"""Operational commands: destroy, batch, selftest."""
from __future__ import annotations

import glob as globmod
import os
import time
from pathlib import Path

CHUNK = 8192


def destroy_cmd(args) -> int:
    if not args.yes:
        reply = input(f"  [⚠] Permanently destroy {len(args.files)} file(s)? [yes/no] ")
        if reply.strip().lower() != "yes":
            print("  [i] Aborted.")
            return 1
    _secure_destroy(args.files, args.passes)
    return 0


def _secure_destroy(paths, passes: int) -> None:
    patterns = [b"\xff", b"\x00", None]
    for fpath in paths:
        p = Path(fpath)
        if not p.is_file():
            print(f"  [!] Not found: {fpath}")
            continue
        size = p.stat().st_size
        print(f"  [→] Wiping {fpath} ({size:,} bytes)")
        with open(p, "wb") as f:
            for pas in range(passes):
                pat = patterns[pas % len(patterns)]
                block = (os.urandom(16) * (CHUNK // 16)) if pat is None else pat * CHUNK
                remaining = size
                f.seek(0)
                while remaining > 0:
                    n = min(CHUNK, remaining)
                    f.write(block[:n])
                    remaining -= n
                f.flush(); os.fsync(f.fileno())
                print(f"      pass {pas + 1}/{passes} done")
        rand = p.parent / (os.urandom(8).hex() + ".del")
        p.rename(rand); os.remove(rand)
        print(f"  [✓] Destroyed: {fpath}")


def batch_enc_cmd(args) -> int:
    covers = sorted(globmod.glob(args.input_glob))
    if not covers:
        print(f"  [!] No files match: {args.input_glob}")
        return 2
    data = Path(args.data).read_bytes()
    os.makedirs(args.output, exist_ok=True)
    from pixelcrypt.config import Config
    from pixelcrypt.core import encode
    ext = ".wav" if args.method.startswith("wav") or args.method == "echo" else \
          ".mp4" if args.method == "video-frame" else ".txt" if args.method.startswith("text") else ".png"
    ok = fail = 0
    for i, cover in enumerate(covers, 1):
        out = str(Path(args.output) / f"{Path(cover).stem}_stego{ext}")
        try:
            encode(cover, data, out,
                   Config(method=args.method, password=args.password or "",
                          compress=args.compress),
                   show_pipeline=False)
            print(f"  [{i}/{len(covers)}] ✓ {cover} → {out}")
            ok += 1
        except Exception as e:
            print(f"  [{i}/{len(covers)}] ✗ {cover}: {e}")
            fail += 1
    print(f"\n  [✓] Batch: {ok} ok, {fail} failed")
    return 0 if fail == 0 else 1


def batch_dec_cmd(args) -> int:
    files = sorted(globmod.glob(args.input_glob))
    if not files:
        print(f"  [!] No files match: {args.input_glob}")
        return 2
    os.makedirs(args.output, exist_ok=True)
    from pixelcrypt.config import Config
    from pixelcrypt.core import decode
    ok = fail = 0
    for i, f in enumerate(files, 1):
        out = str(Path(args.output) / f"{Path(f).stem}_extracted.bin")
        try:
            cfg = Config(method=args.method or "", password=args.password or "")
            cfg.method = args.method or cfg.method
            result = decode(f, cfg, show_pipeline=False)
            Path(out).write_bytes(result.payload)
            print(f"  [{i}/{len(files)}] ✓ {f} → {out} ({len(result.payload):,} B)")
            ok += 1
        except Exception as e:
            print(f"  [{i}/{len(files)}] ✗ {f}: {e}")
            fail += 1
    print(f"\n  [✓] Batch decode: {ok} ok, {fail} failed")
    return 0 if fail == 0 else 1


def selftest_cmd(args) -> int:
    from pixelcrypt.operations.selftest import run_selftest
    return run_selftest()