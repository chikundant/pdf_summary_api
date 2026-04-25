from fastapi import APIRouter

from app.routers.rest.documents import router as document_routers


def provide_api_v1_router() -> APIRouter:
    router = APIRouter()

    router.include_router(document_routers, prefix="/documents", tags=["documents"])

    return router
