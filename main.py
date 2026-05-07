# -*- coding: utf-8 -*-
"""
SuperCalc -- Application Entry Point
Shows animated splash screen, then launches main window.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from ui.splash_screen import SplashScreen
from ui.main_window   import MainWindow


def load_stylesheet(app: QApplication):
    qss_path = os.path.join(os.path.dirname(__file__), "ui", "styles.qss")
    try:
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print(f"[WARN] stylesheet not found at {qss_path}")


def main():
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"

    app = QApplication(sys.argv)
    app.setApplicationName("SuperCalc")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Mr. MIZ YT")
    app.setFont(QFont("Segoe UI", 10))

    load_stylesheet(app)

    # ── Splash screen ─────────────────────────────────────────────────────────
    splash = SplashScreen()
    splash.show()
    app.processEvents()

    # ── Main window (created in background, shown after splash) ───────────────
    window = MainWindow(app)

    def _on_splash_done():
        window.setWindowOpacity(0.0)
        window.show()
        # Fade-in main window
        from PyQt6.QtCore import QTimer
        _op = [0.0]
        _timer = QTimer()

        def _tick():
            _op[0] = min(1.0, _op[0] + 0.06)
            window.setWindowOpacity(_op[0])
            if _op[0] >= 1.0:
                _timer.stop()

        _timer.timeout.connect(_tick)
        _timer.setInterval(16)
        _timer.start()

    splash.finished.connect(_on_splash_done)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
