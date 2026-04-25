from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI

from app.core.settings import Settings
from app.routers.rest import provide_api_v1_router

settings = Settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_routers(app)
    yield


def setup_routers(app: FastAPI):
    api_v1_router = provide_api_v1_router()
    api_router = APIRouter()
    api_router.include_router(api_v1_router, prefix="/api/v1")
    app.include_router(api_router, prefix="/fastapi-template")
