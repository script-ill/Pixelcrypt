"""Drag & drop target with glow-on-hover."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QLabel

from pixelcrypt.gui import theme


class DropArea(QLabel):
    fileDropped = pyqtSignal(str)

    def __init__(self, text="⇩ drop file here", parent=None):
        super().__init__(parent)
        self.setText(text)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(72)
        self._style(hover=False)
        self.setAcceptDrops(True)

    def _style(self, hover: bool):
        self.setStyleSheet(f"""
            QLabel {{
                border: 2px dashed {theme.ACCENT if hover else theme.BORDER};
                border-radius: 8px; padding: 14px;
                background: {'#0a2a1a' if hover else theme.BG_CARD};
                color: {theme.ACCENT if hover else theme.TEXT_DIM};
                font-size: 12px;
            }}
        """)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            self._style(hover=True)

    def dragLeaveEvent(self, e):
        self._style(hover=False)

    def dropEvent(self, e):
        self._style(hover=False)
        files = [u.toLocalFile() for u in e.mimeData().urls()]
        if files:
            self.fileDropped.emit(files[0])