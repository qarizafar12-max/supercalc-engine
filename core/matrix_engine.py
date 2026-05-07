"""
SuperCalc Matrix Engine
Provides matrix operations: add, subtract, multiply, transpose, inverse, determinant.
"""
import numpy as np


class MatrixEngine:
    def parse(self, text: str) -> np.ndarray:
        """Parse a matrix from a string like '1 2; 3 4'."""
        rows = [r.strip() for r in text.strip().split(";") if r.strip()]
        data = []
        for r in rows:
            data.append([float(x) for x in r.split()])
        return np.array(data)

    def format_matrix(self, m: np.ndarray) -> str:
        """Format a NumPy matrix nicely."""
        if m.ndim == 0:
            return str(round(float(m), 6))
        rows = []
        for row in m:
            if row.ndim == 0:
                rows.append(str(round(float(row), 6)))
            else:
                rows.append("  ".join(f"{v:10.4f}" for v in row))
        return "\n".join(rows)

    def add(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        if a.shape != b.shape:
            raise ValueError("Matrices must have same dimensions for addition")
        return a + b

    def subtract(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        if a.shape != b.shape:
            raise ValueError("Matrices must have same dimensions for subtraction")
        return a - b

    def multiply(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        if a.shape[1] != b.shape[0]:
            raise ValueError(f"Cannot multiply {a.shape} × {b.shape}")
        return np.dot(a, b)

    def transpose(self, a: np.ndarray) -> np.ndarray:
        return a.T

    def inverse(self, a: np.ndarray) -> np.ndarray:
        if a.shape[0] != a.shape[1]:
            raise ValueError("Matrix must be square to invert")
        det = np.linalg.det(a)
        if abs(det) < 1e-12:
            raise ValueError("Matrix is singular (determinant = 0), cannot invert")
        return np.linalg.inv(a)

    def determinant(self, a: np.ndarray) -> float:
        if a.shape[0] != a.shape[1]:
            raise ValueError("Matrix must be square to compute determinant")
        return float(round(np.linalg.det(a), 8))

    def eigenvalues(self, a: np.ndarray) -> str:
        if a.shape[0] != a.shape[1]:
            raise ValueError("Matrix must be square")
        vals = np.linalg.eigvals(a)
        parts = []
        for v in vals:
            if abs(v.imag) < 1e-10:
                parts.append(f"{v.real:.6g}")
            else:
                parts.append(f"{v.real:.4g} + {v.imag:.4g}i")
        return ", ".join(parts)

    def rank(self, a: np.ndarray) -> int:
        return int(np.linalg.matrix_rank(a))
