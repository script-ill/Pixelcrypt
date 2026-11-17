"""Live console — timestamped, severity-colored, filterable, autoscrolling."""
from __future__ import annotations

import time

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
                             QPushButton, QComboBox, QCheckBox, QLabel)
from PyQt6.QtGui import QFont, QTextCursor, QColor, QTextCharFormat
from PyQt6.QtCore import Qt, pyqtSignal

from pixelcrypt.gui import theme


class LogOutput(QWidget):
    """The live console. Emits nothing — feed it via info/success/warn/error/step/raw."""
    lineAdded = pyqtSignal(int)          # total line count (for status bar)

    MAX_LINES = 5000

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # ── toolbar ──
        bar = QHBoxLayout()
        title = QLabel("◉ LIVE CONSOLE")
        title.setStyleSheet(f"color: {theme.ACCENT}; font-weight: 800; font-size: 11px;")
        bar.addWidget(title)
        bar.addStretch()

        self.filter = QComboBox()
        self.filter.addItems(["all", "info", "ok", "warn", "error", "step"])
        self.filter.setFixedWidth(100)
        self.filter.currentTextChanged.connect(self._apply_filter)
        bar.addWidget(self.filter)

        self.autoscroll = QCheckBox("autoscroll")
        self.autoscroll.setChecked(True)
        bar.addWidget(self.autoscroll)

        clear = QPushButton("clear")
        clear.setFixedWidth(70)
        clear.clicked.connect(self.clear)
        bar.addWidget(clear)
        layout.addLayout(bar)

        # ── text area ──
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setFont(QFont("Cascadia Code", 9))
        self.text.setStyleSheet(f"""
            QTextEdit {{
                background: {theme.BG_MAIN};
                color: {theme.TEXT}; border: 1px solid {theme.BORDER};
                border-radius: 6px; padding: 8px;
            }}
        """)
        self.text.setMinimumHeight(220)
        layout.addWidget(self.text)

        self._lines = 0
        self._html: list[tuple[str, str]] = []       # (severity, html) history

    # ── public API ──
    def _write(self, sev: str, msg: str) -> None:
        color = theme.SEVERITY_COLORS.get(sev, theme.TEXT)
        ts = time.strftime("%H:%M:%S")
        html = (f'<span style="color:{theme.TEXT_DIM};">[{ts}]</span> '
                f'<span style="color:{color};">{msg}</span>')
        self._html.append((sev, html))
        self._lines += 1
        if self._lines > self.MAX_LINES:
            self._html = self._html[-self.MAX_LINES // 2:]
            self._lines = len(self._html)
            self._render_all()
        else:
            if self.filter.currentText() in ("all", sev):
                self.text.append(html)
            if self.autoscroll.isChecked():
                self.text.moveCursor(QTextCursor.MoveOperation.End)
        self.lineAdded.emit(self._lines)

    def raw(self, msg):      self._write("system", msg)
    def info(self, msg):     self._write("info", msg)
    def success(self, msg):  self._write("ok", msg)
    def warn(self, msg):     self._write("warn", msg)
    def error(self, msg):    self._write("error", msg)
    def step(self, num, phase, name):
        self._write("step", f"  [{num:02d}] ▸ {phase} — {name}")

    def clear(self):
        self._html.clear(); self._lines = 0
        self.text.clear()

    def _apply_filter(self, sev: str):
        self._render_all()

    def _render_all(self):
        show = self.filter.currentText()
        self.text.clear()
        for s, html in self._html:
            if show in ("all", s):
                self.text.append(html)
        self.text.moveCursor(QTextCursor.MoveOperation.End)