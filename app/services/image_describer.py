import asyncio
import base64
from pathlib import Path

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from app.core.llm import get_openai_chat_model

VISION_PROMPT = (
    "Describe this figure in 2-3 sentences. Focus on what it shows "
    "(chart type, key trend, labels, or subject) — not visual style. "
    "If it is purely decorative, reply 'decorative image'."
)


class ImageDescriber:
    """Describes embedded PDF figures via a vision-capable chat model.

    Fan-out across images uses `asyncio.gather` rather than a LangGraph
    subgraph
    """

    def __init__(
        self,
        llm: BaseChatModel | None = None,
        prompt: str = VISION_PROMPT,
    ) -> None:
        self.llm = llm or get_openai_chat_model()
        self.prompt = prompt

    async def describe(self, paths: list[str]) -> dict[str, str]:
        if not paths:
            return {}
        results = await asyncio.gather(*(self._describe_one(p) for p in paths))
        return dict(results)

    async def _describe_one(self, path: str) -> tuple[str, str]:
        message = HumanMessage(
            content=[
                {"type": "text", "text": self.prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": self._encode_image(path)},
                },
            ]
        )
        response = await self.llm.ainvoke([message])
        return path, str(response.content).strip()

    @staticmethod
    def _encode_image(path: str) -> str:
        # Inline the local PNG as a base64 data URI — the vision API needs a URL or data URI, and these files live in tmp/.
        b64 = base64.b64encode(Path(path).read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"


def get_image_describer() -> ImageDescriber:
    return ImageDescriber()
