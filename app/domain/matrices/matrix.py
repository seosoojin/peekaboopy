import numpy as np
from dataclasses import dataclass
from typing import Tuple
from app.domain.reconstructor.cgne import CGNE
from app.domain.reconstructor.cgnr import CGNR
from app.domain.reconstructor.result import Result


class Matrix:
    def __init__(self, data: np.ndarray, rows: int, cols: int, source: str):
        self.data = data
        self.rows = rows
        self.cols = cols
        self.source = source

    @staticmethod
    def load_matrix(filename: str) -> "Matrix":
        data = np.loadtxt(filename, delimiter=",", dtype=np.float32)

        return Matrix(
            data=data,
            rows=data.shape[0],
            cols=data.shape[1],
            source=filename
        )

    def reconstruct(self, algorithm: str, signal: np.ndarray, max_iter: int, tol: float):
        if algorithm == "CGNR":
            res = CGNR(
                self.data,
                signal,
                max_iter,
                tol
            )
        elif algorithm == "CGNE":
            res = CGNE(
                self.data,
                signal,
                max_iter,
                tol
            )
        else:
            res = CGNR(
                self.data,
                signal,
                max_iter,
                tol
            )
        
        return res

    def get_id(self) -> str:
        return self.source