# -*- coding: utf-8 -*-
"""
SuperCalc -- About Panel
Developer info, links, and app details.
"""
import webbrowser
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor, QPainter, QLinearGradient, QBrush, QPen, QRadialGradient


class GlassCard(QFrame):
    """Glassmorphism card widget."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            "QFrame {"
            "  background: rgba(255,255,255,0.05);"
            "  border: 1px solid rgba(255,255,255,0.12);"
            "  border-radius: 18px;"
            "}"
        )


class LinkButton(QPushButton):
    def __init__(self, icon: str, label: str, url: str, color: str, parent=None):
        super().__init__(parent)
        self._url = url
        self.setText(f"  {icon}   {label}")
        self.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.setFixedHeight(50)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            f"QPushButton {{"
            f"  background: rgba(255,255,255,0.06);"
            f"  color: {color};"
            f"  border: 1px solid {color}40;"  # 40 = ~25% opacity in hex won't work, use rgba
            f"  border-radius: 14px;"
            f"  padding-left: 12px;"
            f"  text-align: left;"
            f"}}"
            f"QPushButton:hover {{"
            f"  background: rgba(255,255,255,0.12);"
            f"  border: 1px solid {color};"
            f"}}"
            f"QPushButton:pressed {{"
            f"  background: rgba(255,255,255,0.18);"
            f"}}"
        )
        self.clicked.connect(lambda: webbrowser.open(url))


class StatBox(QFrame):
    def __init__(self, value: str, label: str, color: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            "QFrame {"
            "  background: rgba(255,255,255,0.05);"
            "  border: 1px solid rgba(255,255,255,0.10);"
            "  border-radius: 14px;"
            "  padding: 4px;"
            "}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(2)

        val_lbl = QLabel(value)
        val_lbl.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        val_lbl.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(val_lbl)

        name_lbl = QLabel(label)
        name_lbl.setFont(QFont("Segoe UI", 9))
        name_lbl.setStyleSheet("color: rgba(148,163,184,0.8); background: transparent; border: none;")
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_lbl)


class AboutPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        # ── Hero section ───────────────────────────────────────
        hero = GlassCard()
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(32, 32, 32, 32)
        hero_layout.setSpacing(10)
        hero_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        emoji_lbl = QLabel("")
        emoji_lbl.setFont(QFont("Segoe UI", 52))
        emoji_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        emoji_lbl.setStyleSheet("background: transparent; border: none;")
        hero_layout.addWidget(emoji_lbl)

        app_name = QLabel("SuperCalc")
        app_name.setFont(QFont("Segoe UI", 32, QFont.Weight.Bold))
        app_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        app_name.setStyleSheet(
            "color: #00d4ff; background: transparent; border: none;"
            "letter-spacing: -1px;"
        )
        hero_layout.addWidget(app_name)

        tagline = QLabel("Advanced Scientific Calculator")
        tagline.setFont(QFont("Segoe UI", 13))
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setStyleSheet("color: rgba(148,163,184,0.9); background: transparent; border: none;")
        hero_layout.addWidget(tagline)

        version_row = QHBoxLayout()
        version_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_row.setSpacing(8)
        for badge_text, color in [("v1.0.0", "#00d4ff"), ("Open Source", "#34d399"), ("Free", "#f59e0b")]:
            badge = QLabel(badge_text)
            badge.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            badge.setStyleSheet(
                f"color: {color}; background: rgba(255,255,255,0.06);"
                f"border: 1px solid {color}50; border-radius: 8px; padding: 3px 12px;"
            )
            version_row.addWidget(badge)
        hero_layout.addLayout(version_row)
        layout.addWidget(hero)

        # ── Stats row ──────────────────────────────────────────
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        stats = [
            ("8", "Modes", "#00d4ff"),
            ("30+", "Currencies", "#7c3aed"),
            ("AI", "Powered", "#34d399"),
            ("100%", "Free", "#f59e0b"),
        ]
        for val, lbl, color in stats:
            box = StatBox(val, lbl, color)
            stats_row.addWidget(box)
        layout.addLayout(stats_row)

        # ── Developer card ──────────────────────────────────────
        dev_card = GlassCard()
        dev_layout = QVBoxLayout(dev_card)
        dev_layout.setContentsMargins(28, 24, 28, 24)
        dev_layout.setSpacing(14)

        dev_title = QLabel("  Developer")
        dev_title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        dev_title.setStyleSheet(
            "color: rgba(148,163,184,0.7); background: transparent; border: none;"
            "letter-spacing: 2px;"
        )
        dev_layout.addWidget(dev_title)

        # Avatar + name row
        avatar_row = QHBoxLayout()
        avatar_row.setSpacing(16)

        avatar = QLabel("")
        avatar.setFont(QFont("Segoe UI", 36))
        avatar.setFixedSize(64, 64)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet(
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:1,"
            "stop:0 rgba(124,58,237,0.4), stop:1 rgba(0,212,255,0.4));"
            "border: 2px solid rgba(0,212,255,0.5); border-radius: 32px;"
        )
        avatar_row.addWidget(avatar)

        name_col = QVBoxLayout()
        name_col.setSpacing(3)
        dev_name = QLabel("Mr. MIZ YT")
        dev_name.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        dev_name.setStyleSheet("color: #e2e8f0; background: transparent; border: none;")
        name_col.addWidget(dev_name)

        dev_role = QLabel("Python Developer  |  Content Creator")
        dev_role.setFont(QFont("Segoe UI", 11))
        dev_role.setStyleSheet("color: rgba(148,163,184,0.8); background: transparent; border: none;")
        name_col.addWidget(dev_role)

        dev_motto = QLabel("Building awesome tools for the community")
        dev_motto.setFont(QFont("Segoe UI", 10))
        dev_motto.setStyleSheet("color: rgba(0,212,255,0.7); background: transparent; border: none;")
        name_col.addWidget(dev_motto)
        avatar_row.addLayout(name_col)
        avatar_row.addStretch()
        dev_layout.addLayout(avatar_row)

        # Divider
        div = QFrame()
        div.setFixedHeight(1)
        div.setStyleSheet("background: rgba(255,255,255,0.08); border: none;")
        dev_layout.addWidget(div)

        # Links
        links_label = QLabel("  Connect")
        links_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        links_label.setStyleSheet(
            "color: rgba(148,163,184,0.6); background: transparent; border: none;"
            "letter-spacing: 2px;"
        )
        dev_layout.addWidget(links_label)

        yt_btn = LinkButton(
            "", "YouTube — Mr. MIZ YT",
            "https://www.youtube.com/channel/UC1K3SIHBQBRq_A9WDD5P2nw",
            "#ff4444"
        )
        dev_layout.addWidget(yt_btn)

        dc_btn = LinkButton(
            "", "Discord Server",
            "https://discord.gg/NxSgSYKEWC",
            "#5865f2"
        )
        dev_layout.addWidget(dc_btn)

        layout.addWidget(dev_card)

        # ── Features card ───────────────────────────────────────
        feat_card = GlassCard()
        feat_layout = QVBoxLayout(feat_card)
        feat_layout.setContentsMargins(28, 24, 28, 24)
        feat_layout.setSpacing(10)

        feat_title = QLabel("  Features")
        feat_title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        feat_title.setStyleSheet(
            "color: rgba(148,163,184,0.7); background: transparent; border: none;"
            "letter-spacing: 2px;"
        )
        feat_layout.addWidget(feat_title)

        features = [
            ("", "Basic & Scientific Calculator",    "#00d4ff"),
            ("", "Programmer Mode (BIN/HEX/OCT)",   "#7c3aed"),
            ("", "Graph Plotter (Matplotlib)",        "#34d399"),
            ("", "Unit & Currency Converter",         "#f59e0b"),
            ("", "Matrix Calculator (NumPy)",         "#ec4899"),
            ("", "Equation Solver (SymPy)",           "#00d4ff"),
            ("", "AI Math Solver (OpenRouter GPT)",  "#7c3aed"),
            ("", "Dark / Light / Galaxy Themes",     "#34d399"),
            ("", "Calculation History",               "#f59e0b"),
            ("", "Keyboard Shortcuts",               "#ec4899"),
        ]
        for icon, text, color in features:
            row = QHBoxLayout()
            row.setSpacing(10)
            dot = QLabel(icon)
            dot.setFont(QFont("Segoe UI", 14))
            dot.setStyleSheet(f"color: {color}; background: transparent; border: none;")
            dot.setFixedWidth(24)
            row.addWidget(dot)
            lbl = QLabel(text)
            lbl.setFont(QFont("Segoe UI", 12))
            lbl.setStyleSheet("color: rgba(226,232,240,0.9); background: transparent; border: none;")
            row.addWidget(lbl)
            row.addStretch()
            feat_layout.addLayout(row)

        layout.addWidget(feat_card)

        # ── Tech stack card ─────────────────────────────────────
        tech_card = GlassCard()
        tech_layout = QVBoxLayout(tech_card)
        tech_layout.setContentsMargins(28, 20, 28, 20)
        tech_layout.setSpacing(8)

        tech_title = QLabel("  Built With")
        tech_title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        tech_title.setStyleSheet(
            "color: rgba(148,163,184,0.7); background: transparent; border: none;"
            "letter-spacing: 2px;"
        )
        tech_layout.addWidget(tech_title)

        tech_row = QHBoxLayout()
        tech_row.setSpacing(10)
        for tech, color in [("Python", "#3b82f6"), ("PyQt6", "#22c55e"),
                             ("SymPy", "#f59e0b"), ("NumPy", "#00d4ff"),
                             ("Matplotlib", "#ec4899"), ("OpenRouter", "#7c3aed")]:
            chip = QLabel(tech)
            chip.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            chip.setStyleSheet(
                f"color: {color}; background: rgba(255,255,255,0.06);"
                f"border: 1px solid rgba(255,255,255,0.12);"
                "border-radius: 8px; padding: 5px 14px;"
            )
            tech_row.addWidget(chip)
        tech_row.addStretch()
        tech_layout.addLayout(tech_row)
        layout.addWidget(tech_card)

        # ── Footer ──────────────────────────────────────────────
        footer = QLabel("Made with  by Mr. MIZ YT  •  SuperCalc v1.0.0  •  2025")
        footer.setFont(QFont("Segoe UI", 10))
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: rgba(100,116,139,0.8); background: transparent; border: none;")
        layout.addWidget(footer)

        layout.addSpacing(16)

        scroll.setWidget(container)
        root.addWidget(scroll)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        # Deep space gradient background
        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0.0, QColor("#060612"))
        grad.setColorAt(0.5, QColor("#0a0a1f"))
        grad.setColorAt(1.0, QColor("#080818"))
        p.fillRect(0, 0, w, h, QBrush(grad))

        # Subtle radial glow top-left (cyan)
        glow1 = QRadialGradient(0, 0, 350)
        glow1.setColorAt(0.0, QColor(0, 212, 255, 25))
        glow1.setColorAt(1.0, QColor(0, 212, 255, 0))
        p.fillRect(0, 0, w, h, QBrush(glow1))

        # Radial glow bottom-right (purple)
        glow2 = QRadialGradient(w, h, 300)
        glow2.setColorAt(0.0, QColor(124, 58, 237, 20))
        glow2.setColorAt(1.0, QColor(124, 58, 237, 0))
        p.fillRect(0, 0, w, h, QBrush(glow2))

        p.end()
