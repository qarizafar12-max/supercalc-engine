"""
SuperCalc — Graph Plotting Panel
Embeds matplotlib into PyQt6 with multi-function overlay and dark theme.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
                              QPushButton, QLabel, QColorDialog, QScrollArea,
                              QFrame, QDoubleSpinBox, QSizePolicy)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

import numpy as np
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

_COLORS = ["#00d4ff", "#7c3aed", "#ff6b6b", "#34d399", "#f59e0b", "#ec4899"]


class GraphPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._functions = []   # list of (expr_str, color)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 8)
        layout.setSpacing(6)

        # ── Matplotlib canvas ───────────────────────────────────
        self._fig = Figure(facecolor="#0d0d1a", tight_layout=True)
        self._ax = self._fig.add_subplot(111)
        self._style_axes()
        self._canvas = FigureCanvas(self._fig)
        self._canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        toolbar = NavToolbar(self._canvas, self)
        toolbar.setObjectName("graph_toolbar")
        toolbar.setStyleSheet("background: #0f0f1a; color: #e2e8f0; border: none;")

        layout.addWidget(toolbar)
        layout.addWidget(self._canvas, stretch=1)

        # ── X range controls ────────────────────────────────────
        range_row = QHBoxLayout()
        range_row.addWidget(QLabel("x from:"))
        self._x_min = QDoubleSpinBox()
        self._x_min.setRange(-1e6, 1e6)
        self._x_min.setValue(-10)
        self._x_min.setStepType(QDoubleSpinBox.StepType.AdaptiveDecimalStepType)
        self._x_min.valueChanged.connect(self._replot)
        range_row.addWidget(self._x_min)

        range_row.addWidget(QLabel("to:"))
        self._x_max = QDoubleSpinBox()
        self._x_max.setRange(-1e6, 1e6)
        self._x_max.setValue(10)
        self._x_max.setStepType(QDoubleSpinBox.StepType.AdaptiveDecimalStepType)
        self._x_max.valueChanged.connect(self._replot)
        range_row.addWidget(self._x_max)
        range_row.addStretch()

        clear_btn = QPushButton("Clear All")
        clear_btn.setObjectName("btn_clear")
        clear_btn.setFixedHeight(32)
        clear_btn.clicked.connect(self._clear_all)
        range_row.addWidget(clear_btn)
        layout.addLayout(range_row)

        # ── Function input ──────────────────────────────────────
        input_row = QHBoxLayout()
        self._func_input = QLineEdit()
        self._func_input.setPlaceholderText("Enter function: sin(x),  x**2 + 2*x,  log(x)  …")
        self._func_input.returnPressed.connect(self._add_function)
        input_row.addWidget(self._func_input)

        plot_btn = QPushButton("Plot")
        plot_btn.setObjectName("btn_equals")
        plot_btn.setFixedHeight(38)
        plot_btn.setFixedWidth(90)
        plot_btn.clicked.connect(self._add_function)
        input_row.addWidget(plot_btn)
        layout.addLayout(input_row)

        # ── Active functions list ───────────────────────────────
        self._func_list_layout = QVBoxLayout()
        self._func_list_layout.setSpacing(3)
        scroll = QScrollArea()
        scroll.setMaximumHeight(100)
        scroll.setWidgetResizable(True)
        container = QWidget()
        container.setLayout(self._func_list_layout)
        scroll.setWidget(container)
        layout.addWidget(scroll)

        self._error_label = QLabel("")
        self._error_label.setStyleSheet("color: #ff6b6b; font-size: 12px;")
        layout.addWidget(self._error_label)

    def _style_axes(self):
        ax = self._ax
        ax.set_facecolor("#0d0d1a")
        ax.tick_params(colors="#64748b", labelsize=8)
        ax.spines["bottom"].set_color("#1e1e3a")
        ax.spines["top"].set_color("#1e1e3a")
        ax.spines["left"].set_color("#1e1e3a")
        ax.spines["right"].set_color("#1e1e3a")
        ax.set_xlabel("x", color="#64748b", fontsize=10)
        ax.set_ylabel("y", color="#64748b", fontsize=10)
        ax.grid(True, color="#1e1e3a", linestyle="--", linewidth=0.5)
        ax.axhline(0, color="#2d3748", linewidth=0.8)
        ax.axvline(0, color="#2d3748", linewidth=0.8)

    def _add_function(self):
        expr = self._func_input.text().strip()
        if not expr:
            return
        color = _COLORS[len(self._functions) % len(_COLORS)]
        self._functions.append((expr, color))
        self._func_input.clear()
        self._error_label.setText("")
        self._add_func_row(expr, color, len(self._functions) - 1)
        self._replot()

    def _add_func_row(self, expr: str, color: str, idx: int):
        row = QFrame()
        row.setStyleSheet(f"background: {color}18; border-radius: 6px; border: 1px solid {color}40;")
        hl = QHBoxLayout(row)
        hl.setContentsMargins(8, 3, 8, 3)
        lbl = QLabel(f"f(x) = {expr}")
        lbl.setStyleSheet(f"color: {color}; font-size: 12px; background: transparent; border: none;")
        hl.addWidget(lbl)
        hl.addStretch()
        rm = QPushButton("✕")
        rm.setFixedSize(22, 22)
        rm.setStyleSheet("color: #ff6b6b; background: transparent; border: none; font-size: 14px;")
        rm.clicked.connect(lambda _, i=idx: self._remove_function(i))
        hl.addWidget(rm)
        self._func_list_layout.addWidget(row)

    def _remove_function(self, idx: int):
        if 0 <= idx < len(self._functions):
            self._functions.pop(idx)
            # Rebuild list UI
            while self._func_list_layout.count():
                item = self._func_list_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            for i, (expr, color) in enumerate(self._functions):
                self._add_func_row(expr, color, i)
            self._replot()

    def _clear_all(self):
        self._functions.clear()
        while self._func_list_layout.count():
            item = self._func_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._replot()

    def _replot(self):
        self._ax.clear()
        self._style_axes()

        x_min = self._x_min.value()
        x_max = self._x_max.value()
        if x_min >= x_max:
            x_max = x_min + 1

        x = np.linspace(x_min, x_max, 2000)
        import math

        safe_globals = {
            "x": x, "np": np, "math": math,
            "sin": np.sin, "cos": np.cos, "tan": np.tan,
            "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
            "log": np.log10, "ln": np.log, "log2": np.log2,
            "sqrt": np.sqrt, "abs": np.abs, "exp": np.exp,
            "pi": np.pi, "e": np.e,
            "__builtins__": {},
        }

        errors = []
        for expr, color in self._functions:
            try:
                expr_eval = expr.replace("^", "**")
                y = eval(expr_eval, safe_globals)
                if np.isscalar(y):
                    y = np.full_like(x, y)
                # Clip wild values for display
                y = np.where(np.abs(y) > 1e10, np.nan, y)
                self._ax.plot(x, y, color=color, linewidth=2,
                              label=f"f(x) = {expr}", antialiased=True)
            except Exception as e:
                errors.append(f"Error in '{expr}': {e}")

        if self._functions:
            legend = self._ax.legend(facecolor="#12121e", edgecolor="#1e1e3a",
                                      labelcolor="#e2e8f0", fontsize=9)

        self._error_label.setText(" | ".join(errors))
        self._canvas.draw()
