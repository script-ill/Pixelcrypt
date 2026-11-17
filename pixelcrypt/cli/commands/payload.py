"""Payload commands: encode, decode, verify."""
from __future__ import annotations

import sys
from pathlib import Path

from pixelcrypt.config import Config
from pixelcrypt.core import encode, decode, verify
from pixelcrypt.exceptions import PixelCryptError


def _cfg_from_args(args, **overrides) -> Config:
    if getattr(args, "profile", ""):
        cfg = Config.from_json(args.profile)
    else:
        cfg = Config()
    cfg.method = getattr(args, "method", cfg.method) or cfg.method
    cfg.password = getattr(args, "password", "") or ""
    cfg.keyfile = getattr(args, "keyfile", "") or ""
    for a in ("cipher", "kdf", "compression"):
        if hasattr(args, a):
            setattr(cfg, a, getattr(args, a))
    if hasattr(args, "kdf_iters"):
        cfg.kdf_iters = args.kdf_iters
    if hasattr(args, "compress"):
        cfg.compress = args.compress
    cfg.plane = getattr(args, "plane", cfg.plane)
    cfg.frame_skip = getattr(args, "frame_skip", cfg.frame_skip)
    cfg.meta_encrypted = getattr(args, "meta_encrypted", False)
    cfg.show_pipeline = not getattr(args, "no_pipeline", False)
    for k, v in overrides.items():
        setattr(cfg, k, v)
    return cfg


def encode_cmd(args) -> int:
    if bool(args.message) == bool(args.file):
        print("  [!] Provide exactly one of --message or --file")
        return 2
    if args.message:
        data, source = args.message.encode("utf-8"), "text_message"
    else:
        p = Path(args.file)
        if not p.is_file():
            print(f"  [!] Payload file not found: {args.file}")
            return 2
        data, source = p.read_bytes(), str(p)

    cfg = _cfg_from_args(args)
    try:
        result = encode(args.input, data, args.output, cfg)
    except PixelCryptError as e:
        print(f"  [✗] {e}")
        return 1
    print(f"  [✓] {args.input} → {args.output}  "
          f"({result.capacity_used_pct:.2f}% capacity, sha256 {result.sha256[:16]}…)")
    return 0


def decode_cmd(args) -> int:
    cfg = _cfg_from_args(args)
    try:
        result = decode(args.input, cfg)
    except PixelCryptError as e:
        print(f"  [✗] {e}")
        return 1

    tag = " (legacy v4)" if result.legacy_v4 else ""
    print(f"  Method: {result.method}{tag} | encrypted: {result.encrypted} | "
          f"sha256: {result.sha256[:16]}…")

    if args.extract:
        Path(args.extract).write_bytes(result.payload)
        print(f"  [✓] Saved {len(result.payload):,} bytes → {args.extract}")
    else:
        try:
            text = result.payload.decode("utf-8")
            print(f"\n  ╔══ MESSAGE ═══════════════════════════╗")
            for line in text.splitlines() or [""]:
                print(f"  ║  {line}")
            print(f"  ╚══════════════════════════════════════╝")
        except UnicodeDecodeError:
            print(f"\n  [i] Binary payload ({len(result.payload):,} bytes) — "
                  f"use --extract to save it.")
    return 0


def verify_cmd(args) -> int:
    cfg = _cfg_from_args(args)
    vr = verify(args.input, cfg)
    status = "✓ OK" if vr.ok else "✗ FAILED"
    print(f"  [{status}] {args.input}")
    print(f"      method: {vr.method} | payload: {vr.payload_len:,} bytes")
    print(f"      detail: {vr.detail}")
    if vr.sha256:
        print(f"      sha256: {vr.sha256}")
    return 0 if vr.ok else 1