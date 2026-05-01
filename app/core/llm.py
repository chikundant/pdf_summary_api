from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.core.settings import settings
from langchain_openai.embeddings import OpenAIEmbeddings


def get_chat_model(model: str | None = None) -> BaseChatModel:
    return ChatOpenAI(
        model=model or settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
    )


def get_embedding_model(
    model: str | None = "text-embedding-3-small",
) -> OpenAIEmbeddings:
    return OpenAIEmbeddings(model=model, api_key=settings.OPENAI_API_KEY)
