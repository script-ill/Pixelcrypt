"""QThread workers — every operation runs off the UI thread."""
from __future__ import annotations

from PyQt6.QtCore import QThread, pyqtSignal

from pixelcrypt.config import Config


class EncodeWorker(QThread):
    progress = pyqtSignal(str)            # pipeline step text
    done = pyqtSignal(str, float)         # out_path, capacity_pct
    failed = pyqtSignal(str)

    def __init__(self, cover, data, out, cfg: Config):
        super().__init__()
        self.cover, self.data, self.out, self.cfg = cover, data, out, cfg

    def run(self):
        try:
            from pixelcrypt.core import encode
            r = encode(self.cover, self.data, self.out, self.cfg,
                       show_pipeline=False)
            for s in r.pipeline.steps:
                self.progress.emit(
                    f"{s.phase.value}|{s.name}|{s.description}")
            self.done.emit(self.out, r.capacity_used_pct)
        except Exception as e:
            self.failed.emit(str(e))


class DecodeWorker(QThread):
    progress = pyqtSignal(str)
    done = pyqtSignal(bytes, str)         # payload, method
    failed = pyqtSignal(str)

    def __init__(self, path, cfg: Config):
        super().__init__()
        self.path, self.cfg = path, cfg

    def run(self):
        try:
            from pixelcrypt.core import decode
            r = decode(self.path, self.cfg, show_pipeline=False)
            for s in (r.pipeline.steps if r.pipeline else []):
                self.progress.emit(f"{s.phase.value}|{s.name}|{s.description}")
            self.done.emit(r.payload, r.method)
        except Exception as e:
            self.failed.emit(str(e))


class CapacityWorker(QThread):
    done = pyqtSignal(dict)               # {method: bytes}
    failed = pyqtSignal(str)

    def __init__(self, path):
        super().__init__()
        self.path = path

    def run(self):
        try:
            from pixelcrypt.operations.capacity import capacity_table
            self.done.emit({n: c for n, _, c in capacity_table(self.path)})
        except Exception as e:
            self.failed.emit(str(e))


class AnalyzeWorker(QThread):
    done = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, original, stego, kind="image"):
        super().__init__()
        self.original, self.stego, self.kind = original, stego, kind

    def run(self):
        try:
            from pixelcrypt.analysis.compare import analyze_audio, analyze_images
            fn = analyze_audio if self.kind == "audio" else analyze_images
            self.done.emit(fn(self.original, self.stego))
        except Exception as e:
            self.failed.emit(str(e))


class SteganalyzeWorker(QThread):
    done = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, path):
        super().__init__()
        self.path = path

    def run(self):
        try:
            from pixelcrypt.analysis.steganalyze import steganalyze
            self.done.emit(steganalyze(self.path))
        except Exception as e:
            self.failed.emit(str(e))