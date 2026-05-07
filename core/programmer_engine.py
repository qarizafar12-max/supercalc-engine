"""
SuperCalc Programmer Engine
Handles base conversion (BIN/OCT/DEC/HEX) and bitwise operations.
"""


class ProgrammerEngine:
    def __init__(self):
        self.bit_width = 64  # 8, 16, 32, 64

    def set_bit_width(self, width: int):
        self.bit_width = width

    def _mask(self) -> int:
        return (1 << self.bit_width) - 1

    # ── Conversion ──────────────────────────────────────────────
    def to_bin(self, value: int) -> str:
        v = value & self._mask()
        b = bin(v)[2:]
        # Group in nibbles
        padded = b.zfill((len(b) + 3) // 4 * 4)
        return " ".join(padded[i:i+4] for i in range(0, len(padded), 4))

    def to_oct(self, value: int) -> str:
        return oct(value & self._mask())[2:].upper()

    def to_dec(self, value: int) -> str:
        return str(value)

    def to_hex(self, value: int) -> str:
        return hex(value & self._mask())[2:].upper()

    def from_base(self, text: str, base: int) -> int:
        text = text.replace(" ", "")
        if not text:
            return 0
        try:
            val = int(text, base)
            # Handle signed interpretation
            if val >= (1 << (self.bit_width - 1)):
                val -= (1 << self.bit_width)
            return val
        except ValueError:
            return 0

    # ── Bitwise ─────────────────────────────────────────────────
    def bitwise_and(self, a: int, b: int) -> int:
        return a & b

    def bitwise_or(self, a: int, b: int) -> int:
        return a | b

    def bitwise_xor(self, a: int, b: int) -> int:
        return a ^ b

    def bitwise_not(self, a: int) -> int:
        return ~a & self._mask()

    def left_shift(self, a: int, n: int) -> int:
        return (a << n) & self._mask()

    def right_shift(self, a: int, n: int) -> int:
        return a >> n

    # ── Validation helpers ───────────────────────────────────────
    @staticmethod
    def valid_chars_for_base(base: int) -> set:
        if base == 2:
            return set("01")
        elif base == 8:
            return set("01234567")
        elif base == 10:
            return set("0123456789")
        else:  # 16
            return set("0123456789ABCDEFabcdef")

    def all_representations(self, value: int) -> dict:
        return {
            "DEC": self.to_dec(value),
            "HEX": self.to_hex(value),
            "OCT": self.to_oct(value),
            "BIN": self.to_bin(value),
        }
