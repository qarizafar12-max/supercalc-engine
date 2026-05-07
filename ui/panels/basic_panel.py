"""
SuperCalc — Basic Calculator Panel
Standard arithmetic with expression display and animated result reveal.
"""
from PyQt6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QSizePolicy
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeyEvent

from ui.calc_button import CalcButton


class BasicPanel(QWidget):
    expression_changed = pyqtSignal(str)   # emits current expression string
    result_ready = pyqtSignal(str, str)    # emits (expression, result)

    def __init__(self, math_engine, history_manager, parent=None):
        super().__init__(parent)
        self.engine = math_engine
        self.history = history_manager
        self._expr = ""
        self._just_evaluated = False
        self._setup_ui()

    # ── Layout ──────────────────────────────────────────────────────────────
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 8)
        layout.setSpacing(6)

        grid = QGridLayout()
        grid.setSpacing(6)

        # Button definitions: (label, row, col, colspan, style)
        buttons = [
            ("C",   0, 0, 1, "clear"),   ("CE",  0, 1, 1, "clear"),
            ("%",   0, 2, 1, "operator"), ("⌫",  0, 3, 1, "backspace"),
            ("1/x", 1, 0, 1, "sci"),     ("x²",  1, 1, 1, "sci"),
            ("√",   1, 2, 1, "sci"),     ("÷",   1, 3, 1, "operator"),
            ("7",   2, 0, 1, "number"),  ("8",   2, 1, 1, "number"),
            ("9",   2, 2, 1, "number"),  ("×",   2, 3, 1, "operator"),
            ("4",   3, 0, 1, "number"),  ("5",   3, 1, 1, "number"),
            ("6",   3, 2, 1, "number"),  ("−",   3, 3, 1, "operator"),
            ("1",   4, 0, 1, "number"),  ("2",   4, 1, 1, "number"),
            ("3",   4, 2, 1, "number"),  ("+",   4, 3, 1, "operator"),
            ("+/−", 5, 0, 1, "sci"),     ("0",   5, 1, 1, "number"),
            (".",   5, 2, 1, "number"),  ("=",   5, 3, 1, "equals"),
        ]

        for (label, row, col, span, style) in buttons:
            btn = CalcButton(label, style)
            btn.setMinimumHeight(62)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            btn.clicked.connect(lambda _, l=label: self._on_button(l))
            grid.addWidget(btn, row, col, 1, span)

        layout.addLayout(grid)

    # ── Input handling ───────────────────────────────────────────────────────
    def _on_button(self, label: str):
        if label == "C":
            self._clear_all()
        elif label == "CE":
            self._clear_entry()
        elif label == "⌫":
            self._backspace()
        elif label == "=":
            self._evaluate()
        elif label == "%":
            self._percent()
        elif label == "+/−":
            self._negate()
        elif label == "1/x":
            self._reciprocal()
        elif label == "x²":
            self._append("**2")
            self._evaluate()
        elif label == "√":
            self._expr = f"sqrt({self._expr})" if self._expr else "sqrt("
            self.expression_changed.emit(self._expr)
        else:
            if self._just_evaluated and label in "0123456789.":
                self._expr = ""
            self._just_evaluated = False
            # Map display labels → eval tokens
            token_map = {"×": "*", "÷": "/", "−": "-"}
            token = token_map.get(label, label)
            self._append(token)

    def _append(self, token: str):
        self._expr += token
        self.expression_changed.emit(self._expr)

    def _clear_all(self):
        self._expr = ""
        self._just_evaluated = False
        self.expression_changed.emit("")
        self.result_ready.emit("", "0")

    def _clear_entry(self):
        # Delete back to last operator
        import re
        self._expr = re.sub(r'[\d.]+$', '', self._expr)
        self.expression_changed.emit(self._expr)

    def _backspace(self):
        self._expr = self._expr[:-1]
        self.expression_changed.emit(self._expr)

    def _evaluate(self):
        if not self._expr.strip():
            return
        expr_copy = self._expr
        result = self.engine.evaluate(expr_copy)
        self.history.add(expr_copy, result)
        self._expr = result if not result.startswith("Error") and not result.startswith("Cannot") else self._expr
        self._just_evaluated = True
        self.result_ready.emit(expr_copy, result)

    def _percent(self):
        if self._expr:
            self._append("/100")
            self._evaluate()

    def _negate(self):
        if self._expr:
            if self._expr.startswith("-"):
                self._expr = self._expr[1:]
            else:
                self._expr = "-" + self._expr
            self.expression_changed.emit(self._expr)

    def _reciprocal(self):
        if self._expr:
            self._expr = f"1/({self._expr})"
            self._evaluate()

    # ── Keyboard forwarding ──────────────────────────────────────────────────
    def handle_key(self, event: QKeyEvent):
        key = event.key()
        text = event.text()
        if text in "0123456789.+-*/()":
            self._on_button(text)
        elif key == Qt.Key.Key_Return or key == Qt.Key.Key_Equal:
            self._evaluate()
        elif key == Qt.Key.Key_Backspace:
            self._backspace()
        elif key == Qt.Key.Key_Escape:
            self._clear_all()
        elif key == Qt.Key.Key_Percent:
            self._percent()

    def restore_expression(self, expr: str):
        """Restore an expression from history."""
        self._expr = expr
        self._just_evaluated = False
        self.expression_changed.emit(self._expr)
