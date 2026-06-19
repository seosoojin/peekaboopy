from app.domain.reconstructor.result import Result
import numpy as np
from datetime import datetime

def CGNR(H, g, max_iter=10, tol=0):

        H = np.asarray(H, dtype=np.float64)
        g = np.asarray(g, dtype=np.float64)

        f = np.zeros(H.shape[1], dtype=np.float64)
        r = g.copy()

        z = H.T @ r
        p = z.copy()

        start_time = datetime.now()

        rerror = 0.0

        for cont in range(max_iter):

            w = H @ p

            zn = z @ z
            wn = w @ w

            if wn <= 1e-30:
                break

            a = zn / wn

            f += a * p
            r -= a * w

            z2 = H.T @ r
            b = (z2 @ z2) / max(zn, 1e-30)

            p = z2 + b * p

            z = z2

            err = np.sqrt(r @ r)
            rerror = err

            if err < tol:
                cont += 1
                break

        return Result(
            id = "",
            result=f,
            iterations=cont + 1,
            error=rerror,
            time_elapsed=(datetime.now() - start_time).total_seconds() * 1000,
            issued_at=start_time
        )