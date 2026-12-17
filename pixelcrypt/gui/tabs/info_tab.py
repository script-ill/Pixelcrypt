# pixelcrypt/gui/tabs/info_tab.py
from __future__ import annotations

from pathlib import Path

from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from pixelcrypt.gui.theme import ACCENT, TEXT_DIM
from pixelcrypt.gui.workers import CapacityWorker


class InfoTab(QWidget):
    def __init__(self, console):
        super().__init__()
        self.console = console
        layout = QVBoxLayout(self)
        r = QHBoxLayout()
        self.path = QLineEdit(); self.path.setPlaceholderText("cover file…")
        r.addWidget(self.path, 1)
        btn = QPushButton("MEASURE")
        btn.setObjectName("primary")
        btn.clicked.connect(self._run)
        r.addWidget(btn)
        layout.addLayout(r)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["METHOD", "MEDIA", "CAPACITY"])
        self.table.setColumnWidth(0, 160); self.table.setColumnWidth(1, 100)
        layout.addWidget(self.table)

    def _run(self):
        path = self.path.text().strip()
        if not Path(path).is_file():
            self.console.error("File not found."); return
        self.w = CapacityWorker(path)
        self.w.done.connect(self._fill)
        self.w.failed.connect(lambda e: self.console.error(e))
        self.w.start()

    def _fill(self, caps: dict):
        self.table.setRowCount(len(caps))
        for i, (name, cap) in enumerate(sorted(caps.items())):
            self.table.setItem(i, 0, QTableWidgetItem(name))
            self.table.setItem(i, 1, QTableWidgetItem("—"))
            item = QTableWidgetItem(f"{cap:,} B" if cap >= 0 else "n/a")
            item.setForeground(QColor(ACCENT if cap >= 0 else TEXT_DIM))
            self.table.setItem(i, 2, item)
        self.console.success(f"capacity measured: {len(caps)} methods")