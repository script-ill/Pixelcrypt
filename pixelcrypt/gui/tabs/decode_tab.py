# pixelcrypt/gui/tabs/decode_tab.py
from __future__ import annotations

from pathlib import Path

from PyQt6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from pixelcrypt.gui.widgets.drop_area import DropArea
from pixelcrypt.gui.workers import DecodeWorker


class DecodeTab(QWidget):
    def __init__(self, console, pipeline_view):
        super().__init__()
        self.console, self.pv = console, pipeline_view
        self.worker = None
        layout = QVBoxLayout(self)

        grp = QGroupBox("STEGO FILE")
        g = QVBoxLayout(grp)
        r = QHBoxLayout()
        self.path = QLineEdit(); r.addWidget(self.path, 1)
        b = QPushButton("BROWSE")
        b.clicked.connect(lambda: self.path.setText(
            QFileDialog.getOpenFileName(self, "Stego", "", "All Files (*)")[0]))
        r.addWidget(b)
        g.addLayout(r)
        drop = DropArea("⇩  DRAG & DROP STEGO FILE")
        drop.fileDropped.connect(self.path.setText)
        g.addWidget(drop)
        layout.addWidget(grp)

        grp2 = QGroupBox("SECRETS & OUTPUT")
        g2 = QHBoxLayout(grp2)
        g2.addWidget(QLabel("PASSWORD"))
        self.password = QLineEdit(); self.password.setEchoMode(QLineEdit.EchoMode.Password)
        g2.addWidget(self.password, 1)
        g2.addWidget(QLabel("EXTRACT TO"))
        self.extract = QLineEdit(); self.extract.setPlaceholderText("blank = print")
        g2.addWidget(self.extract, 1)
        layout.addWidget(grp2)

        self.run_btn = QPushButton("🔓  EXECUTE DECODE")
        self.run_btn.setObjectName("primary")
        self.run_btn.clicked.connect(self._run)
        layout.addWidget(self.run_btn)
        layout.addStretch()

    def _run(self):
        path = self.path.text().strip()
        if not path or not Path(path).is_file():
            self.console.error("Stego file not found."); return
        self.run_btn.setEnabled(False)
        self.pv.begin(f"DECODE ← {Path(path).name}")
        from pixelcrypt.config import Config
        self.worker = DecodeWorker(path, Config(password=self.password.text()))
        self.worker.progress.connect(self._step)
        self.worker.done.connect(self._done)
        self.worker.failed.connect(self._fail)
        self.worker.start()

    def _step(self, text):
        phase, name, detail = text.split("|", 2)
        self.pv.add_step(phase, name, detail[:70])
        self.console.step(self.pv._count, phase, name)

    def _done(self, payload, method):
        self.pv.finish(self.pv._count)
        self.console.success(f"DECODE OK — {len(payload):,} bytes via {method}")
        out = self.extract.text().strip()
        if out:
            Path(out).write_bytes(payload)
            self.console.success(f"saved → {out}")
        else:
            self.console.raw(payload.decode("utf-8", errors="replace")[:2000])
        self.run_btn.setEnabled(True)

    def _fail(self, err):
        self.console.error(f"DECODE FAILED: {err}")
        self.pv.add_system(f"✗ {err}")
        self.run_btn.setEnabled(True)