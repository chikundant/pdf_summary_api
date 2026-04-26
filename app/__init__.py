from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.settings import settings
from app.db.connections import provide_async_db_pool, provide_db_pool
from app.routers.rest import provide_api_v1_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db_pool = await provide_async_db_pool(settings.db)
    setup_routers(app)
    yield


def setup_routers(app: FastAPI):
    app.include_router(provide_api_v1_router(), prefix="/api")
