# -*- coding: utf-8 -*-
"""
SuperCalc -- Animated Splash Screen
Shows on startup with loading bar and 'Made by Mr. MIZ YT' branding.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QFrame
from PyQt6.QtCore import (Qt, QTimer, QPropertyAnimation, QEasingCurve,
                           pyqtSignal, QThread, pyqtProperty)
from PyQt6.QtGui import QFont, QLinearGradient, QColor, QPainter, QPen, QBrush, QRadialGradient
import math


class AnimatedProgressBar(QWidget):
    """Custom neon progress bar with glow effect."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self.setFixedHeight(6)

    def set_value(self, v: int):
        self._value = max(0, min(100, v))
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        # Track
        p.setBrush(QBrush(QColor("#1e1e3a")))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(0, 0, w, h, h // 2, h // 2)

        # Fill (gradient cyan -> purple)
        if self._value > 0:
            fill_w = int(w * self._value / 100)
            grad = QLinearGradient(0, 0, fill_w, 0)
            grad.setColorAt(0.0, QColor("#7c3aed"))
            grad.setColorAt(0.5, QColor("#00d4ff"))
            grad.setColorAt(1.0, QColor("#7c3aed"))
            p.setBrush(QBrush(grad))
            p.drawRoundedRect(0, 0, fill_w, h, h // 2, h // 2)

        p.end()


class SplashScreen(QWidget):
    """Full-screen animated splash screen."""
    finished = pyqtSignal()

    _STEPS = [
        (10,  "Initialising core engine..."),
        (25,  "Loading math libraries..."),
        (40,  "Setting up graph engine..."),
        (55,  "Connecting currency API..."),
        (70,  "Loading AI solver..."),
        (85,  "Applying dark theme..."),
        (95,  "Almost ready..."),
        (100, "Welcome to SuperCalc!"),
    ]

    def __init__(self):
        super().__init__()
        self._step_idx = 0
        self._opacity  = 0.0
        self._progress = 0
        self._done     = False

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.SplashScreen
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(560, 360)

        # Centre on screen
        from PyQt6.QtGui import QGuiApplication
        screen = QGuiApplication.primaryScreen().geometry()
        self.move(
            screen.center().x() - self.width() // 2,
            screen.center().y() - self.height() // 2,
        )

        self._build_ui()

        # Fade-in timer
        self._fade_timer = QTimer(self)
        self._fade_timer.setInterval(16)
        self._fade_timer.timeout.connect(self._fade_in_tick)
        self._fade_timer.start()

        # Progress timer
        self._progress_timer = QTimer(self)
        self._progress_timer.setInterval(320)
        self._progress_timer.timeout.connect(self._advance_step)

        # Pulse animation on title
        self._pulse = 0.0
        self._pulse_dir = 1
        self._pulse_timer = QTimer(self)
        self._pulse_timer.setInterval(50)
        self._pulse_timer.timeout.connect(self._pulse_tick)
        self._pulse_timer.start()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 36)
        layout.setSpacing(0)

        # ── Logo row ───────────────────────────────────────────
        logo_row = QHBoxLayout()
        logo_row.setSpacing(14)

        calc_icon = QLabel("")
        calc_icon.setFont(QFont("Segoe UI", 44))
        calc_icon.setStyleSheet("color: #00d4ff; background: transparent;")
        logo_row.addWidget(calc_icon)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)

        app_title = QLabel("SuperCalc")
        app_title.setFont(QFont("Segoe UI", 38, QFont.Weight.Bold))
        app_title.setStyleSheet(
            "color: transparent;"
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            "stop:0 #00d4ff, stop:0.5 #a78bfa, stop:1 #00d4ff);"
            "-webkit-background-clip: text;"
        )
        # Workaround: PyQt6 doesn't support text gradient natively -- use a coloured label
        app_title.setStyleSheet("color: #00d4ff; background: transparent;")
        title_col.addWidget(app_title)

        subtitle = QLabel("Advanced Scientific Calculator")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet("color: #64748b; background: transparent;")
        title_col.addWidget(subtitle)

        logo_row.addLayout(title_col)
        logo_row.addStretch()
        layout.addLayout(logo_row)

        layout.addSpacing(28)

        # ── Feature chips ──────────────────────────────────────
        chips_row = QHBoxLayout()
        chips_row.setSpacing(8)
        features = [" Basic", " Scientific", " Programmer",
                    " Grapher", " Converter", " AI Solver"]
        for f in features:
            chip = QLabel(f)
            chip.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            chip.setStyleSheet(
                "color: #7c3aed; background: #7c3aed18;"
                "border: 1px solid #7c3aed40; border-radius: 6px; padding: 3px 8px;"
            )
            chips_row.addWidget(chip)
        chips_row.addStretch()
        layout.addLayout(chips_row)

        layout.addStretch()

        # ── Progress area ──────────────────────────────────────
        self._status_label = QLabel("Initialising...")
        self._status_label.setFont(QFont("Segoe UI", 10))
        self._status_label.setStyleSheet("color: #64748b; background: transparent;")
        layout.addWidget(self._status_label)

        layout.addSpacing(6)
        self._progress_bar = AnimatedProgressBar()
        layout.addWidget(self._progress_bar)
        layout.addSpacing(16)

        # ── Divider ────────────────────────────────────────────
        div = QFrame()
        div.setFixedHeight(1)
        div.setStyleSheet("background: #1e1e3a;")
        layout.addWidget(div)
        layout.addSpacing(12)

        # ── Footer ─────────────────────────────────────────────
        footer_row = QHBoxLayout()

        version_lbl = QLabel("v1.0.0")
        version_lbl.setFont(QFont("Segoe UI", 9))
        version_lbl.setStyleSheet("color: #2d3748; background: transparent;")
        footer_row.addWidget(version_lbl)
        footer_row.addStretch()

        made_by = QLabel("  Made by  Mr. MIZ YT")
        made_by.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        made_by.setStyleSheet("color: #a78bfa; background: transparent;")
        footer_row.addWidget(made_by)

        footer_row.addStretch()

        open_src = QLabel("Open Source  ")
        open_src.setFont(QFont("Segoe UI", 9))
        open_src.setStyleSheet("color: #2d3748; background: transparent;")
        footer_row.addWidget(open_src)

        layout.addLayout(footer_row)

    # ── Animations ────────────────────────────────────────────────────────────
    def _fade_in_tick(self):
        self._opacity = min(1.0, self._opacity + 0.04)
        self.setWindowOpacity(self._opacity)
        if self._opacity >= 1.0:
            self._fade_timer.stop()
            self._progress_timer.start()

    def _advance_step(self):
        if self._step_idx >= len(self._STEPS):
            self._progress_timer.stop()
            if not self._done:
                self._done = True
                self._start_fade_out()
            return
        target_val, label = self._STEPS[self._step_idx]
        self._status_label.setText(label)
        self._smooth_to(target_val)
        self._step_idx += 1

    def _smooth_to(self, target: int):
        """Animate progress bar to target value over multiple ticks."""
        steps = target - self._progress
        if steps <= 0:
            self._progress_bar.set_value(target)
            self._progress = target
            return
        interval = max(1, 300 // max(steps, 1))
        t = QTimer(self)
        t.setInterval(interval)
        current = self._progress

        def tick():
            nonlocal current
            current = min(target, current + 1)
            self._progress_bar.set_value(current)
            self._progress = current
            if current >= target:
                t.stop()

        t.timeout.connect(tick)
        t.start()

    def _start_fade_out(self):
        QTimer.singleShot(400, self._do_fade_out)

    def _do_fade_out(self):
        self._fade_out_val = 1.0
        self._fade_out_timer = QTimer(self)
        self._fade_out_timer.setInterval(16)
        self._fade_out_timer.timeout.connect(self._fade_out_tick)
        self._fade_out_timer.start()

    def _fade_out_tick(self):
        self._fade_out_val = max(0.0, self._fade_out_val - 0.04)
        self.setWindowOpacity(self._fade_out_val)
        if self._fade_out_val <= 0.0:
            self._fade_out_timer.stop()
            self._pulse_timer.stop()
            self.finished.emit()
            self.close()

    def _pulse_tick(self):
        self._pulse += 0.08 * self._pulse_dir
        if self._pulse >= 1.0:
            self._pulse_dir = -1
        elif self._pulse <= 0.0:
            self._pulse_dir = 1

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        # Background card with rounded corners
        p.setBrush(QBrush(QColor("#0d0d1a")))
        p.setPen(QPen(QColor("#1e1e3a"), 1))
        p.drawRoundedRect(0, 0, w, h, 20, 20)

        # Top cyan accent line
        grad_top = QLinearGradient(0, 0, w, 0)
        grad_top.setColorAt(0.0, QColor(0, 212, 255, 0))
        grad_top.setColorAt(0.5, QColor(0, 212, 255, 220))
        grad_top.setColorAt(1.0, QColor(0, 212, 255, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad_top))
        p.drawRoundedRect(0, 0, w, 3, 2, 2)

        # Radial glow behind icon (subtle)
        glow = QRadialGradient(80, 80, 80)
        glow.setColorAt(0.0, QColor(0, 212, 255, 30))
        glow.setColorAt(1.0, QColor(0, 212, 255, 0))
        p.setBrush(QBrush(glow))
        p.drawEllipse(0, 0, 160, 160)

        p.end()
