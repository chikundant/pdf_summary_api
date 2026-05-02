from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.document_agent import DocumentAgent, get_document_agent

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
async def chat(
    request: ChatRequest,
    agent: DocumentAgent = Depends(get_document_agent),
) -> StreamingResponse:
    return StreamingResponse(agent.stream(request.message), media_type="text/plain")
