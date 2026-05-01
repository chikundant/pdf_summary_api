import asyncio
import hashlib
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
from langchain.embeddings import Embeddings
from app.core.llm import get_embedding_model
from app.db.pinecone import pinecone_index

DECORATIVE_MARKER = "decorative image"


class DocumentService:
    def __init__(
        self,
        parser: PDFParser | None = get_pdf_parser(),
        image_describer: ImageDescriber | None = get_image_describer(),
        summarizer_graph: SummarizerGraph | None = get_summarizer_graph(),
        tmp_root: Path | str = "tmp",
        embedding_model: Embeddings | None = get_embedding_model(),
    ) -> None:
        self.parser = parser
        self.image_describer = image_describer
        self.summarizer_graph = summarizer_graph
        self.tmp_root = Path(tmp_root)
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_CHAR_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )
        self._embedding_model = embedding_model

    async def process_pdf(
        self, session: AsyncSession, file_bytes: bytes, filename: str
    ) -> Document:
        work_dir = self.tmp_root / str(uuid.uuid4())
        try:
            parsed = await asyncio.to_thread(self.parser.parse, file_bytes, work_dir)
            book_id = hashlib.sha256(file_bytes).hexdigest()
            descriptions = await self.image_describer.describe(parsed.image_paths)
            text = self._splice_descriptions(parsed.pages_md, descriptions)
            chunks = self.splitter.split_text(text)
            asyncio.create_task(self._ingest_book(book_id, chunks))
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

    async def _ingest_book(self, book_id: str, chunks: list[str]) -> None:
        async with pinecone_index() as index:
            stats = await index.describe_index_stats()
            if settings.pinecone.NAMESPACE in stats.get("namespaces", {}):
                await index.delete(
                    filter={"book_id": book_id}, namespace=settings.pinecone.NAMESPACE
                )
            embeddings = await self._embedding_model.aembed_documents(chunks)
            vectors = [
                {
                    "id": f"{book_id}:{i}",
                    "values": embedding,
                    "metadata": {"book_id": book_id, "chunk_index": i, "text": chunk},
                }
                for i, (chunk, embedding) in enumerate(zip(chunks, embeddings))
            ]
            await index.upsert(vectors=vectors, namespace=settings.pinecone.NAMESPACE)


def get_document_service() -> DocumentService:
    return DocumentService()
