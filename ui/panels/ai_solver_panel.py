# -*- coding: utf-8 -*-
"""
SuperCalc -- AI Math/Science Solver Panel (v2)
- Proper Markdown rendering via QTextBrowser.setMarkdown()
- LaTeX cleanup so math displays cleanly
- Full dark/light theme support via dynamic properties
- Animated typing indicator
"""
import re
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea, QFrame, QSizePolicy, QTextBrowser,
    QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QTextOption

from core.ai_engine import ask_ai


# ── Thread-safe signal bridge ─────────────────────────────────────────────────
class _Bridge(QObject):
    result = pyqtSignal(str)
    error  = pyqtSignal(str)


# ── LaTeX / Markdown cleanup ──────────────────────────────────────────────────
def _clean_response(text: str) -> str:
    """Convert LaTeX notation to clean readable text for QTextBrowser."""
    # Display math blocks: \[ ... \]  -> own paragraph
    text = re.sub(r'\\\[\s*(.*?)\s*\\\]', r'\n\n  **[ \1 ]**\n\n', text, flags=re.DOTALL)
    # Inline math: \( ... \)  ->  `...`
    text = re.sub(r'\\\(\s*(.*?)\s*\\\)', r'`\1`', text, flags=re.DOTALL)
    # \boxed{...} -> bold
    text = re.sub(r'\\boxed\{(.*?)\}', r'**\1**', text)
    # Common LaTeX commands
    text = text.replace(r'\quad', '   ')
    text = text.replace(r'\text{', '').replace(r'\cdot', 'x')
    text = text.replace(r'\pm', '+/-')
    text = text.replace(r'\times', 'x')
    text = text.replace(r'\div', '/')
    text = text.replace(r'\sqrt', 'sqrt')
    text = text.replace(r'\infty', 'infinity')
    text = text.replace(r'\pi', 'pi')
    text = text.replace(r'\alpha', 'alpha')
    text = text.replace(r'\beta', 'beta')
    text = text.replace(r'\theta', 'theta')
    text = text.replace(r'\int', 'integral')
    text = text.replace(r'\sum', 'sum')
    text = text.replace(r'\frac', 'frac')
    text = text.replace(r'\lim', 'lim')
    text = text.replace(r'\neq', '!=')
    text = text.replace(r'\leq', '<=')
    text = text.replace(r'\geq', '>=')
    text = text.replace(r'\left', '').replace(r'\right', '')
    text = re.sub(r'\^{(.*?)}', r'^\1', text)
    text = re.sub(r'_{(.*?)}', r'_\1', text)
    # Clean up stray curly braces
    text = re.sub(r'[{}]', '', text)
    return text


# ── Chat bubble ───────────────────────────────────────────────────────────────
class ChatBubble(QFrame):
    def __init__(self, text: str, role: str, theme: str = "dark", parent=None):
        """
        role: 'user' | 'ai' | 'error'
        theme: 'dark' | 'light'
        """
        super().__init__(parent)
        self._role = role
        self._theme = theme
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(14, 10, 14, 10)
        self._layout.setSpacing(6)

        self._apply_style()

        # Role header (AI / Error only)
        if role == "ai":
            hdr = QLabel("  SuperCalc AI")
            hdr.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            hdr.setStyleSheet(self._header_style())
            self._layout.addWidget(hdr)
        elif role == "error":
            hdr = QLabel("  Notice")
            hdr.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            hdr.setStyleSheet("color:#f59e0b; background:transparent; border:none;")
            self._layout.addWidget(hdr)

        # Content browser
        self._browser = QTextBrowser()
        self._browser.setOpenExternalLinks(False)
        self._browser.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self._browser.setFrameShape(QFrame.Shape.NoFrame)
        self._browser.setStyleSheet(self._browser_style())
        self._browser.setFont(QFont("Segoe UI", 12))

        if role == "user":
            self._browser.setMarkdown(text)
        elif role == "ai":
            self._browser.setMarkdown(_clean_response(text))
        else:
            self._browser.setMarkdown(text)

        # Auto-fit height
        self._browser.document().adjustSize()
        self._browser.setMinimumHeight(40)
        self._browser.document().contentsChanged.connect(self._fit_height)
        QTimer.singleShot(50, self._fit_height)
        self._layout.addWidget(self._browser)

    def _fit_height(self):
        doc_h = int(self._browser.document().size().height())
        self._browser.setFixedHeight(max(40, doc_h + 16))

    def _apply_style(self):
        dark = self._theme == "dark"
        if self._role == "user":
            bg     = "#1a1a3e" if dark else "#eff6ff"
            border = "#7c3aed"
        elif self._role == "error":
            bg     = "#2d1a0a" if dark else "#fff7ed"
            border = "#f59e0b"
        else:
            bg     = "#0f1f2e" if dark else "#f0fdf4"
            border = "#00d4ff" if dark else "#0078d4"

        # Build border color as rgba to avoid 8-digit hex parse errors
        if self._role == "user":
            border_rgba = "rgba(124,58,237,0.35)"
        elif self._role == "error":
            border_rgba = "rgba(245,158,11,0.40)"
        else:
            border_rgba = "rgba(0,212,255,0.30)" if self._theme == "dark" else "rgba(0,120,212,0.30)"
        self.setStyleSheet(
            f"QFrame {{ background:{bg}; border:1px solid {border_rgba};"
            f"border-radius:14px; }}"
        )

    def _header_style(self):
        dark = self._theme == "dark"
        color = "#00d4ff" if dark else "#0078d4"
        return f"color:{color}; background:transparent; border:none; font-size:11px;"

    def _browser_style(self):
        dark  = self._theme == "dark"
        text  = "#e2e8f0" if dark else "#1e293b"
        bg    = "transparent"
        code  = "#1a2a3a" if dark else "#f1f5f9"
        cbord = "rgba(0,212,255,0.18)" if dark else "rgba(0,120,212,0.15)"
        return (
            f"QTextBrowser {{ color:{text}; background:{bg}; border:none; }}"
            f"QTextBrowser code {{ background:{code}; border:1px solid {cbord};"
            f"border-radius:4px; padding:1px 4px; font-family:Consolas,monospace; "
            f"font-size:11px; }}"
        )

    def apply_theme(self, theme: str):
        self._theme = theme
        self._apply_style()
        self._browser.setStyleSheet(self._browser_style())


