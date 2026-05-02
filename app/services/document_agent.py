from typing import AsyncIterator

from langchain.embeddings import Embeddings
from langchain.messages import HumanMessage, SystemMessage
from langgraph.graph.state import CompiledStateGraph

from app.core.llm import get_embedding_model, get_react_agent
from app.core.settings import settings
from app.db.pinecone import pinecone_index

SYSTEM_PROMPT = SystemMessage(
    "You are a knowledge base owner. You will be provided with the questions and relevant info. "
    "If you don't know the answer say so."
)

USER_PROMPT = "Question: {question}\n\nRelevant context:\n{context}"

TOP_K = 5


class DocumentAgent:
    def __init__(
        self,
        agent: CompiledStateGraph,
        embedding_model: Embeddings | None = get_embedding_model(),
    ) -> None:
        self._agent = agent
        self._embedding_model = embedding_model

    async def stream(self, message: str) -> AsyncIterator[str]:
        context = await self._get_context(message)
        prompt = USER_PROMPT.format(question=message, context=context)
        async for chunk, _ in self._agent.astream(
            {"messages": [HumanMessage(prompt)]},
            stream_mode="messages",
        ):
            if chunk.text:
                yield chunk.text

    async def _get_context(self, query: str) -> str:
        embedded = await self._embedding_model.aembed_query(query)
        async with pinecone_index() as index:
            response = await index.query(
                vector=embedded,
                top_k=TOP_K,
                namespace=settings.pinecone.NAMESPACE,
                include_metadata=True,
            )
        return "\n\n".join(m.metadata["text"] for m in response.matches)


def get_document_agent() -> DocumentAgent:
    return DocumentAgent(agent=get_react_agent(system_prompt=SYSTEM_PROMPT))
