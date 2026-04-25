import re
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf
import pymupdf4llm

from app.core.settings import settings


class PDFValidationError(ValueError):
    pass


@dataclass
class ParsedPDF:
    pages_md: list[str]
    image_paths: list[str] = field(default_factory=list)


class PDFParser:
    """Parses a PDF into per-page Markdown plus paths of extracted images.

    `pymupdf4llm.to_markdown` already handles tables and runs OCR automatically
    on image-only pages; we use `pymupdf` directly only to peek at page count
    before paying the parse cost.
    """

    _IMAGE_REF_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")

    def __init__(
        self,
        max_upload_mb: int = settings.MAX_UPLOAD_MB,
        max_pages: int = settings.MAX_PAGES,
        min_image_bytes: int = settings.MIN_IMAGE_BYTES,
    ) -> None:
        self.max_upload_mb = max_upload_mb
        self.max_pages = max_pages
        self.min_image_bytes = min_image_bytes

    def parse(self, file_bytes: bytes, work_dir: str | Path) -> ParsedPDF:
        self._validate_size(file_bytes)

        work_dir = Path(work_dir)
        work_dir.mkdir(parents=True, exist_ok=True)

        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
        try:
            self._validate_pages(doc.page_count)
            pages = pymupdf4llm.to_markdown(
                doc,
                page_chunks=True,
                write_images=True,
                image_path=str(work_dir),
                image_format="png",
            )
        finally:
            doc.close()

        pages_md, image_paths = self._extract(pages)
        return ParsedPDF(pages_md=pages_md, image_paths=image_paths)

    def _validate_size(self, file_bytes: bytes) -> None:
        max_bytes = self.max_upload_mb * 1024 * 1024
        if len(file_bytes) > max_bytes:
            raise PDFValidationError(f"PDF exceeds max size of {self.max_upload_mb} MB")

    def _validate_pages(self, page_count: int) -> None:
        if page_count > self.max_pages:
            raise PDFValidationError(f"PDF exceeds max page count of {self.max_pages}")

    def _extract(self, pages: list[dict]) -> tuple[list[str], list[str]]:
        pages_md = [p["text"] for p in pages]
        seen: set[str] = set()
        image_paths: list[str] = []
        for text in pages_md:
            for path in self._IMAGE_REF_RE.findall(text):
                if path in seen:
                    continue
                seen.add(path)
                if Path(path).stat().st_size >= self.min_image_bytes:
                    image_paths.append(path)
        return pages_md, image_paths


def get_pdf_parser() -> PDFParser:
    return PDFParser()
