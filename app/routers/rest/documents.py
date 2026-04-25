from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from app.services.pdf_parser import PDFParser, PDFValidationError, get_pdf_parser

router = APIRouter()


@router.post(path="/parse")
async def parse_pdf(
    file: UploadFile,
    parser: PDFParser = Depends(get_pdf_parser),
):
    work_dir = f"tmp/{uuid4()}"
    try:
        parsed = parser.parse(await file.read(), work_dir)
    except PDFValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "filename": file.filename,
        "work_dir": work_dir,
        "page_count": len(parsed.pages_md),
        "image_paths": parsed.image_paths,
        "pages_md": parsed.pages_md,
    }
