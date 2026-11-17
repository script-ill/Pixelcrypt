"""Encode tab — live pipeline + capacity meter + console streaming."""
from __future__ import annotations

from pathlib import Path

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QComboBox, QPushButton, QLabel, QCheckBox,
                             QFileDialog, QRadioButton, QGroupBox)
from PyQt6.QtCore import QThread

from pixelcrypt.config import Config
from pixelcrypt.methods import REGISTRY
from pixelcrypt.gui.workers import EncodeWorker, CapacityWorker
from pixelcrypt.gui.widgets.drop_area import DropArea
from pixelcrypt.gui.widgets.capacity_meter import CapacityMeter

EXT_OUT = {"wav-lsb": ".wav", "wav-lsb2": ".wav", "echo": ".wav", "phase": ".wav",
           "video-frame": ".mp4", "text-zwc": ".txt", "text-ws": ".txt"}


class EncodeTab(QWidget):
    def __init__(self, console, pipeline_view):
        super().__init__()
        self.console = console
        self.pipeline_view = pipeline_view
        self.worker = None
        self._capacity_bytes = 0

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # ── cover input ──
        cover_group = QGroupBox("COVER MEDIA")
        cg = QVBoxLayout(cover_group)
        row = QHBoxLayout()
        self.in_path = QLineEdit()
        self.in_path.setPlaceholderText("path to cover file (image/audio/video/text)…")
        row.addWidget(self.in_path)
        btn = QPushButton("BROWSE")
        btn.clicked.connect(self._browse)
        row.addWidget(btn)
        cg.addLayout(row)
        drop = DropArea("⇩  DRAG & DROP COVER FILE")
        drop.fileDropped.connect(self._set_cover)
        cg.addWidget(drop)
        layout.addWidget(cover_group)

        # ── config ──
        cfg_group = QGroupBox("OPERATION PARAMETERS")
        cg2 = QVBoxLayout(cfg_group)
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("METHOD"))
        self.method = QComboBox()
        self.method.addItems(sorted(REGISTRY))
        self.method.currentTextChanged.connect(self._method_changed)
        r1.addWidget(self.method, 1)
        r1.addWidget(QLabel("PASSWORD"))
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("AES key (blank = plaintext)")
        r1.addWidget(self.password, 1)
        cg2.addLayout(r1)

        r2 = QHBoxLayout()
        self.msg_radio = QRadioButton("MESSAGE")
        self.msg_radio.setChecked(True)
        self.file_radio = QRadioButton("FILE PAYLOAD")
        r2.addWidget(self.msg_radio)
        r2.addWidget(self.file_radio)
        self.message = QLineEdit()
        self.message.setPlaceholderText("secret message…")
        r2.addWidget(self.message, 1)
        self.payload_file = QLineEdit()
        self.payload_file.setPlaceholderText("payload file path…")
        self.payload_file.setEnabled(False)
        r2.addWidget(self.payload_file, 1)
        self.compress = QCheckBox("COMPRESS")
        self.compress.setChecked(True)
        r2.addWidget(self.compress)
        cg2.addLayout(r2)
        layout.addWidget(cfg_group)

        # ── capacity meter ──
        self.meter = CapacityMeter()
        layout.addWidget(self.meter)

        # ── output + run ──
        r3 = QHBoxLayout()
        r3.addWidget(QLabel("OUTPUT"))
        self.out_path = QLineEdit("stego_out.png")
        r3.addWidget(self.out_path, 1)
        self.run_btn = QPushButton("▶  EXECUTE ENCODE")
        self.run_btn.setObjectName("primary")
        self.run_btn.clicked.connect(self._run)
        r3.addWidget(self.run_btn)
        layout.addLayout(r3)
        layout.addStretch()

        self.msg_radio.toggled.connect(self._payload_mode_changed)
        self.in_path.textChanged.connect(self._refresh_capacity)

    # ── slots ──
    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(self, "Cover file", "", "All Files (*)")
        self._set_cover(path)

    def _set_cover(self, path):
        self.in_path.setText(path)
        if not self.out_path.text().strip() or self.out_path.text() == "stego_out.png":
            ext = EXT_OUT.get(self.method.currentText(), ".png")
            self.out_path.setText(f"stego_out{ext}")

    def _payload_mode_changed(self):
        msg_mode = self.msg_radio.isChecked()
        self.message.setEnabled(msg_mode)
        self.payload_file.setEnabled(not msg_mode)

    def _method_changed(self, name):
        ext = EXT_OUT.get(name, ".png")
        self.out_path.setText(f"stego_out{ext}")
        self._refresh_capacity()

    def _refresh_capacity(self):
        path = self.in_path.text().strip()
        if not path or not Path(path).is_file():
            return
        self._cap_worker = CapacityWorker(path)
        self._cap_worker.done.connect(self._capacity_ready)
        self._cap_worker.failed.connect(lambda e: None)
        self._cap_worker.start()

    def _capacity_ready(self, caps: dict):
        method = self.method.currentText()
        cap_bytes = caps.get(method, 0)
        self._capacity_bytes = cap_bytes
        payload = self._current_payload_size()
        self.meter.update_capacity(cap_bytes, payload)
        self.console.info(
            f"capacity[{method}] = {cap_bytes:,} B · payload {payload:,} B")

    def _current_payload_size(self) -> int:
        if self.msg_radio.isChecked():
            return len(self.message.text().encode("utf-8"))
        pf = self.payload_file.text().strip()
        return Path(pf).stat().st_size if pf and Path(pf).is_file() else 0

    def _run(self):
        cover = self.in_path.text().strip()
        if not cover or not Path(cover).is_file():
            self.console.error("Cover file not found.")
            return
        if self.msg_radio.isChecked():
            data = self.message.text().encode("utf-8")
            if not data:
                self.console.error("Empty message.")
                return
        else:
            pf = self.payload_file.text().strip()
            if not pf or not Path(pf).is_file():
                self.console.error("Payload file not found.")
                return
            data = Path(pf).read_bytes()

        cfg = Config(method=self.method.currentText(),
                     password=self.password.text(),
                     compress=self.compress.isChecked())
        out = self.out_path.text().strip() or "stego_out.png"

        self.run_btn.setEnabled(False)
        self.pipeline_view.begin(f"ENCODE via {cfg.method} → {out}")
        self.console.info(f"⏳ encoding {len(data):,} bytes → {Path(cover).name} "
                          f"[{cfg.method}]")

        self.worker = EncodeWorker(cover, data, out, cfg)
        self.worker.progress.connect(self._on_step)
        self.worker.done.connect(self._on_done)
        self.worker.failed.connect(self._on_fail)
        self.worker.start()

    def _on_step(self, text: str):
        phase, name, detail = text.split("|", 2)
        self.pipeline_view.add_step(phase, name, detail[:70])
        self.console.step(self.pipeline_view._count, phase, name)

    def _on_done(self, out, pct):
        self.pipeline_view.finish(self.pipeline_view._count)
        self.console.success(f"ENCODE COMPLETE → {out} ({pct:.2f}% capacity used)")
        self.run_btn.setEnabled(True)
        self._refresh_capacity()

    def _on_fail(self, err):
        self.console.error(f"ENCODE FAILED: {err}")
        self.pipeline_view.add_system(f"✗ failed: {err}")
        self.run_btn.setEnabled(True)