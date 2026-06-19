
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
from dataclasses import asdict

from app.domain.metrics.metrics import Metrics

class Metrics_Handler:
    def __init__(self, metrics: Metrics):
        self.metrics = metrics
        self.router = APIRouter()
        self._register_routes()

    def _register_routes(self):
        @self.router.get("")
        async def get():
            return asdict(self.metrics.export())