from collections.abc import Callable

from fastapi import FastAPI
from typing import List, Optional

from fastapi.middleware.cors import CORSMiddleware


class Server:
    def __init__(self, title: str = "Peekaboo Python Port", lifespan: Optional[Callable] = None):
        self.app = FastAPI(title=title, lifespan=lifespan)

        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        self._routers = []

    def add_router(self, router, prefix: Optional[str] = None):
        self.app.include_router(router, prefix=prefix)
        self._routers.append((router, prefix))

    def add_routers(self, routers: List[tuple]):
        for router, prefix in routers:
            self.add_router(router, prefix)

    def get_app(self):
        return self.app