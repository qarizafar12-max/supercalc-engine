"""
SuperCalc — Main Window
Collapsible sidebar + display header + stacked panel area + history slide-in.
"""
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QStackedWidget, QFrame, QSizePolicy, QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QKeyEvent, QIcon, QShortcut, QKeySequence

from ui.panels.basic_panel       import BasicPanel
from ui.panels.scientific_panel  import ScientificPanel
from ui.panels.programmer_panel  import ProgrammerPanel
from ui.panels.graph_panel       import GraphPanel
from ui.panels.converter_panel   import ConverterPanel
from ui.panels.matrix_panel      import MatrixPanel
from ui.panels.equation_panel    import EquationPanel
from ui.panels.history_panel     import HistoryPanel, HistoryManager
from ui.panels.ai_solver_panel   import AISolverPanel
from ui.panels.about_panel       import AboutPanel
from core.math_engine     import MathEngine


# ── Sidebar item definition ───────────────────────────────────────────────────
_MODES = [
    ("🔢", "Basic",      "Standard arithmetic"),
    ("🔬", "Scientific", "Trig · Log · Power · Factorial"),
    ("💻", "Programmer", "Binary · Hex · Octal · Bitwise"),
    ("📈", "Grapher",    "Plot any function"),
    ("🔄", "Converter",  "Units & Live Currency"),
    ("🔲", "Matrix",     "Linear algebra operations"),
    ("⚗️",  "Equations", "Symbolic equation solver"),
    ("🤖", "AI Solver",  "AI math & science solver"),
    ("ℹ️",  "About",     "About SuperCalc & Developer"),
]

_THEMES = ["dark", "galaxy", "ocean", "light"]
_THEME_ICONS = {
    "dark":   ("🌙", "Dark Neon"),
    "galaxy": ("🌌", "Galaxy"),
    "ocean":  ("🌊", "Ocean"),
    "light":  ("☀️",  "Light"),
}


class SidebarButton(QPushButton):
    def __init__(self, icon: str, label: str, tooltip: str, parent=None):
        super().__init__(parent)
        self._icon = icon
        self._label = label
        self.setCheckable(True)
        self.setObjectName("nav_btn")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tooltip)
        self.setMinimumHeight(48)
        self._expanded = False
        self._refresh_text()

    def set_expanded(self, expanded: bool):
        self._expanded = expanded
        self._refresh_text()

    def _refresh_text(self):
        if self._expanded:
            self.setText(f"  {self._icon}  {self._label}")
            self.setMinimumWidth(200)
        else:
            self.setText(self._icon)
            self.setMinimumWidth(0)
        self.setFont(QFont("Segoe UI", 13 if self._expanded else 16))


