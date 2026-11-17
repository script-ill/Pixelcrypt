"""MainWindow — cyberdeck shell: header, tabs, live console, status bar."""
from __future__ import annotations

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTabWidget, QLabel, QStatusBar, QSplitter,
                             QMessageBox, QFrame)
from PyQt6.QtCore import Qt, QTimer, QDateTime
from PyQt6.QtGui import QFont

from pixelcrypt.gui import theme
from pixelcrypt.gui.widgets.log_output import LogOutput
from pixelcrypt.gui.widgets.pipeline_view import PipelineView
from pixelcrypt.gui.tabs.encode_tab import EncodeTab
from pixelcrypt.gui.tabs.decode_tab import DecodeTab
from pixelcrypt.gui.tabs.analyze_tab import AnalyzeTab
from pixelcrypt.gui.tabs.destroy_tab import DestroyTab
from pixelcrypt.gui.tabs.info_tab import InfoTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PIXELCRYPT ▞ v5.0 — CYBERDECK")
        self.setGeometry(80, 80, 1280, 860)
        self.setStyleSheet(theme.QSS)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(8)
        root.setContentsMargins(10, 8, 10, 8)

        # ── header banner ──
        header = QFrame()
        header.setStyleSheet(
            f"QFrame {{ background: {theme.BG_PANEL}; border: 1px solid {theme.BORDER};"
            f"border-radius: 8px; }}")
        h = QHBoxLayout(header)
        title_box = QVBoxLayout()
        t1 = QLabel("▚▞ PIXELCRYPT ▚▞")
        t1.setObjectName("titleLabel")
        t2 = QLabel("STEGANOGRAPHY SUITE · 13 METHODS · AES-GCM / CHACHA / ARGON2 · "
                    "by Diriba Abera — github.com/script-ill")
        t2.setObjectName("subtitleLabel")
        title_box.addWidget(t1)
        title_box.addWidget(t2)
        h.addLayout(title_box)
        h.addStretch()

        self.clock = QLabel()
        self.clock.setStyleSheet(
            f"color: {theme.ACCENT}; font-weight: 700; font-size: 14px;")
        h.addWidget(self.clock)
        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._tick)
        self._clock_timer.start(1000)
        self._tick()
        root.addWidget(header)

        # ── splitter: tabs (top) vs live console + pipeline (bottom) ──
        split = QSplitter(Qt.Orientation.Vertical)

        self.tabs = QTabWidget()
        split.addWidget(self.tabs)

        bottom = QSplitter(Qt.Orientation.Horizontal)
        self.pipeline_view = PipelineView()
        bottom.addWidget(self.pipeline_view)
        self.console = LogOutput()
        bottom.addWidget(self.console)
        bottom.setSizes([420, 680])
        split.addWidget(bottom)
        split.setSizes([520, 300])
        root.addWidget(split)

        # ── tabs ──
        self.tabs.addTab(EncodeTab(self.console, self.pipeline_view), "🔐 ENCODE")
        self.tabs.addTab(DecodeTab(self.console, self.pipeline_view), "🔓 DECODE")
        self.tabs.addTab(AnalyzeTab(self.console), "📊 ANALYZE")
        self.tabs.addTab(DestroyTab(self.console), "💥 DESTROY")
        self.tabs.addTab(InfoTab(self.console), "ℹ INFO")

        # ── status bar ──
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.console.lineAdded.connect(
            lambda n: self.status.showMessage(f"console: {n} lines", 3000))
        self.console.raw("PixelCrypt cyberdeck initialized. Ready.")
        self.console.info("Select a tab. All operations stream into this console "
                          "and the pipeline view below.")

    def _tick(self):
        self.clock.setText(QDateTime.currentDateTime().toString("hh:mm:ss  ▞"))

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self, "Exit", "Terminate cyberdeck session?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        event.accept() if reply == QMessageBox.StandardButton.Yes else event.ignore()