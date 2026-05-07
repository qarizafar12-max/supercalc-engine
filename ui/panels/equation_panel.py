"""
SuperCalc — Equation Solver Panel
Uses SymPy to symbolically solve single and multi-variable equations.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QTextEdit, QFrame,
                              QScrollArea, QSizePolicy)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from core.math_engine import MathEngine


_EXAMPLES = [
    "x**2 - 4 = 0",
    "x**3 - 6*x**2 + 11*x - 6 = 0",
    "2*x + 3 = 7",
    "sin(x) = 0.5",
    "x**2 + x + 1 = 0",
    "log(x) = 2",
    "x**4 - 1 = 0",
]


class EquationPanel(QWidget):
    def __init__(self, math_engine: MathEngine, parent=None):
        super().__init__(parent)
        self.engine = math_engine
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        # Title
        title = QLabel("Equation Solver")
        title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        title.setStyleSheet("color: #e2e8f0;")
        layout.addWidget(title)

        subtitle = QLabel(
            "Enter any equation in terms of x (or any variable). "
            "Supports polynomial, trig, log and more via SymPy."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #64748b; font-size: 12px;")
        layout.addWidget(subtitle)

        # ── Input card ──────────────────────────────────────────
        card = QFrame()
        card.setObjectName("display_frame")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(10)

        input_row = QHBoxLayout()
        self._eq_input = QLineEdit()
        self._eq_input.setPlaceholderText("e.g.  x**2 - 4 = 0  or  2*x + 3 = 7")
        self._eq_input.setFont(QFont("Consolas", 13))
        self._eq_input.returnPressed.connect(self._solve)
        input_row.addWidget(self._eq_input)

        solve_btn = QPushButton("Solve")
        solve_btn.setObjectName("btn_equals")
        solve_btn.setFixedHeight(40)
        solve_btn.setFixedWidth(100)
        solve_btn.clicked.connect(self._solve)
        input_row.addWidget(solve_btn)
        card_layout.addLayout(input_row)

        clear_btn = QPushButton("Clear")
        clear_btn.setObjectName("btn_clear")
        clear_btn.setFixedHeight(32)
        clear_btn.setFixedWidth(80)
        clear_btn.clicked.connect(self._clear)
        card_layout.addWidget(clear_btn, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addWidget(card)

        # ── Result area ──────────────────────────────────────────
        result_label = QLabel("SOLUTIONS")
        result_label.setObjectName("section_title")
        layout.addWidget(result_label)

        self._result_display = QTextEdit()
        self._result_display.setReadOnly(True)
        self._result_display.setFont(QFont("Consolas", 14))
        self._result_display.setStyleSheet(
            "background:#12121e; color:#00d4ff; border:1px solid #00d4ff30;"
            "border-radius:12px; padding:14px;"
        )
        self._result_display.setMinimumHeight(120)
        layout.addWidget(self._result_display)

        # ── Steps / notes ─────────────────────────────────────────
        self._steps_display = QTextEdit()
        self._steps_display.setReadOnly(True)
        self._steps_display.setFont(QFont("Segoe UI", 11))
        self._steps_display.setStyleSheet(
            "background:#0f0f1a; color:#94a3b8; border:1px solid #1e1e3a;"
            "border-radius:10px; padding:10px;"
        )
        self._steps_display.setMaximumHeight(100)
        layout.addWidget(self._steps_display)

        # ── Examples row ─────────────────────────────────────────
        examples_label = QLabel("QUICK EXAMPLES")
        examples_label.setObjectName("section_title")
        layout.addWidget(examples_label)

        scroll = QScrollArea()
        scroll.setMaximumHeight(50)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        ex_container = QWidget()
        ex_row = QHBoxLayout(ex_container)
        ex_row.setContentsMargins(0, 0, 0, 0)
        ex_row.setSpacing(6)
        for ex in _EXAMPLES:
            btn = QPushButton(ex)
            btn.setObjectName("btn_sci")
            btn.setFixedHeight(28)
            btn.clicked.connect(lambda _, e=ex: self._use_example(e))
            ex_row.addWidget(btn)
        ex_row.addStretch()
        scroll.setWidget(ex_container)
        layout.addWidget(scroll)

        layout.addStretch()

    def _solve(self):
        equation = self._eq_input.text().strip()
        if not equation:
            return

        self._result_display.setText("Solving…")
        self._steps_display.clear()

        result = self.engine.solve_equation(equation)

        self._result_display.setText(result)
        self._steps_display.setText(
            f"Equation:  {equation}\n"
            f"Method:    SymPy symbolic solver\n"
            f"Note:      Complex roots shown in a+bi form"
        )

    def _clear(self):
        self._eq_input.clear()
        self._result_display.clear()
        self._steps_display.clear()

    def _use_example(self, example: str):
        self._eq_input.setText(example)
        self._solve()
