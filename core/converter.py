"""
SuperCalc Converter Engine
Handles unit conversion for physical units AND live currency conversion via Exchange Rate API.
Uses EXCHANGE_RATE_API_KEY environment variable.
Falls back to cached rates with a notice when offline.
"""
import json
import os
import time
import threading
import requests

# ── Cache file location ──────────────────────────────────────────────────────
_CACHE_FILE = os.path.join(os.path.dirname(__file__), "..", "assets", "currency_cache.json")
# Use environment variable for API key
_API_TOKEN = os.getenv("EXCHANGE_RATE_API_KEY", "")
_API_BASE = "https://api.apilayer.com/exchangerates_data"   # apilayer format
_CACHE_TTL = 3600  # Re-fetch every 1 hour

# ── Physical unit definitions (base-unit factor system) ──────────────────────
UNIT_CATEGORIES = {
    "Length": {
        "units": ["Meter", "Kilometer", "Centimeter", "Millimeter", "Micrometer",
                  "Mile", "Yard", "Foot", "Inch", "Nautical Mile", "Light Year"],
        "to_base": {
            "Meter": 1, "Kilometer": 1e3, "Centimeter": 1e-2, "Millimeter": 1e-3,
            "Micrometer": 1e-6, "Mile": 1609.344, "Yard": 0.9144, "Foot": 0.3048,
            "Inch": 0.0254, "Nautical Mile": 1852, "Light Year": 9.461e15,
        },
    },
    "Weight / Mass": {
        "units": ["Kilogram", "Gram", "Milligram", "Metric Ton", "Pound", "Ounce",
                  "Stone", "Short Ton", "Long Ton"],
        "to_base": {
            "Kilogram": 1, "Gram": 1e-3, "Milligram": 1e-6, "Metric Ton": 1e3,
            "Pound": 0.453592, "Ounce": 0.0283495, "Stone": 6.35029,
            "Short Ton": 907.185, "Long Ton": 1016.05,
        },
    },
    "Temperature": {
        "units": ["Celsius", "Fahrenheit", "Kelvin", "Rankine"],
        "to_base": None,  # Special handling
    },
    "Speed": {
        "units": ["m/s", "km/h", "mph", "ft/s", "Knot", "Mach"],
        "to_base": {
            "m/s": 1, "km/h": 1/3.6, "mph": 0.44704, "ft/s": 0.3048,
            "Knot": 0.514444, "Mach": 340.29,
        },
    },
    "Area": {
        "units": ["Square Meter", "Square Kilometer", "Square Mile", "Square Yard",
                  "Square Foot", "Square Inch", "Hectare", "Acre"],
        "to_base": {
            "Square Meter": 1, "Square Kilometer": 1e6, "Square Mile": 2.59e6,
            "Square Yard": 0.836127, "Square Foot": 0.092903,
            "Square Inch": 6.4516e-4, "Hectare": 1e4, "Acre": 4046.86,
        },
    },
    "Volume": {
        "units": ["Liter", "Milliliter", "Cubic Meter", "Cubic Centimeter",
                  "Gallon (US)", "Quart", "Pint", "Cup", "Fluid Ounce"],
        "to_base": {
            "Liter": 1, "Milliliter": 1e-3, "Cubic Meter": 1e3, "Cubic Centimeter": 1e-3,
            "Gallon (US)": 3.78541, "Quart": 0.946353, "Pint": 0.473176,
            "Cup": 0.236588, "Fluid Ounce": 0.0295735,
        },
    },
    "Time": {
        "units": ["Second", "Millisecond", "Microsecond", "Minute", "Hour",
                  "Day", "Week", "Month", "Year"],
        "to_base": {
            "Second": 1, "Millisecond": 1e-3, "Microsecond": 1e-6,
            "Minute": 60, "Hour": 3600, "Day": 86400, "Week": 604800,
            "Month": 2.628e6, "Year": 3.156e7,
        },
    },
    "Data Storage": {
        "units": ["Bit", "Byte", "Kilobyte", "Megabyte", "Gigabyte", "Terabyte",
                  "Petabyte", "Kibibyte", "Mebibyte", "Gibibyte"],
        "to_base": {
            "Bit": 0.125, "Byte": 1, "Kilobyte": 1e3, "Megabyte": 1e6,
            "Gigabyte": 1e9, "Terabyte": 1e12, "Petabyte": 1e15,
            "Kibibyte": 1024, "Mebibyte": 1048576, "Gibibyte": 1073741824,
        },
    },
    "Pressure": {
        "units": ["Pascal", "Kilopascal", "Megapascal", "Bar", "Atmosphere",
                  "PSI", "mmHg", "Torr"],
        "to_base": {
            "Pascal": 1, "Kilopascal": 1e3, "Megapascal": 1e6, "Bar": 1e5,
            "Atmosphere": 101325, "PSI": 6894.76, "mmHg": 133.322, "Torr": 133.322,
        },
    },
    "Energy": {
        "units": ["Joule", "Kilojoule", "Calorie", "Kilocalorie", "Watt-hour",
                  "Kilowatt-hour", "Electronvolt", "BTU"],
        "to_base": {
            "Joule": 1, "Kilojoule": 1e3, "Calorie": 4.184, "Kilocalorie": 4184,
            "Watt-hour": 3600, "Kilowatt-hour": 3.6e6, "Electronvolt": 1.60218e-19,
            "BTU": 1055.06,
        },
    },
    "Currency": {
        "units": [],      # Pre-filled below after _COMMON_CURRENCIES is defined
        "rates": {},      # Pre-filled below with hardcoded fallback
        "last_update": 0,
        "offline": True,  # Assume offline until API responds
    },
}

