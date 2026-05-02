from fastapi import APIRouter

from app.routers.rest.documents import router as document_routers
from app.routers.rest.chat import router as document_agent_chat


def provide_api_v1_router() -> APIRouter:
    router = APIRouter()
    router.include_router(document_routers, tags=["documents"])
    router.include_router(document_agent_chat, tags=["chat", "agent"])
    return router
