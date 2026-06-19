from app.domain.reconstructor.result import Result
import numpy as np
from datetime import datetime

def CGNE(H, g, max_iter=10, tol=0):

        H = np.asarray(H, dtype=np.float64)
        g = np.asarray(g, dtype=np.float64)

        f = np.zeros(H.shape[1], dtype=np.float64)
        r = g.copy()
        p = H.T @ r

        start_time = datetime.now()
        rerror = 0.0

        tol_sq = tol ** 2
        r_norm_sq = r @ r

        for cont in range(max_iter):
            if r_norm_sq < tol_sq:
                break

            Hp = H @ p
            Hp_norm_sq = Hp @ Hp

            if Hp_norm_sq <= 1e-30:
                break

            a = r_norm_sq / Hp_norm_sq

            f += a * p
            r -= a * Hp

            r_new_norm_sq = r @ r
            
            if r_norm_sq <= 1e-30:
                break

            b = r_new_norm_sq / r_norm_sq
            p = H.T @ r + b * p

            r_norm_sq = r_new_norm_sq
            rerror = np.sqrt(r_norm_sq)

        return Result(
            id = "",
            result=f,
            iterations=cont + 1,
            error=rerror,
            time_elapsed=(datetime.now() - start_time).total_seconds() * 1000,
            issued_at=start_time
        )