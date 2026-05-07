"""
SuperCalc — Scientific Calculator Panel
Full trig, log, factorial, power, constants panel.
"""
from PyQt6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QHBoxLayout, QSizePolicy
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeyEvent

from ui.calc_button import CalcButton


class ScientificPanel(QWidget):
    expression_changed = pyqtSignal(str)
    result_ready = pyqtSignal(str, str)

    def __init__(self, math_engine, history_manager, parent=None):
        super().__init__(parent)
        self.engine = math_engine
        self.history = history_manager
        self._expr = ""
        self._just_evaluated = False
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 8)
        layout.setSpacing(6)

        # Angle mode toggle row
        mode_row = QHBoxLayout()
        self._deg_btn = CalcButton("DEG", "toggle")
        self._deg_btn.setCheckable(True)
        self._deg_btn.setChecked(True)
        self._deg_btn.setFixedHeight(30)
        self._rad_btn = CalcButton("RAD", "toggle")
        self._rad_btn.setCheckable(True)
        self._rad_btn.setFixedHeight(30)
        self._deg_btn.clicked.connect(lambda: self._set_angle_mode("DEG"))
        self._rad_btn.clicked.connect(lambda: self._set_angle_mode("RAD"))
        mode_row.addWidget(self._deg_btn)
        mode_row.addWidget(self._rad_btn)
        mode_row.addStretch()
        layout.addLayout(mode_row)

        grid = QGridLayout()
        grid.setSpacing(6)

        buttons = [
            # Row 0
            ("C",    0, 0, "clear"),   ("CE",   0, 1, "clear"),
            ("%",    0, 2, "operator"),("⌫",   0, 3, "backspace"),
            # Row 1 — sci functions
            ("sin",  1, 0, "sci"),     ("cos",  1, 1, "sci"),
            ("tan",  1, 2, "sci"),     ("÷",    1, 3, "operator"),
            # Row 2
            ("asin", 2, 0, "sci"),     ("acos", 2, 1, "sci"),
            ("atan", 2, 2, "sci"),     ("×",    2, 3, "operator"),
            # Row 3
            ("log",  3, 0, "sci"),     ("ln",   3, 1, "sci"),
            ("xⁿ",  3, 2, "sci"),     ("−",    3, 3, "operator"),
            # Row 4
            ("√",    4, 0, "sci"),     ("∛",   4, 1, "sci"),
            ("x²",  4, 2, "sci"),     ("+",    4, 3, "operator"),
            # Row 5
            ("n!",   5, 0, "sci"),     ("1/x",  5, 1, "sci"),
            ("|x|",  5, 2, "sci"),     ("π",    5, 3, "sci"),
            # Row 6 — digits top
            ("7",    6, 0, "number"),  ("8",    6, 1, "number"),
            ("9",    6, 2, "number"),  ("e",    6, 3, "sci"),
            # Row 7
            ("4",    7, 0, "number"),  ("5",    7, 1, "number"),
            ("6",    7, 2, "number"),  ("(",    7, 3, "operator"),
            # Row 8
            ("1",    8, 0, "number"),  ("2",    8, 1, "number"),
            ("3",    8, 2, "number"),  (")",    8, 3, "operator"),
            # Row 9
            ("+/−",  9, 0, "sci"),     ("0",    9, 1, "number"),
            (".",    9, 2, "number"),  ("=",    9, 3, "equals"),
        ]

        for (label, row, col, style) in buttons:
            btn = CalcButton(label, style)
            btn.setMinimumHeight(52)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            btn.clicked.connect(lambda _, l=label: self._on_button(l))
            grid.addWidget(btn, row, col)

        layout.addLayout(grid)

    def _set_angle_mode(self, mode: str):
        self.engine.set_angle_mode(mode)
        self._deg_btn.setChecked(mode == "DEG")
        self._rad_btn.setChecked(mode == "RAD")

    def _on_button(self, label: str):
        func_map = {
            "sin": "sin(", "cos": "cos(", "tan": "tan(",
            "asin": "asin(", "acos": "acos(", "atan": "atan(",
            "log": "log(", "ln": "ln(", "√": "sqrt(",
            "∛": "cbrt(", "n!": "factorial(",
            "|x|": "abs(", "π": "pi", "e": "e",
        }

        if label == "C":
            self._clear_all()
        elif label == "CE":
            import re; self._expr = re.sub(r'[\d.]+$', '', self._expr)
            self.expression_changed.emit(self._expr)
        elif label == "⌫":
            self._expr = self._expr[:-1]
            self.expression_changed.emit(self._expr)
        elif label == "=":
            self._evaluate()
        elif label == "%":
            self._append("/100"); self._evaluate()
        elif label == "+/−":
            self._expr = self._expr[1:] if self._expr.startswith("-") else "-" + self._expr
            self.expression_changed.emit(self._expr)
        elif label == "1/x":
            self._expr = f"1/({self._expr})"; self._evaluate()
        elif label == "x²":
            self._append("**2"); self._evaluate()
        elif label == "xⁿ":
            self._append("**")
        elif label in func_map:
            if self._just_evaluated and label in ("π", "e"):
                self._expr = func_map[label]
            elif self._just_evaluated:
                self._expr = func_map[label]
            else:
                self._expr += func_map[label]
            self._just_evaluated = False
            self.expression_changed.emit(self._expr)
        else:
            if self._just_evaluated and label in "0123456789.":
                self._expr = ""
            self._just_evaluated = False
            token_map = {"×": "*", "÷": "/", "−": "-"}
            self._expr += token_map.get(label, label)
            self.expression_changed.emit(self._expr)

    def _append(self, token: str):
        self._expr += token
        self.expression_changed.emit(self._expr)

    def _clear_all(self):
        self._expr = ""
        self._just_evaluated = False
        self.expression_changed.emit("")
        self.result_ready.emit("", "0")

    def _evaluate(self):
        if not self._expr.strip():
            return
        expr_copy = self._expr
        result = self.engine.evaluate(expr_copy)
        self.history.add(expr_copy, result)
        self._expr = result if not result.startswith(("Error", "Cannot", "Math", "Not")) else self._expr
        self._just_evaluated = True
        self.result_ready.emit(expr_copy, result)

    def handle_key(self, event: QKeyEvent):
        text = event.text()
        key = event.key()
        if text in "0123456789.+-*/()":
            self._on_button(text)
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Equal):
            self._evaluate()
        elif key == Qt.Key.Key_Backspace:
            self._expr = self._expr[:-1]
            self.expression_changed.emit(self._expr)
        elif key == Qt.Key.Key_Escape:
            self._clear_all()

    def restore_expression(self, expr: str):
        self._expr = expr
        self._just_evaluated = False
        self.expression_changed.emit(self._expr)
