from dataclasses import dataclass
from typing import Callable


@dataclass
class Job:
    id: str
    fn: Callable[[], None]

    def run(self):
        self.fn()