"""ASCII banner + method tables for the CLI."""
from __future__ import annotations

import textwrap

from pixelcrypt import __version__

BANNER = r"""
╔═══════════════════════════════════════════════════════════════════════════╗
║  PIXELCRYPT v%s  —  IMAGE · AUDIO · VIDEO · TEXT  STEGANOGRAPHY SUITE
╠═══════════════════════════════════════════════════════════════════════════╣
║  CRYPTO:  AES-256-GCM · CHACHA20-POLY1305 · PBKDF2 · ARGON2ID · KEYFILE
║  INTERFACE: CLI · GUI · BATCH · INTERACTIVE · API
╚═══════════════════════════════════════════════════════════════════════════╝
""" % __version__


def print_banner() -> None:
    print(BANNER)


def print_methods() -> None:
    from pixelcrypt.constants import MediaType
    from pixelcrypt.methods import REGISTRY
    print(f"\n  Registered methods ({len(REGISTRY)}):")
    for media in MediaType:
        rows = [(n, m.description) for n, m in sorted(REGISTRY.items())
                if m.media == media]
        if not rows:
            continue
        print(f"\n  [{media.value.upper()}]")
        for name, desc in rows:
            print(f"    {name:<14} {textwrap.shorten(desc, 64)}")
    print()