from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from app.core.settings import settings
from langchain_openai.embeddings import OpenAIEmbeddings
from langgraph.graph.state import CompiledStateGraph
from langchain.agents import create_agent


def get_openai_chat_model(model: str | None = None) -> BaseChatModel:
    return ChatOpenAI(
        model=model or settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
    )


def get_anthropic_chat_model(model: str = "claude-sonnet-4-6") -> BaseChatModel:
    return ChatAnthropic(
        model=model,
        anthropic_api_key=settings.ANTHROPIC_API_KEY,
    )


def get_embedding_model(
    model: str | None = "text-embedding-3-small",
) -> OpenAIEmbeddings:
    return OpenAIEmbeddings(model=model, api_key=settings.OPENAI_API_KEY)


def get_react_agent(
    system_prompt: str,
    model: str | BaseChatModel = get_anthropic_chat_model(),
) -> CompiledStateGraph:
    agent = create_agent(model=model, system_prompt=system_prompt)
    return agent