# Common currency list
_COMMON_CURRENCIES = [
    "USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "CNY", "HKD", "NZD",
    "SEK", "KRW", "SGD", "NOK", "MXN", "INR", "RUB", "ZAR", "BRL", "TRY",
    "AED", "SAR", "PKR", "BDT", "EGP", "PLN", "DKK", "TWD", "THB", "MYR",
]

# ── Hard-coded fallback rates (April 2025 approximate, USD base) ─────────────
_FALLBACK_RATES = {
    "USD": 1.0,    "EUR": 0.92,  "GBP": 0.79,  "JPY": 149.5, "AUD": 1.54,
    "CAD": 1.36,  "CHF": 0.90,  "CNY": 7.24,  "HKD": 7.82,  "NZD": 1.63,
    "SEK": 10.5,  "KRW": 1330,  "SGD": 1.34,  "NOK": 10.6,  "MXN": 17.15,
    "INR": 83.5,  "RUB": 90.0,  "ZAR": 18.7,  "BRL": 4.97,  "TRY": 32.1,
    "AED": 3.67,  "SAR": 3.75,  "PKR": 278.5, "BDT": 110.0, "EGP": 30.9,
    "PLN": 3.98,  "DKK": 6.87,  "TWD": 31.8,  "THB": 35.1,  "MYR": 4.72,
}

# Pre-populate Currency so the dropdown is NEVER empty at startup
UNIT_CATEGORIES["Currency"]["units"] = sorted(_FALLBACK_RATES.keys())
UNIT_CATEGORIES["Currency"]["rates"] = dict(_FALLBACK_RATES)


