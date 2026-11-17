# pixelcrypt/utils/bits.py
"""Bit-level primitives shared by every stego method."""
import random
from typing import List


def bytes_to_bits(data: bytes) -> List[int]:
    """Expand bytes to a flat list of bits, MSB-first per byte."""
    return [(byte >> i) & 1 for byte in data for i in range(7, -1, -1)]


def bits_to_bytes(bits: List[int]) -> bytes:
    """Pack a bit list back to bytes. Trailing bits < 8 are discarded."""
    out = bytearray()
    for i in range(0, len(bits) - (len(bits) % 8), 8):
        b = 0
        for bit in bits[i:i + 8]:
            b = (b << 1) | bit
        out.append(b)
    return bytes(out)


def prng_permutation(length: int, seed: str) -> List[int]:
    """Deterministic Fisher–Yates permutation from a string seed."""
    rng = random.Random(seed)
    perm = list(range(length))
    rng.shuffle(perm)
    return perm


def bits_needed(byte_count: int) -> int:
    return byte_count * 8