import asyncio
import re
import shutil
import uuid
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.settings import settings
from app.graph.summarizer import SummarizerGraph, get_summarizer_graph
from app.models.document import Document, save_document
from app.services.image_describer import ImageDescriber, get_image_describer
from app.services.pdf_parser import IMAGE_REF_RE, PDFParser, get_pdf_parser

DECORATIVE_MARKER = "decorative image"
CHUNK_OVERLAP = 200


class DocumentService:
    def __init__(
        self,
        parser: PDFParser,
        image_describer: ImageDescriber,
        summarizer_graph: SummarizerGraph,
        tmp_root: Path | str = "tmp",
        chunk_char_size: int = settings.CHUNK_CHAR_SIZE,
    ) -> None:
        self.parser = parser
        self.image_describer = image_describer
        self.summarizer_graph = summarizer_graph
        self.tmp_root = Path(tmp_root)
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_char_size,
            chunk_overlap=CHUNK_OVERLAP,
        )

    async def process_pdf(
        self, session: AsyncSession, file_bytes: bytes, filename: str
    ) -> Document:
        work_dir = self.tmp_root / str(uuid.uuid4())
        try:
            parsed = await asyncio.to_thread(self.parser.parse, file_bytes, work_dir)
            descriptions = await self.image_describer.describe(parsed.image_paths)
            text = self._splice_descriptions(parsed.pages_md, descriptions)
            chunks = self.splitter.split_text(text)
            summary = await self.summarizer_graph.summarize(chunks)
            return await save_document(session, filename=filename, summary=summary)
        finally:
            await asyncio.to_thread(shutil.rmtree, work_dir, ignore_errors=True)

    @staticmethod
    def _splice_descriptions(pages_md: list[str], descriptions: dict[str, str]) -> str:
        def replace(match: re.Match[str]) -> str:
            desc = descriptions.get(match.group(1))
            if not desc or DECORATIVE_MARKER in desc.lower():
                return ""
            return f"[Figure: {desc}]"

        return "\n\n".join(IMAGE_REF_RE.sub(replace, page) for page in pages_md)


def get_document_service() -> DocumentService:
    return DocumentService(
        parser=get_pdf_parser(),
        image_describer=get_image_describer(),
        summarizer_graph=get_summarizer_graph(),
    )
