# pixelcrypt/analysis/report.py
"""JSON session report export."""
from __future__ import annotations

import json
import time
from pathlib import Path


class SessionReport:
    def __init__(self):
        self.events: list[dict] = []
        self.started = time.time()

    def add(self, kind: str, **data) -> None:
        self.events.append({"t": time.strftime("%H:%M:%S"), "kind": kind, **data})

    def save(self, path: str) -> str:
        Path(path).write_text(json.dumps({
            "tool": "pixelcrypt", "version": "5.0.0",
            "started": self.started, "events": self.events,
        }, indent=2, default=str), encoding="utf-8")
        return path