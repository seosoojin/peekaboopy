
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response

class Matrix_Handler:
    def __init__(self, service):
        self.service = service
        self.router = APIRouter()
        self._register_routes()

    def _register_routes(self):
        @self.router.post("/{matrix_id}/{algorithm}")
        async def reconstruct(matrix_id: str, algorithm: str, signal_csv: UploadFile = File(...)):
            raw = await signal_csv.read()

            signal = self.service.decode_signal(raw)

            if signal is None or len(signal) == 0:
                raise HTTPException(status_code=400, detail="Invalid signal")

            algorithm = algorithm.upper()

            return self.service.reconstruct(algorithm, matrix_id, signal, False, 10, 1e-4)

        @self.router.get("/images/{result_id}")
        def image(result_id: str):
            data = self.service.get_image(result_id)

            if data is None:
                raise HTTPException(status_code=404, detail="Image not found")

            return Response(content=data, media_type="image/png")