# ── Animated thinking dots ────────────────────────────────────────────────────
class ThinkingWidget(QFrame):
    def __init__(self, theme: str = "dark", parent=None):
        super().__init__(parent)
        self._theme = theme
        self._tick = 0
        dark = theme == "dark"
        bg_col  = "#0f1f2e" if dark else "#f0fdf4"
        brd_col = "rgba(0,212,255,0.18)" if dark else "rgba(0,120,212,0.15)"
        self.setStyleSheet(
            f"QFrame {{ background:{bg_col}; border:1px solid {brd_col};"
            "border-radius:14px; }}"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)

        icon = QLabel("")
        icon.setStyleSheet("font-size:18px; background:transparent; border:none;")
        layout.addWidget(icon)

        self._dots_label = QLabel("Thinking")
        color = "#00d4ff" if dark else "#0078d4"
        self._dots_label.setStyleSheet(
            f"color:{color}; font-size:13px; font-style:italic;"
            "background:transparent; border:none;"
        )
        layout.addWidget(self._dots_label)
        layout.addStretch()

        self._timer = QTimer(self)
        self._timer.setInterval(400)
        self._timer.timeout.connect(self._animate)
        self._timer.start()

    def _animate(self):
        self._tick = (self._tick + 1) % 4
        self._dots_label.setText("Thinking" + "." * self._tick)

    def stop(self):
        self._timer.stop()


