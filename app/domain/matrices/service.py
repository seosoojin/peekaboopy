import time
import uuid
import numpy as np
from app.domain.workers.job import Job
import logging

logging.basicConfig(level=logging.ERROR)

class Service:
    def __init__(self, matrix_map, worker_pool, metrics, plotter):
        self.matrix_map = matrix_map
        self.worker_pool = worker_pool
        self.metrics = metrics
        self.plotter = plotter

    def reconstruct(self, algorithm: str, matrix_id: str, signal: np.ndarray, apply_gain: bool, max_iter: int, tol: float):

        m = self.matrix_map.get(matrix_id)

        if m is None:
            raise ValueError("matrix not found")

        if apply_gain:
            signal = self.apply_signal_gain(signal)

        start = time.time()

        result_id = str(uuid.uuid4())

        result = {
            "id": result_id,
            "issued_at": start,
        }

        def fn():
            try:
                res = m.reconstruct(algorithm, signal, max_iter, tol)
                res.id = result_id
                res.issued_at = start
                
                self.plotter.save(res)

                self.metrics.inc_done()
                self.metrics.add_processing_time(res.time_elapsed)
                self.metrics.add_latency(res.time_elapsed)

                logging.info(
                    f"{algorithm} calculation completed for matrix {matrix_id} "
                    f"in {res.iterations} iterations, "
                    f"{res.time_elapsed} ms"
                )

            except Exception as e:
                self.metrics.inc_drop()
                logging.exception(f"reconstruction failed: {e}")

        try:
            job = Job(id = result_id, fn = fn)
            self.worker_pool.schedule(job)
        except Exception as e:
            self.metrics.inc_drop()
            raise e

        return result

    def apply_signal_gain(signal: np.ndarray) -> np.ndarray:
        n = 64
        s = len(signal) // n

        g = signal.reshape(s, n).copy()

        l = np.arange(1, s + 1, dtype=np.float64)
        gamma = 100.0 + 1.0 / (20.0 * l * np.sqrt(l))

        g *= gamma[:, None]

        return g.reshape(-1)
    def decode_signal(self, raw: bytes) -> np.ndarray:
        text = raw.decode("utf-8")

        return np.fromstring(text, sep="\n", dtype=np.float32)
        