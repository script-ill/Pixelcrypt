"""Pipeline view — steps appear live as the worker reports them."""
from __future__ import annotations

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QTreeWidget,
                             QTreeWidgetItem, QHBoxLayout, QPushButton)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt

from pixelcrypt.gui import theme


class PipelineView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        bar = QHBoxLayout()
        title = QLabel("⣿ STEP PIPELINE")
        title.setStyleSheet(f"color: {theme.PURPLE}; font-weight: 800; font-size: 11px;")
        bar.addWidget(title)
        bar.addStretch()
        clear = QPushButton("reset")
        clear.setFixedWidth(70)
        clear.clicked.connect(self.reset)
        bar.addWidget(clear)
        layout.addLayout(bar)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["#", "Phase", "Step", "Detail"])
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(True)
        self.tree.setColumnWidth(0, 40)
        self.tree.setColumnWidth(1, 150)
        self.tree.setColumnWidth(2, 230)
        self.tree.setFont(QFont("Cascadia Code", 8))
        layout.addWidget(self.tree)

        self._count = 0

    def reset(self):
        self.tree.clear()
        self._count = 0

    def begin(self, title: str):
        self.reset()
        self.add_system(f"▶ {title}")

    def add_step(self, phase: str, name: str, detail: str = ""):
        self._count += 1
        item = QTreeWidgetItem([f"{self._count:02d}", phase, name, detail])
        item.setForeground(1, QColor(theme.PURPLE))
        item.setForeground(2, QColor(theme.ACCENT))
        item.setForeground(3, QColor(theme.TEXT_DIM))
        self.tree.addTopLevelItem(item)
        self.tree.scrollToBottom()

    def add_system(self, text: str):
        item = QTreeWidgetItem(["", "", text, ""])
        item.setForeground(2, QColor(theme.ORANGE))
        self.tree.addTopLevelItem(item)
        self.tree.scrollToBottom()

    def finish(self, total: int):
        self.add_system(f"✓ pipeline complete — {total} steps")