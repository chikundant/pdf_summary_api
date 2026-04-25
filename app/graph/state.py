import operator
from typing import Annotated, TypedDict


class SummaryState(TypedDict):
    """Input state for a single map step — one chunk of source text."""

    content: str


class OverallState(TypedDict):
    """Top-level graph state for map-reduce summarization."""

    contents: list[str]
    summaries: Annotated[list[str], operator.add]
    final_summary: str
