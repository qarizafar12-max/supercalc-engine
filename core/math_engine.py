"""
SuperCalc Math Engine
Provides safe expression evaluation, scientific functions, and equation solving via SymPy.
"""
import math
import sympy as sp
from sympy import symbols, solve, sympify, factorial, sqrt, log, exp, sin, cos, tan, pi, E
from sympy import asin, acos, atan, Abs, ceiling, floor, cbrt


class MathEngine:
    def __init__(self):
        self.angle_mode = "DEG"  # DEG or RAD
        self.last_result = 0

    def set_angle_mode(self, mode: str):
        self.angle_mode = mode.upper()

    def _to_rad(self, val):
        if self.angle_mode == "DEG":
            return math.radians(float(val))
        return float(val)

    def _from_rad(self, val):
        if self.angle_mode == "DEG":
            return math.degrees(float(val))
        return float(val)

    def evaluate(self, expression: str) -> str:
        """Safely evaluate a math expression string and return result as string."""
        try:
            expr = expression.strip()
            if not expr:
                return "0"

            # Replace common user-friendly tokens
            expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**")
            expr = expr.replace("π", str(math.pi)).replace("℮", str(math.e))
            expr = expr.replace("√(", "math.sqrt(").replace("∛(", "math.cbrt(")

            # Build a safe namespace
            safe_globals = {
                "__builtins__": {},
                "math": math,
                "sin": lambda x: math.sin(self._to_rad(x)),
                "cos": lambda x: math.cos(self._to_rad(x)),
                "tan": lambda x: math.tan(self._to_rad(x)),
                "asin": lambda x: self._from_rad(math.asin(x)),
                "acos": lambda x: self._from_rad(math.acos(x)),
                "atan": lambda x: self._from_rad(math.atan(x)),
                "log": math.log10,
                "log10": math.log10,
                "ln": math.log,
                "log2": math.log2,
                "sqrt": math.sqrt,
                "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
                "factorial": math.factorial,
                "abs": abs,
                "ceil": math.ceil,
                "floor": math.floor,
                "exp": math.exp,
                "pow": pow,
                "pi": math.pi,
                "e": math.e,
                "ans": self.last_result,
            }

            result = eval(expr, safe_globals)

            if isinstance(result, complex):
                if result.imag == 0:
                    result = result.real
                else:
                    return f"{result.real:.10g} + {result.imag:.10g}i"

            if isinstance(result, float):
                if math.isnan(result):
                    return "Not a Number"
                if math.isinf(result):
                    return "Infinity" if result > 0 else "-Infinity"
                # Remove trailing zeros but show enough precision
                formatted = f"{result:.10g}"
                self.last_result = result
                return formatted

            self.last_result = float(result)
            return str(result)

        except ZeroDivisionError:
            return "Cannot divide by zero"
        except OverflowError:
            return "Result too large"
        except ValueError as e:
            return f"Math error: {e}"
        except Exception as e:
            return f"Error: {e}"

    def solve_equation(self, equation_str: str) -> str:
        """Solve an equation like 'x**2 - 4 = 0' symbolically."""
        try:
            equation_str = equation_str.strip()
            equation_str = equation_str.replace("^", "**")
            equation_str = equation_str.replace("×", "*").replace("÷", "/")

            if "=" in equation_str:
                left, right = equation_str.split("=", 1)
                expr = sympify(left.strip()) - sympify(right.strip())
            else:
                expr = sympify(equation_str)

            # Detect variable to solve for
            free_syms = expr.free_symbols
            if not free_syms:
                val = float(expr)
                return f"Constant: {val}"

            var = sorted(free_syms, key=lambda s: s.name)[0]
            solutions = solve(expr, var)

            if not solutions:
                return f"No solution found for {var}"

            parts = []
            for s in solutions:
                try:
                    numeric = complex(s)
                    if numeric.imag == 0:
                        parts.append(f"{var} = {float(numeric.real):.6g}")
                    else:
                        parts.append(f"{var} = {numeric:.6g}")
                except Exception:
                    parts.append(f"{var} = {s}")

            return "\n".join(parts)

        except Exception as e:
            return f"Solver error: {e}"

    def build_expression_for_display(self, tokens: list) -> str:
        return "".join(tokens)
