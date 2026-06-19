import time
import threading
from typing import List
import psutil
from dataclasses import dataclass

@dataclass
class MetricsSnapshot:
    queued: int
    done: int
    dropped: int
    cpu_percent: float
    total_processing_time_ms: float
    avg_processing_time_ms: float
    p95_ms: float
    p99_ms: float
    mem_alloc: int
    mem_sys: int
    mem_mb: int
    heap_in_use: int

class Metrics:
    def __init__(self):
        self.lock = threading.Lock()
    
        self.queued = 0
        self.done = 0
        self.dropped = 0

        self.cpu_percent = 0.0
        self.total_processing_time = 0.0 

        self.latencies: List[float] = []
        self.lat_idx = 0
        self.lat_max = 1000

        self.last_updated = time.time()

        self._stop = False
    
    def inc_done(self):
        with self.lock:
            self.done += 1
            self.queued = max(0, self.queued - 1)

    def inc_drop(self):
        with self.lock:
            self.dropped += 1
            self.queued = max(0, self.queued - 1)

    def inc_queue(self):
        with self.lock:
            self.queued += 1

    def dec_queue(self):
        with self.lock:
            self.queued = max(0, self.queued - 1)

    def add_processing_time(self, ms: float):
        with self.lock:
            self.total_processing_time += ms

    def avg_processing_time(self) -> float:
        with self.lock:
            if self.done == 0:
                return 0.0
            return self.total_processing_time / self.done
        
    def add_latency(self, ms: float):
        with self.lock:
            if len(self.latencies) < self.lat_max:
                self.latencies.append(ms)
            else:
                self.latencies[self.lat_idx] = ms
                self.lat_idx = (self.lat_idx + 1) % self.lat_max

    def get_cpu(self) -> float:
        with self.lock:
            self._update_cpu()
            return self.cpu_percent

    def _update_cpu(self):
        self.cpu_percent = psutil.cpu_percent(interval=None)
        self.last_updated = time.time()

    def get_memory(self):
        mem = psutil.virtual_memory()
        return mem.total, mem.available, mem.used, mem.percent
    
    def get_memory_mb(self):
        total, available, used, percent = self.get_memory()
        return total // (1024 * 1024), available // (1024 * 1024), used // (1024 * 1024), percent

    def stop(self):
        self._stop = True

    def export(self) -> MetricsSnapshot:
        with self.lock:
            lat = sorted(self.latencies) if self.latencies else []

            p95 = lat[int(len(lat) * 0.95)] if lat else 0.0
            p99 = lat[int(len(lat) * 0.99)] if lat else 0.0

            return MetricsSnapshot(
                queued=self.queued,
                done=self.done,
                dropped=self.dropped,
                cpu_percent=self.cpu_percent,
                total_processing_time_ms=self.total_processing_time,
                avg_processing_time_ms=self.avg_processing_time(),
                p95_ms=p95,
                p99_ms=p99,
                mem_alloc=self.get_memory_mb()[2],
                mem_sys=self.get_memory_mb()[0],
                mem_mb=self.get_memory_mb()[3],
            )