# ── Main AI Solver Panel ──────────────────────────────────────────────────────
class AISolverPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._bridge = _Bridge()
        self._bridge.result.connect(self._on_result)
        self._bridge.error.connect(self._on_error)
        self._thinking_widget = None
        self._theme = "dark"
        self._bubbles = []
        self._setup_ui()

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        self._header = QFrame()
        self._header.setFixedHeight(64)
        hl = QHBoxLayout(self._header)
        hl.setContentsMargins(20, 0, 20, 0)

        icon_l = QLabel("")
        icon_l.setFont(QFont("Segoe UI", 20))
        icon_l.setStyleSheet("background:transparent; border:none;")
        hl.addWidget(icon_l)

        col = QVBoxLayout()
        col.setSpacing(1)
        self._title_lbl = QLabel("SuperCalc AI Solver")
        self._title_lbl.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self._sub_lbl = QLabel(
            "Ask any math or science question -- powered by GPT-OSS 120B via OpenRouter"
        )
        self._sub_lbl.setFont(QFont("Segoe UI", 10))
        col.addWidget(self._title_lbl)
        col.addWidget(self._sub_lbl)
        hl.addLayout(col)
        hl.addStretch()

        self._model_badge = QLabel(" GPT-OSS 120B")
        self._model_badge.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        hl.addWidget(self._model_badge)
        root.addWidget(self._header)

        # Scroll area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)

        self._chat_container = QWidget()
        self._chat_layout = QVBoxLayout(self._chat_container)
        self._chat_layout.setContentsMargins(16, 16, 16, 16)
        self._chat_layout.setSpacing(10)
        self._chat_layout.addStretch()

        self._scroll.setWidget(self._chat_container)
        root.addWidget(self._scroll, stretch=1)

        # Example chips
        self._chips_frame = QFrame()
        chips_layout = QHBoxLayout(self._chips_frame)
        chips_layout.setContentsMargins(14, 6, 14, 6)
        chips_layout.setSpacing(6)

        self._chip_btns = []
        examples = [
            "Solve x^2 - 5x + 6 = 0",
            "Integrate sin(x) dx",
            "Derivative of ln(x^2)",
            "Eigenvalues of [[1,2],[3,4]]",
            "Sum of first 100 numbers",
            "Explain central limit theorem",
        ]
        for ex in examples:
            btn = QPushButton(ex)
            btn.setFont(QFont("Segoe UI", 10))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, e=ex: self._use_example(e))
            chips_layout.addWidget(btn)
            self._chip_btns.append(btn)
        chips_layout.addStretch()
        root.addWidget(self._chips_frame)

        # Input bar
        self._input_frame = QFrame()
        self._input_frame.setFixedHeight(70)
        il = QHBoxLayout(self._input_frame)
        il.setContentsMargins(14, 10, 14, 10)
        il.setSpacing(8)

        self._input = QLineEdit()
        self._input.setPlaceholderText(
            "Ask a math or science question...  e.g. 'Find the integral of x^2 from 0 to 3'"
        )
        self._input.setFont(QFont("Segoe UI", 13))
        self._input.returnPressed.connect(self._send)
        il.addWidget(self._input, stretch=1)

        self._send_btn = QPushButton("Ask AI")
        self._send_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self._send_btn.setFixedHeight(44)
        self._send_btn.setFixedWidth(100)
        self._send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._send_btn.clicked.connect(self._send)
        il.addWidget(self._send_btn)

        self._clear_btn = QPushButton("Clear")
        self._clear_btn.setFixedHeight(44)
        self._clear_btn.setFixedWidth(70)
        self._clear_btn.setToolTip("Clear chat")
        self._clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._clear_btn.clicked.connect(self._clear_chat)
        il.addWidget(self._clear_btn)

        root.addWidget(self._input_frame)

        # Apply initial theme and welcome
        self._apply_theme_styles()
        self._add_welcome()

    # ── Theme ─────────────────────────────────────────────────────────────────
    def apply_theme(self, theme: str):
        self._theme = theme
        self._apply_theme_styles()
        # Re-theme all bubbles
        for bubble in self._bubbles:
            if hasattr(bubble, 'apply_theme'):
                bubble.apply_theme(theme)

    def _apply_theme_styles(self):
        dark = self._theme == "dark"

        # Panel background
        self.setStyleSheet(f"background:{'#0a0a0f' if dark else '#f8fafc'};")

        # Header
        hdr_bg  = "#0f0f1a" if dark else "#ffffff"
        hdr_brd = "#1e1e3a" if dark else "#e2e8f0"
        self._header.setStyleSheet(
            f"QFrame {{ background:{hdr_bg}; border-bottom:1px solid {hdr_brd}; }}"
        )
        title_c = "#e2e8f0" if dark else "#1e293b"
        sub_c   = "#64748b"
        self._title_lbl.setStyleSheet(
            f"color:{title_c}; background:transparent; border:none;"
        )
        self._sub_lbl.setStyleSheet(
            f"color:{sub_c}; background:transparent; border:none;"
        )

        # Badge
        badge_bg  = "rgba(0,212,255,0.08)" if dark else "#eff6ff"
        badge_c   = "#00d4ff" if dark else "#0078d4"
        badge_brd = "rgba(0,212,255,0.25)" if dark else "rgba(0,120,212,0.25)"
        self._model_badge.setStyleSheet(
            f"background:{badge_bg}; color:{badge_c}; border:1px solid {badge_brd};"
            "border-radius:6px; padding:3px 10px;"
        )

        # Chips
        chip_bg   = "#12121e" if dark else "#f1f5f9"
        chip_c    = "#7c3aed" if dark else "#6d28d9"
        chip_brd  = "rgba(124,58,237,0.25)" if dark else "rgba(124,58,237,0.18)"
        chip_hover= "rgba(124,58,237,0.12)" if dark else "#ede9fe"
        chips_bg  = "#0d0d1a" if dark else "#f8fafc"
        chips_brd = "#1e1e3a" if dark else "#e2e8f0"
        self._chips_frame.setStyleSheet(
            f"QFrame {{ background:{chips_bg}; border-top:1px solid {chips_brd}; }}"
        )
        for btn in self._chip_btns:
            btn.setStyleSheet(
                f"QPushButton {{ background:{chip_bg}; color:{chip_c};"
                f"border:1px solid {chip_brd}; border-radius:8px; padding:4px 10px; }}"
                f"QPushButton:hover {{ background:{chip_hover}; border:1px solid {chip_c}; }}"
            )

        # Input bar
        inp_bg   = "#0f0f1a" if dark else "#ffffff"
        inp_brd  = "#1e1e3a" if dark else "#e2e8f0"
        inp_c    = "#e2e8f0" if dark else "#1e293b"
        inp_foc  = "#7c3aed"
        inp_box  = "#12121e" if dark else "#f8fafc"
        self._input_frame.setStyleSheet(
            f"QFrame {{ background:{inp_bg}; border-top:1px solid {inp_brd}; }}"
        )
        self._input.setStyleSheet(
            f"QLineEdit {{ background:{inp_box}; color:{inp_c}; border:1px solid {inp_brd};"
            f"border-radius:12px; padding:8px 14px; }}"
            f"QLineEdit:focus {{ border:1px solid {inp_foc}; }}"
        )

        # Send button gradient
        self._send_btn.setStyleSheet(
            "QPushButton { background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 #7c3aed, stop:1 #00d4ff);"
            "color:#fff; border-radius:12px; border:none; }"
            "QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 #9d5aff, stop:1 #22e0ff); }"
            "QPushButton:disabled { background:#1e1e3a; color:#475569; }"
        )

        # Clear button
        clr_bg  = "#1e1e3a" if dark else "#f1f5f9"
        clr_c   = "#64748b"
        clr_hbg = "#2d1515" if dark else "#fee2e2"
        clr_hc  = "#ff6b6b" if dark else "#dc2626"
        self._clear_btn.setStyleSheet(
            f"QPushButton {{ background:{clr_bg}; color:{clr_c}; border-radius:12px; border:none; }}"
            f"QPushButton:hover {{ background:{clr_hbg}; color:{clr_hc}; }}"
        )

        # Scroll area background
        scroll_bg = "#0a0a0f" if dark else "#f8fafc"
        self._scroll.setStyleSheet(f"background:{scroll_bg}; border:none;")
        self._chat_container.setStyleSheet(f"background:{scroll_bg};")

    # ── Chat ──────────────────────────────────────────────────────────────────
    def _add_welcome(self):
        welcome = (
            "## Welcome to SuperCalc AI!\n\n"
            "I solve **mathematics** and **science** problems step-by-step.\n\n"
            "**Examples:**\n"
            "- Algebra: *Solve x^2 - 5x + 6 = 0*\n"
            "- Calculus: *Integrate sin(x) dx*\n"
            "- Physics: *Calculate force: m=5 kg, a=9.8 m/s^2*\n"
            "- Chemistry: *Balance H2 + O2 -> H2O*\n"
            "- Statistics: *Explain standard deviation*\n\n"
            "> I **only** answer math and science questions."
        )
        self._add_bubble(welcome, "ai")

    def _send(self):
        question = self._input.text().strip()
        if not question:
            return
        self._input.clear()
        self._set_busy(True)
        self._add_bubble(question, "user")

        # Animated thinking indicator
        self._thinking_widget = ThinkingWidget(self._theme)
        self._chat_layout.insertWidget(
            self._chat_layout.count() - 1, self._thinking_widget
        )
        self._scroll_to_bottom()
        ask_ai(question,
               on_result=self._bridge.result.emit,
               on_error=self._bridge.error.emit)

    def _on_result(self, answer: str):
        self._remove_thinking()
        self._add_bubble(answer, "ai")
        self._set_busy(False)
        self._scroll_to_bottom()

    def _on_error(self, message: str):
        self._remove_thinking()
        self._add_bubble(message, "error")
        self._set_busy(False)
        self._scroll_to_bottom()

    def _use_example(self, text: str):
        self._input.setText(text)
        self._input.setFocus()

    def _clear_chat(self):
        self._remove_thinking()
        while self._chat_layout.count() > 1:
            item = self._chat_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._bubbles.clear()
        self._add_welcome()

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _add_bubble(self, text: str, role: str):
        bubble = ChatBubble(text, role, self._theme)
        self._chat_layout.insertWidget(self._chat_layout.count() - 1, bubble)
        self._bubbles.append(bubble)
        # Fade-in animation
        effect = QGraphicsOpacityEffect(bubble)
        bubble.setGraphicsEffect(effect)
        anim = QPropertyAnimation(effect, b"opacity", bubble)
        anim.setDuration(300)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()

    def _remove_thinking(self):
        if self._thinking_widget:
            self._thinking_widget.stop()
            self._chat_layout.removeWidget(self._thinking_widget)
            self._thinking_widget.deleteLater()
            self._thinking_widget = None

    def _set_busy(self, busy: bool):
        self._send_btn.setEnabled(not busy)
        self._input.setEnabled(not busy)
        self._send_btn.setText("Solving..." if busy else "Ask AI")

    def _scroll_to_bottom(self):
        QTimer.singleShot(100, lambda: (
            self._scroll.verticalScrollBar().setValue(
                self._scroll.verticalScrollBar().maximum()
            )
        ))