def _load_cache() -> dict:
    try:
        if os.path.exists(_CACHE_FILE):
            with open(_CACHE_FILE, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _save_cache(data: dict):
    try:
        os.makedirs(os.path.dirname(_CACHE_FILE), exist_ok=True)
        with open(_CACHE_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass


def fetch_exchange_rates(on_done=None):
    """
    Fetch latest exchange rates from API (USD base).
    Calls on_done(rates_dict, offline_flag, timestamp) when finished.
    Runs in background thread so UI stays responsive.
    """
    def _worker():
        cache = _load_cache()
        cached_rates = cache.get("rates", {})
        cached_time = cache.get("timestamp", 0)
        cached_currencies = cache.get("currencies", _COMMON_CURRENCIES)

        # Try to use cache if it's still fresh
        if time.time() - cached_time < _CACHE_TTL and cached_rates:
            if on_done:
                on_done(cached_rates, False, cached_time)
            return

        # Attempt live fetch
        try:
            headers = {"apikey": _API_TOKEN}
            symbols_str = ",".join(_COMMON_CURRENCIES)
            url = f"{_API_BASE}/latest?base=USD&symbols={symbols_str}"
            resp = requests.get(url, headers=headers, timeout=8)

            if resp.status_code == 200:
                data = resp.json()
                rates = data.get("rates", {})
                if rates:
                    now = time.time()
                    _save_cache({"rates": rates, "timestamp": now,
                                 "currencies": list(rates.keys())})
                    if on_done:
                        on_done(rates, False, now)
                    return

            # API failed, try fallback apilayer format
            url2 = f"https://api.currencyapi.com/v3/latest?base_currency=USD"
            resp2 = requests.get(url2, headers={"apikey": _API_TOKEN}, timeout=8)
            if resp2.status_code == 200:
                data2 = resp2.json()
                raw = data2.get("data", {})
                rates = {k: v["value"] for k, v in raw.items() if "value" in v}
                if rates:
                    now = time.time()
                    _save_cache({"rates": rates, "timestamp": now,
                                 "currencies": list(rates.keys())})
                    if on_done:
                        on_done(rates, False, now)
                    return

        except Exception:
            pass

        # Offline — return cached data with flag
        if cached_rates:
            if on_done:
                on_done(cached_rates, True, cached_time)
        else:
            # Hard-coded fallback rates (approximate, April 2025)
            fallback = {
                "USD": 1, "EUR": 0.92, "GBP": 0.79, "JPY": 149.5, "AUD": 1.54,
                "CAD": 1.36, "CHF": 0.90, "CNY": 7.24, "INR": 83.5, "PKR": 278.5,
                "AED": 3.67, "SAR": 3.75, "BRL": 4.97, "MXN": 17.15, "KRW": 1330,
                "SGD": 1.34, "HKD": 7.82, "NZD": 1.63, "SEK": 10.5, "TRY": 32.1,
                "RUB": 90.0, "ZAR": 18.7, "EGP": 30.9, "BDT": 110, "THB": 35.1,
                "MYR": 4.72, "PLN": 3.98, "DKK": 6.87, "TWD": 31.8, "NOK": 10.6,
            }
            _save_cache({"rates": fallback, "timestamp": 0,
                         "currencies": list(fallback.keys())})
            if on_done:
                on_done(fallback, True, 0)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()


# ── Converter logic ──────────────────────────────────────────────────────────

def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """Convert temperature between Celsius, Fahrenheit, Kelvin, Rankine."""
    # First to Celsius
    if from_unit == "Celsius":
        c = value
    elif from_unit == "Fahrenheit":
        c = (value - 32) * 5 / 9
    elif from_unit == "Kelvin":
        c = value - 273.15
    elif from_unit == "Rankine":
        c = (value - 491.67) * 5 / 9
    else:
        c = value

    if to_unit == "Celsius":
        return c
    elif to_unit == "Fahrenheit":
        return c * 9 / 5 + 32
    elif to_unit == "Kelvin":
        return c + 273.15
    elif to_unit == "Rankine":
        return (c + 273.15) * 9 / 5
    else:
        return c


def convert_physical(value: float, category: str, from_unit: str, to_unit: str) -> float:
    """Convert between physical units using base-unit factor system."""
    if category == "Temperature":
        return convert_temperature(value, from_unit, to_unit)

    cat = UNIT_CATEGORIES.get(category)
    if not cat:
        raise ValueError(f"Unknown category: {category}")

    factors = cat["to_base"]
    if from_unit not in factors or to_unit not in factors:
        raise ValueError(f"Unknown units: {from_unit}, {to_unit}")

    base_value = value * factors[from_unit]
    return base_value / factors[to_unit]


def convert_currency(value: float, from_cur: str, to_cur: str, rates: dict) -> float:
    """Convert currency using rates dict (all relative to USD base)."""
    if not rates:
        raise ValueError("No exchange rate data available")
    if from_cur not in rates or to_cur not in rates:
        raise ValueError(f"Unknown currency: {from_cur} or {to_cur}")
    in_usd = value / rates[from_cur]
    return in_usd * rates[to_cur]
