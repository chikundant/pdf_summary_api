from typing import Literal

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command, Send

from app.core.llm import get_openai_chat_model
from app.graph.state import OverallState, SummaryState

MAP_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", "You write concise, faithful summaries of document chunks."),
        (
            "human",
            "Summarize the following content in 2-4 sentences, preserving key facts, "
            "figures, and named entities. Do not add information that is not present.\n\n"
            "{content}",
        ),
    ]
)

REDUCE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You consolidate partial summaries of one document into a single coherent summary.",
        ),
        (
            "human",
            "Combine the following partial summaries into a single coherent summary of "
            "the whole document. Preserve key facts and structure, avoid repetition, and "
            "do not add information that is not present.\n\n{summaries}",
        ),
    ]
)


class SummarizerGraph:
    def __init__(self, llm: BaseChatModel | None = None) -> None:
        self.llm = llm or get_openai_chat_model()
        self._graph: CompiledStateGraph = self._build()

    def _build(self) -> CompiledStateGraph:
        builder = StateGraph(OverallState)
        builder.add_node("map_summaries", self._map_summaries)
        builder.add_node("generate_summary", self._generate_summary)
        builder.add_node("generate_final_summary", self._generate_final_summary)

        builder.add_edge(START, "map_summaries")
        builder.add_edge("generate_summary", "generate_final_summary")
        builder.add_edge("generate_final_summary", END)
        return builder.compile()

    @staticmethod
    def _map_summaries(state: OverallState) -> Command[Literal["generate_summary"]]:
        return Command(
            goto=[Send("generate_summary", {"content": c}) for c in state["contents"]]
        )

    async def _generate_summary(self, state: SummaryState) -> dict:
        return {"summaries": [await self._invoke(MAP_PROMPT, content=state["content"])]}

    async def _generate_final_summary(self, state: OverallState) -> dict:
        joined = "\n\n".join(f"- {s}" for s in state["summaries"])
        return {"final_summary": await self._invoke(REDUCE_PROMPT, summaries=joined)}

    async def _invoke(self, prompt: ChatPromptTemplate, **kwargs: str) -> str:
        response = await self.llm.ainvoke(prompt.format_messages(**kwargs))
        return str(response.content).strip()

    async def summarize(self, contents: list[str]) -> str:
        result = await self._graph.ainvoke(
            {"contents": contents},
            config={"max_concurrency": 10},
        )
        return result["final_summary"]


def get_summarizer_graph() -> SummarizerGraph:
    return SummarizerGraph()