class DisplayHeader(QWidget):
    """Two-line expression + result display shared across Basic/Scientific."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("display_frame")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        top_row = QHBoxLayout()
        self._mode_badge = QLabel("BASIC")
        self._mode_badge.setObjectName("mode_badge")
        top_row.addWidget(self._mode_badge)
        top_row.addStretch()
        layout.addLayout(top_row)

        self._expr_label = QLabel("")
        self._expr_label.setObjectName("expr_label")
        self._expr_label.setWordWrap(True)
        self._expr_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        layout.addWidget(self._expr_label)

        self._result_label = QLabel("0")
        self._result_label.setObjectName("result_label")
        self._result_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._result_label.setMinimumHeight(60)
        layout.addWidget(self._result_label)

    def set_mode(self, name: str):
        self._mode_badge.setText(name.upper())

    def set_expression(self, expr: str):
        # Prettify operators for display
        display = expr.replace("*", "×").replace("/", "÷").replace("-", "−")
        self._expr_label.setText(display)

    def set_result(self, result: str):
        self._result_label.setText(result)

    def clear(self):
        self._expr_label.setText("")
        self._result_label.setText("0")


class MainWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self._app = app
        self._theme = "dark"
        self._theme_idx = 0   # cycles through _THEMES
        self._sidebar_expanded = True
        self._history_visible = False

        self.setWindowTitle("SuperCalc — Advanced Scientific Calculator")
        self.setMinimumSize(900, 680)
        self.resize(1100, 750)

        # ── Shared services ───────────────────────────────────────────────
        self._math_engine = MathEngine()
        self._history_mgr = HistoryManager()

        self._build_ui()
        self._connect_shortcuts()
        self._switch_mode(0)   # Start on Basic

    # ── UI Build ───────────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ────────────────────────────────────────────────────────
        self._sidebar = QWidget()
        self._sidebar.setObjectName("sidebar")
        self._sidebar_layout = QVBoxLayout(self._sidebar)
        self._sidebar_layout.setContentsMargins(6, 10, 6, 10)
        self._sidebar_layout.setSpacing(4)

        # Hamburger toggle
        self._toggle_btn = QPushButton("☰")
        self._toggle_btn.setObjectName("toggle_btn")
        self._toggle_btn.setFont(QFont("Segoe UI", 18))
        self._toggle_btn.setFixedHeight(40)
        self._toggle_btn.clicked.connect(self._toggle_sidebar)
        self._sidebar_layout.addWidget(self._toggle_btn)

        # Separator
        sep = QFrame(); sep.setObjectName("h_line"); sep.setFixedHeight(1)
        self._sidebar_layout.addWidget(sep)
        self._sidebar_layout.addSpacing(4)

        # Mode buttons
        self._nav_btns = []
        for i, (icon, label, tooltip) in enumerate(_MODES):
            btn = SidebarButton(icon, label, tooltip)
            btn.clicked.connect(lambda checked, idx=i: self._switch_mode(idx))
            self._sidebar_layout.addWidget(btn)
            self._nav_btns.append(btn)

        self._sidebar_layout.addStretch()

        # Bottom: history + theme buttons
        self._history_btn = QPushButton("📋")
        self._history_btn.setObjectName("toggle_btn")
        self._history_btn.setFont(QFont("Segoe UI", 16))
        self._history_btn.setFixedHeight(40)
        self._history_btn.setToolTip("Toggle History  (Ctrl+H)")
        self._history_btn.clicked.connect(self._toggle_history)
        self._sidebar_layout.addWidget(self._history_btn)

        self._theme_btn = QPushButton("☀️")
        self._theme_btn.setObjectName("toggle_btn")
        self._theme_btn.setFont(QFont("Segoe UI", 16))
        self._theme_btn.setFixedHeight(40)
        self._theme_btn.setToolTip("Toggle Theme  (Ctrl+T)")
        self._theme_btn.clicked.connect(self._toggle_theme)
        self._sidebar_layout.addWidget(self._theme_btn)

        root.addWidget(self._sidebar)

        # ── Main content area ──────────────────────────────────────────────
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Display header (only shown for basic/scientific)
        self._display_header = DisplayHeader()
        self._display_header.setFixedHeight(140)
        content_layout.addWidget(self._display_header)

        # Stacked panels
        self._stack = QStackedWidget()
        content_layout.addWidget(self._stack, stretch=1)

        # Instantiate all panels
        self._basic_panel  = BasicPanel(self._math_engine, self._history_mgr)
        self._sci_panel    = ScientificPanel(self._math_engine, self._history_mgr)
        self._prog_panel   = ProgrammerPanel(self._history_mgr)
        self._graph_panel  = GraphPanel()
        self._conv_panel   = ConverterPanel()
        self._matrix_panel = MatrixPanel()
        self._eq_panel     = EquationPanel(self._math_engine)
        self._ai_panel     = AISolverPanel()
        self._about_panel  = AboutPanel()

        for panel in [self._basic_panel, self._sci_panel, self._prog_panel,
                      self._graph_panel, self._conv_panel, self._matrix_panel,
                      self._eq_panel, self._ai_panel, self._about_panel]:
            self._stack.addWidget(panel)

        # Wire panel signals → display header
        self._basic_panel.expression_changed.connect(self._display_header.set_expression)
        self._basic_panel.result_ready.connect(self._on_result)
        self._sci_panel.expression_changed.connect(self._display_header.set_expression)
        self._sci_panel.result_ready.connect(self._on_result)
        self._prog_panel.result_ready.connect(
            lambda expr, res: self._display_header.set_result(res))

        root.addWidget(content, stretch=1)

        # ── History panel ──────────────────────────────────────────────────
        self._history_panel = HistoryPanel(self._history_mgr)
        self._history_panel.setVisible(False)
        self._history_panel.restore_requested.connect(self._restore_expression)
        root.addWidget(self._history_panel)

    # ── Mode switching ──────────────────────────────────────────────────────
    def _switch_mode(self, idx: int):
        for i, btn in enumerate(self._nav_btns):
            btn.setChecked(i == idx)
        self._stack.setCurrentIndex(idx)

        mode_name = _MODES[idx][1]
        self._display_header.set_mode(mode_name)

        # Show display header only for basic + scientific + programmer
        show_header = idx in (0, 1, 2)
        self._display_header.setVisible(show_header)

        # Focus AI input when switching to it
        if idx == 7:
            self._ai_panel._input.setFocus()

    # ── Display callbacks ───────────────────────────────────────────────────
    def _on_result(self, expr: str, result: str):
        self._display_header.set_expression(expr)
        self._display_header.set_result(result)

    # ── History ─────────────────────────────────────────────────────────────
    def _toggle_history(self):
        self._history_visible = not self._history_visible
        self._history_panel.setVisible(self._history_visible)
        if self._history_visible:
            self._history_panel._rebuild_all()

    def _restore_expression(self, expr: str):
        idx = self._stack.currentIndex()
        if idx == 0:
            self._basic_panel.restore_expression(expr)
        elif idx == 1:
            self._sci_panel.restore_expression(expr)

    # ── Sidebar toggle ──────────────────────────────────────────────────────
    def _toggle_sidebar(self):
        self._sidebar_expanded = not self._sidebar_expanded
        w = 220 if self._sidebar_expanded else 64
        self._sidebar.setFixedWidth(w)
        for btn in self._nav_btns:
            btn.set_expanded(self._sidebar_expanded)
        # Adjust history/theme buttons labels too
        if self._sidebar_expanded:
            self._history_btn.setText("📋  History")
            self._theme_btn.setText("☀️  Theme")
        else:
            self._history_btn.setText("📋")
            self._theme_btn.setText("☀️")

    # ── Theme toggle ────────────────────────────────────────────────────────
    def _toggle_theme(self):
        self._theme_idx = (self._theme_idx + 1) % len(_THEMES)
        self._theme = _THEMES[self._theme_idx]
        self._apply_theme()
        icon, name = _THEME_ICONS[self._theme]
        if self._sidebar_expanded:
            self._theme_btn.setText(f"{icon}  {name}")
        else:
            self._theme_btn.setText(icon)

    def _apply_theme(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        qss_path = os.path.join(base_dir, "styles.qss")
        try:
            with open(qss_path, "r", encoding="utf-8") as f:
                self._app.setStyleSheet(f.read())
        except Exception:
            pass
        # QSS theme property -- 'dark' has no selector (base styles apply)
        # galaxy / ocean / light use QWidget[theme=...] selectors
        prop = "" if self._theme == "dark" else self._theme
        self.centralWidget().setProperty("theme", prop)
        self.centralWidget().style().unpolish(self.centralWidget())
        self.centralWidget().style().polish(self.centralWidget())
        # Let AI panel adapt its internal styles
        self._ai_panel.apply_theme(self._theme)

    # ── Keyboard shortcuts ───────────────────────────────────────────────────
    def _connect_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+H"), self).activated.connect(self._toggle_history)
        QShortcut(QKeySequence("Ctrl+T"), self).activated.connect(self._toggle_theme)
        for i in range(len(_MODES)):
            QShortcut(QKeySequence(f"Ctrl+{i+1}"), self).activated.connect(
                lambda _, idx=i: self._switch_mode(idx))
            QShortcut(QKeySequence(f"F{i+1}"), self).activated.connect(
                lambda _, idx=i: self._switch_mode(idx))

    def keyPressEvent(self, event: QKeyEvent):
        idx = self._stack.currentIndex()
        if idx == 0:
            self._basic_panel.handle_key(event)
        elif idx == 1:
            self._sci_panel.handle_key(event)
        else:
            super().keyPressEvent(event)
