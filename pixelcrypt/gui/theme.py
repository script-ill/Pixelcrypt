"""Cyberdeck theme — colors, QSS stylesheet, ANSI-ish severity palette."""

ACCENT = "#00ff88"
ACCENT_DIM = "#0f6e42"
BG_MAIN = "#07070f"
BG_PANEL = "#0d0d1c"
BG_CARD = "#12122a"
BG_INPUT = "#161632"
BORDER = "#23234a"
TEXT = "#c8c8e0"
TEXT_DIM = "#6a6a90"
RED = "#ff5566"
ORANGE = "#ffaa44"
BLUE = "#55aaff"
PURPLE = "#aa66ff"

SEVERITY_COLORS = {
    "debug": "#6a6a90", "info": BLUE, "ok": ACCENT,
    "warn": ORANGE, "error": RED, "step": PURPLE, "system": TEXT_DIM,
}

QSS = f"""
* {{ font-family: 'Cascadia Code', 'Consolas', 'Fira Code', monospace; }}
QMainWindow, QWidget {{ background-color: {BG_MAIN}; color: {TEXT}; }}
QLabel#titleLabel {{
    font-size: 22px; font-weight: 800; color: {ACCENT};
    letter-spacing: 4px; padding: 6px;
}}
QLabel#subtitleLabel {{ color: {TEXT_DIM}; font-size: 11px; }}
QTabWidget::pane {{
    border: 1px solid {BORDER}; border-radius: 6px;
    background: {BG_PANEL}; top: -1px;
}}
QTabBar::tab {{
    background: transparent; color: {TEXT_DIM};
    padding: 10px 22px; margin-right: 2px;
    border: 1px solid transparent; border-bottom: none;
    border-top-left-radius: 6px; border-top-right-radius: 6px;
    font-weight: 700; font-size: 12px;
}}
QTabBar::tab:hover {{ color: {TEXT}; background: {BG_CARD}; }}
QTabBar::tab:selected {{
    color: {ACCENT}; background: {BG_PANEL};
    border: 1px solid {BORDER}; border-bottom: 2px solid {ACCENT};
}}
QPushButton {{
    background: {BG_CARD}; color: {TEXT};
    border: 1px solid {BORDER}; border-radius: 6px;
    padding: 9px 18px; font-weight: 700;
}}
QPushButton:hover {{ border-color: {ACCENT}; color: {ACCENT}; background: #1a1a3e; }}
QPushButton:pressed {{ background: {ACCENT_DIM}; }}
QPushButton:disabled {{ color: {TEXT_DIM}; border-color: {BORDER}; }}
QPushButton#primary {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {ACCENT_DIM}, stop:1 #0a4a8a);
    color: #fff; border: none; font-size: 13px; padding: 12px;
}}
QPushButton#primary:hover {{ background: {ACCENT}; color: #000; }}
QPushButton#danger {{ border-color: {RED}; color: {RED}; }}
QPushButton#danger:hover {{ background: {RED}; color: #000; }}
QLineEdit, QComboBox, QSpinBox {{
    background: {BG_INPUT}; color: {TEXT};
    border: 1px solid {BORDER}; border-radius: 6px; padding: 8px;
    selection-background-color: {ACCENT_DIM};
}}
QLineEdit:focus, QComboBox:focus {{ border-color: {ACCENT}; }}
QCheckBox, QRadioButton {{ color: {TEXT}; spacing: 6px; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: 15px; height: 15px; }}
QTextEdit, QPlainTextEdit, QTreeWidget {{
    background: {BG_PANEL}; color: {TEXT};
    border: 1px solid {BORDER}; border-radius: 6px;
}}
QHeaderView::section {{
    background: {BG_CARD}; color: {TEXT_DIM};
    border: none; padding: 6px; font-weight: 700;
}}
QProgressBar {{
    background: {BG_INPUT}; border: 1px solid {BORDER};
    border-radius: 6px; text-align: center; color: {TEXT}; height: 18px;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {ACCENT_DIM}, stop:1 {ACCENT});
    border-radius: 5px;
}}
QScrollBar:vertical {{
    background: {BG_PANEL}; width: 10px; border: none;
}}
QScrollBar::handle:vertical {{
    background: {BORDER}; border-radius: 5px; min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: {ACCENT_DIM}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QGroupBox {{
    border: 1px solid {BORDER}; border-radius: 6px;
    margin-top: 12px; padding-top: 6px; color: {TEXT_DIM}; font-weight: 700;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; }}
QToolTip {{
    background: {BG_CARD}; color: {ACCENT};
    border: 1px solid {ACCENT}; padding: 4px;
}}
QStatusBar {{ background: {BG_PANEL}; color: {TEXT_DIM}; }}
"""


def severity_qss(color: str) -> str:
    return f"color: {color};"