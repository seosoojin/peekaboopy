# workers/worker_pool.py

import threading
from queue import Queue


class Pool:
    def __init__(self, size: int, metrics):
        self.metrics = metrics
        self.queue = Queue()
        self.workers = []
        self.running = True
        self.max_workers = size
        self.alive = 0

        for i in range(size):
            self._add_worker()
    def _worker_loop(self):
        while self.running:
            job = self.queue.get()

            if job is None:
                self.alive -= 1
                break

            try:
                job.run()
            finally:
                self.queue.task_done()

    def _add_worker(self):
        t = threading.Thread(target=self._worker_loop, daemon=True)
        self.workers.append(t)
        t.start()

    def add_worker(self):
        if len(self.workers) < self.max_workers:
            self._add_worker()

    def remove_worker(self):
        # simplificado (shutdown worker via poison pill)
        self.queue.put(None)

    def schedule(self, job):
        self.metrics.inc_queue()
        self.queue.put(job)

    def active_workers(self):
        return self.alive

    def get_queue_size(self):
        return self.queue.qsize()