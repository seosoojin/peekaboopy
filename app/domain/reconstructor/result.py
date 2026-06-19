from dataclasses import dataclass
import numpy as np
from datetime import datetime

@dataclass
class Result:
    id: str
    result: np.ndarray
    iterations: int
    error: float
    time_elapsed: float
    issued_at: datetime