# pixelcrypt/gui/tabs/destroy_tab.py
from __future__ import annotations
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
                             QPushButton, QSpinBox, QLabel, QMessageBox)
from pixelcrypt.gui.theme import RED


class DestroyTab(QWidget):
    def __init__(self, console):
        super().__init__()
        self.console = console
        layout = QVBoxLayout(self)
        self.files = QTextEdit()
        self.files.setPlaceholderText("paths to destroy — one per line")
        self.files.setMaximumHeight(160)
        layout.addWidget(self.files)
        r = QHBoxLayout()
        r.addWidget(QLabel("PASSES"))
        self.passes = QSpinBox(); self.passes.setRange(1, 10); self.passes.setValue(3)
        r.addWidget(self.passes); r.addStretch()
        layout.addLayout(r)
        btn = QPushButton("💥 SECURE DESTROY — IRREVERSIBLE")
        btn.setObjectName("danger")
        btn.clicked.connect(self._run)
        layout.addWidget(btn)
        layout.addStretch()

    def _run(self):
        files = [f.strip() for f in self.files.toPlainText().splitlines() if f.strip()]
        if not files:
            self.console.error("No files specified."); return
        reply = QMessageBox.warning(
            self, "CONFIRM", f"Permanently destroy {len(files)} file(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        from pixelcrypt.operations.destroy import secure_destroy
        destroyed = secure_destroy(files, self.passes.value(), confirm=False)
        self.console.warn(f"destroyed {len(destroyed)} file(s)")