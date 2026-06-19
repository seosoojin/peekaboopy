from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.domain.metrics.metrics import Metrics
from app.domain.matrices.matrix import Matrix
from app.domain.workers import scheduler
from app.domain.workers.pool import Pool
from app.domain.plotter.plotter import Plotter
from app.domain.matrices.service import Service
from app.adapters.web.handlers.matrices import Matrix_Handler
from app.adapters.web.handlers.metrics import Metrics_Handler
from app.adapters.web.server import Server
from app.domain.workers.scheduler import Scheduler

def create_app():

    m1 = Matrix.load_matrix("./data/matrices/csv/H1.csv")
    m2 = Matrix.load_matrix("./data/matrices/csv/H2.csv")

    metrics = Metrics()
    worker_pool = Pool(size=1, metrics=metrics)

    scheduler = Scheduler(
        worker_pool=worker_pool,
        metrics=metrics,
    )
    
    plotter = Plotter(base_path="./data/results")

    service = Service(
        matrix_map={
            "H1": m1,
            "H2": m2,
        },
        worker_pool=worker_pool,
        metrics=metrics,
        plotter=plotter
    )

    handler = Matrix_Handler(service)
    metrics_handler = Metrics_Handler(metrics)
   

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        scheduler.start()

        yield 

        scheduler.stop()

    server = Server(lifespan=lifespan)
    server.add_router(handler.router, prefix="/matrices")
    server.add_router(metrics_handler.router, prefix="/metrics")

    app = server.get_app()

    return app