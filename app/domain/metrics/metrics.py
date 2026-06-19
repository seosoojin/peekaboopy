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
            queued = self.queued
            done = self.done
            dropped = self.dropped
            cpu_percent = self.cpu_percent
            total_processing_time = self.total_processing_time
            latencies = list(self.latencies)

        if latencies:
            lat_sorted = sorted(latencies)
            p95 = lat_sorted[int(len(lat_sorted) * 0.95)]
            p99 = lat_sorted[int(len(lat_sorted) * 0.99)]
        else:
            p95 = 0.0
            p99 = 0.0

        mem_total, mem_available, mem_used, percent = self.get_memory()

        avg = total_processing_time / done if done > 0 else 0.0

        return MetricsSnapshot(
            queued=queued,
            done=done,
            dropped=dropped,
            cpu_percent=cpu_percent,
            total_processing_time_ms=total_processing_time,
            avg_processing_time_ms=avg,
            p95_ms=p95,
            p99_ms=p99,
            mem_alloc=mem_used // (1024 * 1024),
            mem_sys=mem_total // (1024 * 1024),
            mem_mb=percent,
            heap_in_use=mem_used // (1024 * 1024)
        )