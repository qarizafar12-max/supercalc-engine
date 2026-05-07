"""
SuperCalc — Matrix Calculator Panel
Add, subtract, multiply, transpose, inverse, determinant, eigenvalues.
"""
import numpy as np
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                              QLabel, QLineEdit, QPushButton, QSpinBox,
                              QTextEdit, QFrame, QSizePolicy, QTabWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from core.matrix_engine import MatrixEngine


class MatrixInputWidget(QWidget):
    """A dynamic grid of QLineEdits representing a matrix."""
    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        self._rows = 2
        self._cols = 2
        self._label_text = label
        self._cells = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        header = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        lbl.setStyleSheet("color: #00d4ff;")
        header.addWidget(lbl)
        header.addStretch()

        dim_label = QLabel("Rows:")
        header.addWidget(dim_label)
        self._row_spin = QSpinBox()
        self._row_spin.setRange(1, 5)
        self._row_spin.setValue(2)
        self._row_spin.setFixedWidth(50)
        self._row_spin.valueChanged.connect(self._rebuild)
        header.addWidget(self._row_spin)

        dim_label2 = QLabel("Cols:")
        header.addWidget(dim_label2)
        self._col_spin = QSpinBox()
        self._col_spin.setRange(1, 5)
        self._col_spin.setValue(2)
        self._col_spin.setFixedWidth(50)
        self._col_spin.valueChanged.connect(self._rebuild)
        header.addWidget(self._col_spin)
        layout.addLayout(header)

        self._grid_frame = QFrame()
        self._grid_frame.setObjectName("display_frame")
        self._grid_layout = QGridLayout(self._grid_frame)
        self._grid_layout.setSpacing(4)
        layout.addWidget(self._grid_frame)
        self._rebuild()

    def _rebuild(self):
        self._rows = self._row_spin.value()
        self._cols = self._col_spin.value()
        # Clear old cells
        while self._grid_layout.count():
            item = self._grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._cells = []
        for r in range(self._rows):
            row_cells = []
            for c in range(self._cols):
                le = QLineEdit("0")
                le.setFixedWidth(60)
                le.setFixedHeight(36)
                le.setAlignment(Qt.AlignmentFlag.AlignCenter)
                le.setStyleSheet(
                    "background:#12121e; color:#e2e8f0; border:1px solid #1e1e3a;"
                    "border-radius:6px; font-size:14px; padding:2px;"
                )
                self._grid_layout.addWidget(le, r, c)
                row_cells.append(le)
            self._cells.append(row_cells)

    def get_matrix(self) -> np.ndarray:
        data = []
        for row in self._cells:
            data.append([float(c.text() or "0") for c in row])
        return np.array(data)

    def set_matrix(self, m: np.ndarray):
        r, c = m.shape
        self._row_spin.setValue(r)
        self._col_spin.setValue(c)
        for ri in range(min(r, self._rows)):
            for ci in range(min(c, self._cols)):
                self._cells[ri][ci].setText(f"{m[ri, ci]:.4g}")


class MatrixPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.engine = MatrixEngine()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        title = QLabel("Matrix Calculator")
        title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        title.setStyleSheet("color: #e2e8f0;")
        layout.addWidget(title)

        # Matrix inputs side by side
        matrices_row = QHBoxLayout()
        self._mat_a = MatrixInputWidget("Matrix A")
        self._mat_b = MatrixInputWidget("Matrix B")
        matrices_row.addWidget(self._mat_a)
        matrices_row.addSpacing(12)
        matrices_row.addWidget(self._mat_b)
        layout.addLayout(matrices_row)

        # Operations buttons
        ops_label = QLabel("OPERATIONS")
        ops_label.setObjectName("section_title")
        layout.addWidget(ops_label)

        ops_grid = QGridLayout()
        ops_grid.setSpacing(6)

        operations = [
            ("A + B",       self._add),
            ("A − B",       self._sub),
            ("A × B",       self._mul),
            ("Aᵀ",          self._transpose_a),
            ("A⁻¹",         self._inverse_a),
            ("det(A)",      self._det_a),
            ("Bᵀ",          self._transpose_b),
            ("B⁻¹",         self._inverse_b),
            ("det(B)",      self._det_b),
            ("rank(A)",     self._rank_a),
            ("eigenval(A)", self._eigen_a),
            ("Clear",       self._clear_result),
        ]

        for i, (label, fn) in enumerate(operations):
            btn = QPushButton(label)
            btn.setObjectName("btn_sci")
            btn.setMinimumHeight(38)
            btn.clicked.connect(fn)
            ops_grid.addWidget(btn, i // 4, i % 4)
        layout.addLayout(ops_grid)

        # Result area
        result_label = QLabel("RESULT")
        result_label.setObjectName("section_title")
        layout.addWidget(result_label)

        self._result_display = QTextEdit()
        self._result_display.setReadOnly(True)
        self._result_display.setFont(QFont("Consolas", 12))
        self._result_display.setStyleSheet(
            "background:#12121e; color:#00d4ff; border:1px solid #1e1e3a;"
            "border-radius:10px; padding:10px;"
        )
        self._result_display.setMaximumHeight(160)
        layout.addWidget(self._result_display)

    # ── Operation handlers ───────────────────────────────────────────────────
    def _get_a(self): return self._mat_a.get_matrix()
    def _get_b(self): return self._mat_b.get_matrix()

    def _show(self, result):
        if isinstance(result, np.ndarray):
            self._result_display.setText(self.engine.format_matrix(result))
        else:
            self._result_display.setText(str(result))

    def _safe(self, fn, *args):
        try:
            self._show(fn(*args))
        except Exception as e:
            self._result_display.setText(f"⚠ Error: {e}")

    def _add(self):         self._safe(self.engine.add, self._get_a(), self._get_b())
    def _sub(self):         self._safe(self.engine.subtract, self._get_a(), self._get_b())
    def _mul(self):         self._safe(self.engine.multiply, self._get_a(), self._get_b())
    def _transpose_a(self): self._safe(self.engine.transpose, self._get_a())
    def _transpose_b(self): self._safe(self.engine.transpose, self._get_b())
    def _inverse_a(self):   self._safe(self.engine.inverse, self._get_a())
    def _inverse_b(self):   self._safe(self.engine.inverse, self._get_b())
    def _det_a(self):       self._safe(self.engine.determinant, self._get_a())
    def _det_b(self):       self._safe(self.engine.determinant, self._get_b())
    def _rank_a(self):      self._safe(self.engine.rank, self._get_a())
    def _eigen_a(self):     self._safe(self.engine.eigenvalues, self._get_a())
    def _clear_result(self): self._result_display.clear()
