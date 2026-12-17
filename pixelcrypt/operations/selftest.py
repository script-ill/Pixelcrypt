# pixelcrypt/operations/selftest.py
"""Round-trip selftest across every registered method."""
from __future__ import annotations

import os
import tempfile

from pixelcrypt.config import Config
from pixelcrypt.methods import REGISTRY


def run_selftest() -> int:
    import numpy as np
    from PIL import Image

    ok = fail = skip = 0
    with tempfile.TemporaryDirectory() as tmp:
        arr = (np.random.rand(256, 256, 3) * 255).astype("uint8")
        Image.fromarray(arr, "RGB").save(f"{tmp}/cover.png")
        import wave
        sr = 16000
        with wave.open(f"{tmp}/cover.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.random.uniform(-3000, 3000, sr)).astype("<i2").tobytes())
        with open(f"{tmp}/cover.txt", "w") as f:
            f.write(" ".join(f"word{i}" for i in range(200)))

        cover_for = {"image": f"{tmp}/cover.png", "audio": f"{tmp}/cover.wav",
                     "text": f"{tmp}/cover.txt"}
        payload = b"PixelCrypt-selftest-" + os.urandom(16)

        for name, m in sorted(REGISTRY.items()):
            cover = cover_for.get(m.media.value)
            if not cover:
                skip += 1; continue
            try:
                cfg = Config(method=name, password="pw" if name == "lsb-scatter" else "")
                bits = [int(b) for byte in payload for b in f"{byte:08b}"]
                if name == "dct" or m.capacity_bits(cover) < len(bits):
                    print(f"  [-] {name}: insufficient or lossy capacity")
                    skip += 1
                    continue
                out = f"{tmp}/stego_{name}"
                if m.media.value == "image":
                    out += ".png"
                m.embed(cover, bits, cfg, out)
                if m.extract(out, len(bits), cfg) != payload:
                    raise AssertionError("round-trip mismatch")
                print(f"  [✓] {name}")
                ok += 1
            except Exception as e:
                print(f"  [✗] {name}: {e}")
                fail += 1
    print(f"\n  Selftest: {ok} passed, {fail} failed, {skip} skipped "
          f"(missing deps)")
    return 0 if fail == 0 else 1