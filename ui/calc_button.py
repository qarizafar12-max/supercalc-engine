"""
CalcButton — Styled QPushButton with hover glow animation.
Shared by all calculator panels.
"""
from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, pyqtProperty, Qt
from PyQt6.QtGui import QColor, QPainter


class CalcButton(QPushButton):
    STYLE_IDS = {
        "number":    "btn_number",
        "operator":  "btn_operator",
        "equals":    "btn_equals",
        "clear":     "btn_clear",
        "backspace": "btn_backspace",
        "sci":       "btn_sci",
        "prog":      "btn_prog",
        "toggle":    "btn_toggle",
    }

    def __init__(self, label: str, style: str = "number", parent=None):
        super().__init__(label, parent)
        self.setObjectName(self.STYLE_IDS.get(style, "btn_number"))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(label)
