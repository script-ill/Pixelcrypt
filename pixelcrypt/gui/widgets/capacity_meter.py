"""Live capacity gauge — updates when cover/method changes."""
from __future__ import annotations

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QProgressBar, QLabel,
                             QHBoxLayout)
from PyQt6.QtCore import Qt

from pixelcrypt.gui import theme


class CapacityMeter(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        row = QHBoxLayout()
        self.label = QLabel("CAPACITY —")
        self.label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 10px; font-weight: 700;")
        row.addWidget(self.label)
        row.addStretch()
        self.pct_label = QLabel("—")
        self.pct_label.setStyleSheet(
            f"color: {theme.ACCENT}; font-size: 10px; font-weight: 800;")
        row.addWidget(self.pct_label)
        layout.addLayout(row)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(10)
        layout.addWidget(self.bar)

    def update_capacity(self, capacity_bytes: int, payload_bytes: int):
        if capacity_bytes <= 0:
            self.label.setText("CAPACITY — n/a")
            self.pct_label.setText("—")
            self.bar.setValue(0)
            return
        pct = min(100.0, 100 * payload_bytes / capacity_bytes)
        self.label.setText(
            f"CAPACITY — {capacity_bytes:,} B total · {payload_bytes:,} B payload")
        self.pct_label.setText(f"{pct:.1f}%")
        self.bar.setValue(int(pct))
        color = theme.ACCENT if pct < 70 else theme.ORANGE if pct < 90 else theme.RED
        self.bar.setStyleSheet(
            f"QProgressBar::chunk {{ background: {color}; border-radius: 5px; }}")