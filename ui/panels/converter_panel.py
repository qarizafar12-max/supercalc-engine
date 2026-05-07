"""
SuperCalc — Unit & Currency Converter Panel
Physical units + live currency rates via API with offline fallback.
"""
import time
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QComboBox, QLineEdit, QPushButton, QFrame,
                              QScrollArea, QSizePolicy)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont

from core.converter import (UNIT_CATEGORIES, fetch_exchange_rates,
                             convert_physical, convert_currency)


class ConverterPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._currency_rates = {}
        self._is_offline = False
        self._rates_timestamp = 0
        self._setup_ui()
        # Fetch rates in background on startup
        fetch_exchange_rates(self._on_rates_loaded)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        # ── Header ─────────────────────────────────────────────
        header = QHBoxLayout()
        title = QLabel("Unit & Currency Converter")
        title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        title.setStyleSheet("color: #e2e8f0;")
        header.addWidget(title)
        header.addStretch()

        # Offline badge (hidden by default)
        self._offline_badge = QLabel("⚡ Offline — Cached Rates")
        self._offline_badge.setObjectName("offline_badge")
        self._offline_badge.setVisible(False)
        header.addWidget(self._offline_badge)

        # Refresh button
        self._refresh_btn = QPushButton("↻ Refresh Rates")
        self._refresh_btn.setObjectName("btn_sci")
        self._refresh_btn.setFixedHeight(30)
        self._refresh_btn.clicked.connect(self._refresh_rates)
        header.addWidget(self._refresh_btn)

        layout.addLayout(header)

        # ── Category selector ───────────────────────────────────
        cat_row = QHBoxLayout()
        cat_row.addWidget(QLabel("Category:"))
        self._cat_combo = QComboBox()
        self._cat_combo.addItems(list(UNIT_CATEGORIES.keys()))
        self._cat_combo.currentTextChanged.connect(self._on_category_changed)
        cat_row.addWidget(self._cat_combo, stretch=1)
        layout.addLayout(cat_row)

        # ── Conversion card ─────────────────────────────────────
        card = QFrame()
        card.setObjectName("display_frame")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)

        # FROM row
        from_row = QHBoxLayout()
        from_row.addWidget(QLabel("From:"))
        self._from_val = QLineEdit()
        self._from_val.setPlaceholderText("Enter value…")
        self._from_val.textChanged.connect(self._convert)
        from_row.addWidget(self._from_val, stretch=1)
        self._from_unit = QComboBox()
        self._from_unit.setMinimumWidth(160)
        self._from_unit.currentIndexChanged.connect(self._convert)
        from_row.addWidget(self._from_unit)
        card_layout.addLayout(from_row)

        # Swap button
        swap_row = QHBoxLayout()
        swap_row.addStretch()
        swap_btn = QPushButton("⇅ Swap")
        swap_btn.setObjectName("btn_operator")
        swap_btn.setFixedWidth(90)
        swap_btn.setFixedHeight(32)
        swap_btn.clicked.connect(self._swap)
        swap_row.addWidget(swap_btn)
        swap_row.addStretch()
        card_layout.addLayout(swap_row)

        # TO row
        to_row = QHBoxLayout()
        to_row.addWidget(QLabel("To:"))
        to_row.addSpacing(10)
        self._to_val = QLabel("—")
        self._to_val.setObjectName("result_text")
        self._to_val.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        to_row.addWidget(self._to_val, stretch=1)
        self._to_unit = QComboBox()
        self._to_unit.setMinimumWidth(160)
        self._to_unit.currentIndexChanged.connect(self._convert)
        to_row.addWidget(self._to_unit)
        card_layout.addLayout(to_row)

        # Formula label
        self._formula_lbl = QLabel("")
        self._formula_lbl.setStyleSheet("color: #64748b; font-size: 12px;")
        self._formula_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(self._formula_lbl)

        layout.addWidget(card)

        # ── Rate info for currency ──────────────────────────────
        self._rate_info = QLabel("")
        self._rate_info.setStyleSheet("color: #64748b; font-size: 11px;")
        self._rate_info.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self._rate_info)

        layout.addStretch()

        # Populate first category
        self._on_category_changed(self._cat_combo.currentText())

    # ── Slots ──────────────────────────────────────────────────────────────

    def _on_rates_loaded(self, rates: dict, offline: bool, timestamp: float):
        self._currency_rates = rates
        self._is_offline = offline
        self._rates_timestamp = timestamp

        # Update Currency category unit list
        cat = UNIT_CATEGORIES["Currency"]
        cat["units"] = sorted(rates.keys())
        cat["rates"] = rates
        cat["offline"] = offline
        cat["last_update"] = timestamp

        self._offline_badge.setVisible(offline)

        # If currency is currently selected, refresh dropdowns
        if self._cat_combo.currentText() == "Currency":
            self._on_category_changed("Currency")

        if not offline and timestamp > 0:
            from datetime import datetime
            dt = datetime.fromtimestamp(timestamp).strftime("%H:%M %d/%m/%Y")
            self._rate_info.setText(f"Live rates as of {dt}")
        elif offline:
            self._rate_info.setText("⚠ Using cached rates — may differ from live rates")

    def _on_category_changed(self, category: str):
        cat = UNIT_CATEGORIES.get(category, {})
        units = cat.get("units", [])

        self._from_unit.blockSignals(True)
        self._to_unit.blockSignals(True)
        self._from_unit.clear()
        self._to_unit.clear()
        self._from_unit.addItems(units)
        self._to_unit.addItems(units)
        if len(units) >= 2:
            self._to_unit.setCurrentIndex(1)
        self._from_unit.blockSignals(False)
        self._to_unit.blockSignals(False)

        if category == "Currency":
            offline = UNIT_CATEGORIES["Currency"].get("offline", False)
            self._offline_badge.setVisible(offline)
        else:
            self._offline_badge.setVisible(False)

        self._rate_info.setText("")
        self._convert()

    def _convert(self):
        category = self._cat_combo.currentText()
        from_unit = self._from_unit.currentText()
        to_unit = self._to_unit.currentText()
        raw = self._from_val.text().strip()

        if not raw:
            self._to_val.setText("—")
            self._formula_lbl.setText("")
            return
        try:
            value = float(raw)
        except ValueError:
            self._to_val.setText("Invalid input")
            return

        try:
            if category == "Currency":
                rates = UNIT_CATEGORIES["Currency"].get("rates", self._currency_rates)
                if not rates:
                    self._to_val.setText("Loading rates…")
                    return
                result = convert_currency(value, from_unit, to_unit, rates)
                self._formula_lbl.setText(
                    f"1 {from_unit} = {rates.get(to_unit, 1) / rates.get(from_unit, 1):.6g} {to_unit}")
            else:
                result = convert_physical(value, category, from_unit, to_unit)
                self._formula_lbl.setText(f"{from_unit} → {to_unit}")

            # Format number nicely
            if abs(result) >= 1e10 or (abs(result) < 1e-4 and result != 0):
                display = f"{result:.6e}"
            else:
                display = f"{result:,.8g}"

            self._to_val.setText(display)

        except Exception as e:
            self._to_val.setText(f"Error: {e}")

    def _swap(self):
        fi = self._from_unit.currentIndex()
        ti = self._to_unit.currentIndex()
        self._from_unit.setCurrentIndex(ti)
        self._to_unit.setCurrentIndex(fi)
        # Also swap values
        result_text = self._to_val.text()
        if result_text not in ("—", "") and not result_text.startswith("Error"):
            self._from_val.setText(result_text.replace(",", ""))

    def _refresh_rates(self):
        self._refresh_btn.setText("↻ Refreshing…")
        self._refresh_btn.setEnabled(False)
        # Force refresh by clearing cache timestamp
        UNIT_CATEGORIES["Currency"]["last_update"] = 0
        fetch_exchange_rates(self._on_rates_refreshed)

    def _on_rates_refreshed(self, rates, offline, timestamp):
        self._on_rates_loaded(rates, offline, timestamp)
        self._refresh_btn.setText("↻ Refresh Rates")
        self._refresh_btn.setEnabled(True)
