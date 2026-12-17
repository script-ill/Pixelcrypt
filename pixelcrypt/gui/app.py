# pixelcrypt/gui/app.py
from __future__ import annotations


def run_gui() -> int:
    try:
        from PyQt6.QtWidgets import QApplication

        from pixelcrypt.gui.main_window import MainWindow
    except ImportError:
        print("  [!] PyQt6 required: pip install PyQt6")
        return 1
    app = QApplication([])
    app.setStyle("Fusion")
    win = MainWindow()
    win.show()
    return app.exec()