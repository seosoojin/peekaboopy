from datetime import datetime
import threading
import time

class Scheduler:
    def __init__(self, worker_pool, metrics):
        self.pool = worker_pool
        self.metrics = metrics
        self.stop_event = threading.Event()

    def start(self):
        def loop():

            while not self.stop_event.is_set():
                time.sleep(0.5)

                cpu = self.metrics.get_cpu()
                active = self.pool.active_workers()
                queue = self.pool.get_queue_size()
                _, _, mem_mb, _ = self.metrics.get_memory_mb()

                print(f"[{datetime.now()}] CPU: {cpu:.2f}%, Active Workers: {active}, Queue Size: {queue}, Memory Usage: {mem_mb} MB")
                if ((cpu > 60 or mem_mb > 1024) and active > 1) or (queue < active):
                    self.pool.remove_worker()

                elif cpu < 40 and queue-1 > active and mem_mb < 2250:
                    self.pool.add_worker()

        t = threading.Thread(target=loop, daemon=True)
        t.start()
        return t

    def stop(self):
        self.stop_event.set()