"""Analysis commands."""
from __future__ import annotations

from pathlib import Path


def analyze_cmd(args) -> int:
    from pixelcrypt.analysis.compare import analyze_images, analyze_audio
    fn = analyze_audio if args.type == "audio" else analyze_images
    try:
        fn(args.original, args.stego)
    except Exception as e:
        print(f"  [✗] {e}")
        return 1
    return 0


def steganalyze_cmd(args) -> int:
    from pixelcrypt.analysis.steganalyze import print_steganalyze
    print_steganalyze(args.input)
    return 0


def capacity_cmd(args) -> int:
    from pixelcrypt.methods import REGISTRY
    print(f"\n  Capacity of {args.input} per method:")
    print(f"  {'METHOD':<14} {'MEDIA':<7} {'CAPACITY':>14}")
    print(f"  {'─' * 40}")
    for name, m in sorted(REGISTRY.items()):
        try:
            bits = m.capacity_bits(args.input)
            print(f"  {name:<14} {m.media.value:<7} {bits // 8:>10,} B")
        except Exception:
            print(f"  {name:<14} {m.media.value:<7} {'n/a':>14}")
    print()
    return 0


def info_cmd(args) -> int:
    path = args.input
    if not Path(path).is_file():
        print(f"  [!] Not found: {path}")
        return 2
    st = Path(path).stat()
    print(f"\n  File     : {path}")
    print(f"  Size     : {st.st_size:,} bytes")
    print(f"  Modified : {st.st_mtime_fmt if hasattr(st, 'st_mtime_fmt') else ''}"
          f"{__import__('time').strftime('%Y-%m-%d %H:%M', __import__('time').localtime(st.st_mtime))}")
    return capacity_cmd(args)