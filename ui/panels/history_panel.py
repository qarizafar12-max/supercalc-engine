"""
SuperCalc — History Manager + History Panel Widget
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QScrollArea, QFrame, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime


class HistoryManager:
    """In-memory history store shared across all panels."""
    def __init__(self, max_items: int = 200):
        self._items = []     # list of {"expr", "result", "time"}
        self._max = max_items
        self._listeners = []

    def add(self, expression: str, result: str):
        if not expression.strip():
            return
        entry = {
            "expr": expression,
            "result": result,
            "time": datetime.now().strftime("%H:%M:%S"),
        }
        self._items.insert(0, entry)
        if len(self._items) > self._max:
            self._items.pop()
        for fn in self._listeners:
            fn(entry)

    def clear(self):
        self._items.clear()
        for fn in self._listeners:
            fn(None)

    def get_all(self):
        return list(self._items)

    def on_change(self, fn):
        self._listeners.append(fn)


class HistoryPanel(QWidget):
    """Slide-in history sidebar panel."""
    restore_requested = pyqtSignal(str)   # emits expression to restore

    def __init__(self, history_manager: HistoryManager, parent=None):
        super().__init__(parent)
        self.manager = history_manager
        self.setObjectName("history_panel")
        self.setFixedWidth(270)
        self._items_layout = None
        self._setup_ui()
        self.manager.on_change(self._on_history_changed)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        # Header
        header = QHBoxLayout()
        title = QLabel("History")
        title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        title.setStyleSheet("color: #e2e8f0;")
        header.addWidget(title)
        header.addStretch()

        clear_btn = QPushButton("Clear")
        clear_btn.setObjectName("btn_clear")
        clear_btn.setFixedHeight(26)
        clear_btn.setFixedWidth(60)
        clear_btn.clicked.connect(self._clear)
        header.addWidget(clear_btn)
        layout.addLayout(header)

        # Divider
        line = QFrame()
        line.setObjectName("h_line")
        line.setFixedHeight(1)
        layout.addWidget(line)

        # Scroll area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)

        self._container = QWidget()
        self._items_layout = QVBoxLayout(self._container)
        self._items_layout.setContentsMargins(0, 0, 0, 0)
        self._items_layout.setSpacing(4)
        self._items_layout.addStretch()

        self._scroll.setWidget(self._container)
        layout.addWidget(self._scroll)

        # Empty state
        self._empty_label = QLabel("No history yet.\nCalculate something!")
        self._empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_label.setStyleSheet("color: #2d3748; font-size: 13px;")
        layout.addWidget(self._empty_label)

        self._update_empty_state()

    def _on_history_changed(self, entry):
        if entry is None:
            # Clear was called
            self._rebuild_all()
        else:
            self._prepend_item(entry)
        self._update_empty_state()

    def _prepend_item(self, entry: dict):
        item_widget = self._make_item_widget(entry)
        # Insert before the stretch (last item)
        self._items_layout.insertWidget(0, item_widget)

    def _make_item_widget(self, entry: dict) -> QWidget:
        frame = QFrame()
        frame.setObjectName("display_frame")
        frame.setStyleSheet(
            "QFrame { background:#12121e; border-radius:8px; border:1px solid #1e1e3a; }"
            "QFrame:hover { border:1px solid #00d4ff40; background:#12182e; }"
        )
        frame.setCursor(Qt.CursorShape.PointingHandCursor)

        vl = QVBoxLayout(frame)
        vl.setContentsMargins(8, 6, 8, 6)
        vl.setSpacing(2)

        expr_lbl = QLabel(entry["expr"])
        expr_lbl.setFont(QFont("Consolas", 11))
        expr_lbl.setStyleSheet("color: #64748b; background: transparent; border: none;")
        expr_lbl.setWordWrap(True)

        result_lbl = QLabel(entry["result"])
        result_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        result_lbl.setStyleSheet("color: #e2e8f0; background: transparent; border: none;")
        result_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)

        time_lbl = QLabel(entry["time"])
        time_lbl.setStyleSheet("color: #2d3748; font-size: 10px; background: transparent; border: none;")
        time_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)

        vl.addWidget(expr_lbl)
        vl.addWidget(result_lbl)
        vl.addWidget(time_lbl)

        # Click to restore expression
        frame.mousePressEvent = lambda e, ex=entry["expr"]: self.restore_requested.emit(ex)
        return frame

    def _rebuild_all(self):
        while self._items_layout.count():
            item = self._items_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._items_layout.addStretch()
        for entry in self.manager.get_all():
            item_widget = self._make_item_widget(entry)
            self._items_layout.insertWidget(self._items_layout.count() - 1, item_widget)

    def _clear(self):
        self.manager.clear()

    def _update_empty_state(self):
        has_items = len(self.manager.get_all()) > 0
        self._empty_label.setVisible(not has_items)
        self._scroll.setVisible(has_items)
