"""
SuperCalc — Programmer Mode Panel
Binary/Hex/Octal/Decimal with live multi-base display and bitwise operations.
"""
from PyQt6.QtWidgets import (QWidget, QGridLayout, QVBoxLayout, QHBoxLayout,
                              QLabel, QSizePolicy, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from ui.calc_button import CalcButton
from core.programmer_engine import ProgrammerEngine


class ProgrammerPanel(QWidget):
    result_ready = pyqtSignal(str, str)

    def __init__(self, history_manager, parent=None):
        super().__init__(parent)
        self.history = history_manager
        self.engine = ProgrammerEngine()
        self._current_value = 0
        self._input_str = ""
        self._base = 10   # current input base
        self._pending_op = None
        self._pending_val = 0
        self._setup_ui()
        self._refresh_displays()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 8)
        layout.setSpacing(6)

        # ── Multi-base display ──────────────────────────────────
        disp_frame = QFrame()
        disp_frame.setObjectName("display_frame")
        disp_layout = QGridLayout(disp_frame)
        disp_layout.setSpacing(4)

        self._lbl_hex = self._make_base_label("HEX")
        self._lbl_dec = self._make_base_label("DEC")
        self._lbl_oct = self._make_base_label("OCT")
        self._lbl_bin = self._make_base_label("BIN")

        self._val_hex = self._make_val_label()
        self._val_dec = self._make_val_label()
        self._val_oct = self._make_val_label()
        self._val_bin = self._make_val_label()
        self._val_bin.setWordWrap(True)

        for i, (lbl, val) in enumerate([(self._lbl_hex, self._val_hex),
                                         (self._lbl_dec, self._val_dec),
                                         (self._lbl_oct, self._val_oct),
                                         (self._lbl_bin, self._val_bin)]):
            disp_layout.addWidget(lbl, i, 0, Qt.AlignmentFlag.AlignLeft)
            disp_layout.addWidget(val, i, 1, Qt.AlignmentFlag.AlignRight)

        layout.addWidget(disp_frame)

        # ── Base selector ───────────────────────────────────────
        base_row = QHBoxLayout()
        self._base_btns = {}
        for base_name, base_val in [("HEX", 16), ("DEC", 10), ("OCT", 8), ("BIN", 2)]:
            btn = CalcButton(base_name, "toggle")
            btn.setCheckable(True)
            btn.setFixedHeight(30)
            btn.clicked.connect(lambda _, b=base_val: self._set_base(b))
            base_row.addWidget(btn)
            self._base_btns[base_val] = btn
        self._base_btns[10].setChecked(True)
        layout.addLayout(base_row)

        # ── Bit width ───────────────────────────────────────────
        bw_row = QHBoxLayout()
        bw_label = QLabel("Bit Width:")
        bw_label.setObjectName("section_title")
        bw_row.addWidget(bw_label)
        for w in [8, 16, 32, 64]:
            b = CalcButton(str(w), "toggle")
            b.setCheckable(True)
            b.setFixedHeight(26)
            b.clicked.connect(lambda _, bw=w: self._set_bit_width(bw))
            bw_row.addWidget(b)
            if w == 64:
                b.setChecked(True)
        layout.addLayout(bw_row)

        # ── Keypad ──────────────────────────────────────────────
        grid = QGridLayout()
        grid.setSpacing(5)

        # Label reference to enable/disable by base
        self._digit_btns = {}
        digit_rows = [
            [("AND", "prog"), ("OR",  "prog"), ("XOR", "prog"), ("NOT",  "prog")],
            [("LSH", "prog"), ("RSH", "prog"), ("C",   "clear"),("⌫",  "backspace")],
            [("A",   "prog"), ("B",   "prog"), ("C ",  "prog"), ("÷",  "operator")],
            [("D",   "prog"), ("E",   "prog"), ("F",   "prog"), ("×",  "operator")],
            [("7",   "number"),("8",  "number"),("9",  "number"),("−",  "operator")],
            [("4",   "number"),("5",  "number"),("6",  "number"),("+",  "operator")],
            [("1",   "number"),("2",  "number"),("3",  "number"),("=",  "equals")],
            [("±",   "sci"),  ("0",   "number"),("(",  "operator"),(")", "operator")],
        ]

        for r, row in enumerate(digit_rows):
            for c, (label, style) in enumerate(row):
                btn = CalcButton(label.strip(), style)
                btn.setMinimumHeight(48)
                btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
                btn.clicked.connect(lambda _, l=label.strip(): self._on_button(l))
                grid.addWidget(btn, r, c)
                self._digit_btns[label.strip()] = btn

        layout.addLayout(grid)
        self._update_button_states()

    def _make_base_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("section_title")
        lbl.setFixedWidth(36)
        return lbl

    def _make_val_label(self) -> QLabel:
        lbl = QLabel("0")
        lbl.setFont(QFont("Consolas", 13))
        lbl.setStyleSheet("color: #00d4ff; background: transparent;")
        lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return lbl

    def _set_base(self, base: int):
        # Convert current input string to int with old base
        if self._input_str:
            self._current_value = self.engine.from_base(self._input_str, self._base)
        self._base = base
        # Reset input string to current value representation
        self._input_str = ""
        for b, btn in self._base_btns.items():
            btn.setChecked(b == base)
        self._update_button_states()
        self._refresh_displays()

    def _set_bit_width(self, w: int):
        self.engine.set_bit_width(w)
        self._refresh_displays()

    def _update_button_states(self):
        valid = self.engine.valid_chars_for_base(self._base)
        hex_only = set("ABCDEF")
        for label, btn in self._digit_btns.items():
            if len(label) == 1:
                if label.upper() in "ABCDEF":
                    btn.setEnabled(label.upper() in valid)
                elif label in "0123456789":
                    btn.setEnabled(label in valid)

    def _on_button(self, label: str):
        val_map = {"A": "a", "B": "b", "C ": "c", "D": "d", "E": "e", "F": "f"}

        if label == "C":
            self._input_str = ""
            self._current_value = 0
            self._pending_op = None
            self._refresh_displays()
        elif label == "⌫":
            self._input_str = self._input_str[:-1]
            self._current_value = self.engine.from_base(self._input_str or "0", self._base)
            self._refresh_displays()
        elif label in ("AND", "OR", "XOR", "LSH", "RSH"):
            self._consume_input()
            self._pending_op = label
            self._input_str = ""
        elif label == "NOT":
            self._consume_input()
            self._current_value = self.engine.bitwise_not(self._current_value)
            self._input_str = ""
            self._refresh_displays()
        elif label == "=":
            self._apply_pending()
        elif label == "±":
            self._current_value = -self._current_value
            self._input_str = ""
            self._refresh_displays()
        elif label in "+-×÷−":
            self._consume_input()
            self._pending_op = label
            self._input_str = ""
        elif label in "()":
            pass
        else:
            digit = val_map.get(label, label).upper()
            valid = self.engine.valid_chars_for_base(self._base)
            if digit.lower() in valid or digit in valid:
                self._input_str += digit
                self._current_value = self.engine.from_base(self._input_str, self._base)
                self._refresh_displays()

    def _consume_input(self):
        if self._input_str:
            self._current_value = self.engine.from_base(self._input_str, self._base)

    def _apply_pending(self):
        if self._pending_op is None:
            return
        a = self._pending_val
        b = self._current_value
        op = self._pending_op
        if op == "AND":
            result = self.engine.bitwise_and(a, b)
        elif op == "OR":
            result = self.engine.bitwise_or(a, b)
        elif op == "XOR":
            result = self.engine.bitwise_xor(a, b)
        elif op == "LSH":
            result = self.engine.left_shift(a, b)
        elif op == "RSH":
            result = self.engine.right_shift(a, b)
        elif op in ("+", "−", "-"):
            result = a - b if op in ("−", "-") else a + b
        elif op == "×":
            result = a * b
        elif op == "÷":
            result = a // b if b != 0 else 0
        else:
            result = b

        self._current_value = result
        self._pending_op = None
        self._input_str = ""
        expr_str = f"{a} {op} {b}"
        self.history.add(expr_str, str(result))
        self.result_ready.emit(expr_str, str(result))
        self._refresh_displays()

    def _refresh_displays(self):
        rep = self.engine.all_representations(self._current_value)
        self._val_hex.setText(rep["HEX"] or "0")
        self._val_dec.setText(rep["DEC"])
        self._val_oct.setText(rep["OCT"])
        self._val_bin.setText(rep["BIN"])
