
import os
import numpy as np
from PIL import Image
from app.domain.reconstructor.result import Result

class Plotter:
    def __init__(self, base_path: str):
        self.base_path = base_path

    def save(self, result: Result):
        f = np.asarray(result.result)

        n = len(f)

        w = int(round(n ** 0.5))

        if w * w == n:
            h = w
        else:
            h = n // w
            if w * h != n:
                w = n
                h = 1

        mn = float(f.min())
        mx = float(f.max())

        rng = mx - mn if mx != mn else 1.0

        img = (
            (f.reshape((h, w), order="F") - mn) / rng * 255.0
        ).astype(np.uint8)

        path = os.path.join(self.base_path, f"{result.id}.png")

        os.makedirs(self.base_path, exist_ok=True)

        Image.fromarray(img, mode="L").save(path)

        return path