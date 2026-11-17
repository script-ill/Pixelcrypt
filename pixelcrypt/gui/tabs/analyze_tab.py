# pixelcrypt/gui/tabs/analyze_tab.py
from __future__ import annotations
from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QTextEdit, QComboBox, QGroupBox)
from pixelcrypt.gui.workers import SteganalyzeWorker, AnalyzeWorker


class AnalyzeTab(QWidget):
    def __init__(self, console):
        super().__init__()
        self.console = console
        layout = QVBoxLayout(self)

        grp = QGroupBox("STEGANALYSIS")
        g = QVBoxLayout(grp)
        r = QHBoxLayout()
        self.path = QLineEdit(); self.path.setPlaceholderText("suspect file…")
        r.addWidget(self.path, 1)
        btn = QPushButton("⚡ SCAN")
        btn.setObjectName("primary")
        btn.clicked.connect(self._scan)
        r.addWidget(btn)
        g.addLayout(r)
        self.result = QTextEdit(); self.result.setReadOnly(True); self.result.setMinimumHeight(140)
        g.addWidget(self.result)
        layout.addWidget(grp)

        grp2 = QGroupBox("DIFFERENTIAL (original vs stego)")
        g2 = QHBoxLayout(grp2)
        self.orig = QLineEdit(); self.orig.setPlaceholderText("original…")
        self.stego = QLineEdit(); self.stego.setPlaceholderText("stego…")
        g2.addWidget(self.orig); g2.addWidget(self.stego)
        b2 = QPushButton("COMPARE")
        b2.clicked.connect(self._compare)
        g2.addWidget(b2)
        layout.addWidget(grp2)
        layout.addStretch()

    def _scan(self):
        path = self.path.text().strip()
        if not Path(path).is_file():
            self.console.error("File not found."); return
        self.console.info(f"scanning {path}…")
        self.w = SteganalyzeWorker(path)
        self.w.done.connect(self._scan_done)
        self.w.failed.connect(lambda e: self.console.error(e))
        self.w.start()

    def _scan_done(self, r):
        lines = [f"VERDICT : {r['verdict']}   score {r['score']}/100"]
        lines += [f"  · {f}" for f in r["findings"]]
        self.result.setPlainText("\n".join(lines))
        (self.console.success if r["score"] < 30 else self.console.warn)(
            f"steganalyze: {r['verdict']} ({r['score']}/100)")

    def _compare(self):
        o, s = self.orig.text().strip(), self.stego.text().strip()
        if not (Path(o).is_file() and Path(s).is_file()):
            self.console.error("Both files required."); return
        self.w2 = AnalyzeWorker(o, s)
        self.w2.done.connect(lambda rep: (self.result.setPlainText(
            "\n".join(f"{k:<18}: {v}" for k, v in rep.items())),
            self.console.success("analysis complete")))
        self.w2.failed.connect(lambda e: self.console.error(e))
        self.w2.start()