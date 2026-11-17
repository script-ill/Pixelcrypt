"""pixelcrypt CLI — argparse tree and command dispatch."""
from __future__ import annotations

import argparse
import sys

from pixelcrypt import __version__
from pixelcrypt.cli.banner import print_banner, print_methods
from pixelcrypt.utils.logging import setup_logging

METHODS = ["lsb", "lsb-scatter", "lsb-match", "bitplane", "pvd", "dct",
           "wav-lsb", "wav-lsb2", "echo", "video-frame", "text-zwc", "text-ws"]
CIPHERS = ["aes-gcm", "chacha20", "aes-gcm-argon2"]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pixelcrypt",
        description="PixelCrypt v5 — multi-media steganography suite",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  pixelcrypt encode -i cover.png -m "secret" -o out.png -p pass123 --compress
  pixelcrypt encode -i audio.wav -f data.bin -o stego.wav --method wav-lsb2
  pixelcrypt decode -i out.png -p pass123 --extract recovered.zip
  pixelcrypt verify -i out.png -p pass123
  pixelcrypt steganalyze -i suspect.png
  pixelcrypt capacity -i cover.png
  pixelcrypt destroy -f secret.png -p 5
  pixelcrypt batch-enc "covers/*.png" -d payload.bin -o out_dir
  pixelcrypt selftest
  pixelcrypt methods
  pixelcrypt interactive
""")
    p.add_argument("--version", action="version", version=f"pixelcrypt {__version__}")
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("--logfile", default="", help="rotating log file")
    sub = p.add_subparsers(dest="command")

    # ── encode ──
    enc = sub.add_parser("encode", help="Hide data in a cover file")
    enc.add_argument("-i", "--input", required=True)
    enc.add_argument("-o", "--output", required=True)
    enc.add_argument("-m", "--message")
    enc.add_argument("-f", "--file")
    enc.add_argument("--method", choices=METHODS, default="lsb")
    enc.add_argument("-p", "--password")
    enc.add_argument("--keyfile")
    enc.add_argument("--cipher", choices=CIPHERS, default="aes-gcm")
    enc.add_argument("--kdf", choices=["pbkdf2", "argon2"], default="pbkdf2")
    enc.add_argument("--kdf-iters", type=int, default=600_000)
    enc.add_argument("--compress", action="store_true")
    enc.add_argument("--compression", choices=["zlib", "lzma", "bz2"], default="zlib")
    enc.add_argument("--plane", type=int, default=1)
    enc.add_argument("--frame-skip", type=int, default=10)
    enc.add_argument("--meta-encrypted", action="store_true")
    enc.add_argument("--no-pipeline", action="store_true")
    enc.add_argument("--profile", help="Load JSON config profile")

    # ── decode ──
    dec = sub.add_parser("decode", help="Extract hidden data")
    dec.add_argument("-i", "--input", required=True)
    dec.add_argument("--extract", help="Save payload to file instead of stdout")
    dec.add_argument("-p", "--password")
    dec.add_argument("--keyfile")
    dec.add_argument("--method", choices=METHODS, help="hint (optional)")
    dec.add_argument("--frame-skip", type=int, default=10)
    dec.add_argument("--plane", type=int, default=1)
    dec.add_argument("--no-pipeline", action="store_true")

    # ── verify ──
    ver = sub.add_parser("verify", help="Integrity check without output")
    ver.add_argument("-i", "--input", required=True)
    ver.add_argument("-p", "--password")
    ver.add_argument("--keyfile")

    # ── analyze (needs original) ──
    ana = sub.add_parser("analyze", help="Compare original vs stego")
    ana.add_argument("-o", "--original", required=True)
    ana.add_argument("-s", "--stego", required=True)
    ana.add_argument("--type", choices=["image", "audio"], default="image")

    # ── steganalyze (single file) ──
    stg = sub.add_parser("steganalyze", help="Suspicion score for one file")
    stg.add_argument("-i", "--input", required=True)

    # ── capacity ──
    cap = sub.add_parser("capacity", help="Capacity of a cover for every method")
    cap.add_argument("-i", "--input", required=True)

    # ── info ──
    info = sub.add_parser("info", help="Media metadata & capacity")
    info.add_argument("-i", "--input", required=True)

    # ── destroy ──
    des = sub.add_parser("destroy", help="Securely wipe files")
    des.add_argument("-f", "--files", nargs="+", required=True)
    des.add_argument("-p", "--passes", type=int, default=3)
    des.add_argument("--yes", action="store_true", help="skip confirmation")

    # ── batch ──
    benc = sub.add_parser("batch-enc", help="Batch encode")
    benc.add_argument("input_glob")
    benc.add_argument("-d", "--data", required=True)
    benc.add_argument("-o", "--output", required=True)
    benc.add_argument("--method", choices=METHODS, default="lsb")
    benc.add_argument("-p", "--password")
    benc.add_argument("--compress", action="store_true")

    bdec = sub.add_parser("batch-dec", help="Batch decode")
    bdec.add_argument("input_glob")
    bdec.add_argument("-o", "--output", default="extracted")
    bdec.add_argument("-p", "--password")
    bdec.add_argument("--method", choices=METHODS)

    # ── selftest / methods / interactive / gui ──
    sub.add_parser("selftest", help="Round-trip test all methods")
    sub.add_parser("methods", help="List registered methods")
    sub.add_parser("interactive", help="Interactive menu mode")
    sub.add_parser("gui", help="Launch PyQt6 GUI")

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv if argv is not None else sys.argv[1:])
    setup_logging(verbose=args.verbose, logfile=args.logfile)

    if args.command == "gui":
        from pixelcrypt.gui.app import run_gui
        return run_gui()
    if args.command == "interactive":
        from pixelcrypt.cli.interactive import run_interactive
        return run_interactive()
    if args.command == "methods":
        print_banner(); print_methods(); return 0

    print_banner()

    from pixelcrypt.cli import commands as cmd
    dispatch = {
        "encode":      cmd.encode_cmd,
        "decode":      cmd.decode_cmd,
        "verify":      cmd.verify_cmd,
        "analyze":     cmd.analyze_cmd,
        "steganalyze": cmd.steganalyze_cmd,
        "capacity":    cmd.capacity_cmd,
        "info":        cmd.info_cmd,
        "destroy":     cmd.destroy_cmd,
        "batch-enc":   cmd.batch_enc_cmd,
        "batch-dec":   cmd.batch_dec_cmd,
        "selftest":    cmd.selftest_cmd,
    }
    try:
        return dispatch[args.command](args) or 0
    except KeyboardInterrupt:
        print("\n  [!] Interrupted")
        return 130
    except Exception as e:
        import logging
        logging.getLogger("pixelcrypt").debug("Command failed", exc_info=True)
        print(f"  [✗] {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())