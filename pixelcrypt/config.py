"""Central configuration dataclass with optional JSON profile persistence."""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict, field
from pathlib import Path


@dataclass
class Config:
    method: str = "lsb"
    password: str = ""
    keyfile: str = ""
    cipher: str = "aes-gcm"        # aes-gcm | chacha20 | aes-gcm-argon2
    kdf: str = "pbkdf2"            # pbkdf2 | argon2
    kdf_iters: int = 600_000
    compress: bool = False
    compression: str = "zlib"      # zlib | lzma | bz2
    plane: int = 1                 # bitplane method
    frame_skip: int = 10           # video method
    meta_encrypted: bool = False   # hide method/cipher in header
    show_pipeline: bool = True
    threads: int = 4
    verbose: bool = False

    @property
    def has_secret(self) -> bool:
        return bool(self.password or self.keyfile)

    def to_json(self, path: str) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    @classmethod
    def from_json(cls, path: str) -> "Config":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        valid = {f for f in cls.__dataclass_fields__}   # ignore unknown keys
        return cls(**{k: v for k, v in data.items() if k in valid})