from typing import AsyncIterator

from langchain.messages import HumanMessage, SystemMessage
from langgraph.graph.state import CompiledStateGraph

from app.core.llm import get_react_agent

SYSTEM_PROMPT = SystemMessage(
    "You are a knowledge base owner. You will be provided with the questions and relevant info. "
    "If you don't know the answer say so."
)


class DocumentAgent:
    def __init__(self, agent: CompiledStateGraph) -> None:
        self._agent = agent

    async def stream(self, message: str) -> AsyncIterator[str]:
        async for chunk, _ in self._agent.astream(
            {"messages": [HumanMessage(message)]},
            stream_mode="messages",
        ):
            print(chunk)
            print(_)
            print("---")
            if chunk.text:
                yield chunk.text


def get_document_agent() -> DocumentAgent:
    return DocumentAgent(agent=get_react_agent(system_prompt=SYSTEM_PROMPT))
