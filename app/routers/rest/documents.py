from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.connections import get_session
from app.models.document import last_n_documents
from app.schemas.document import DocumentResponse
from app.services.document_service import DocumentService, get_document_service
from app.services.pdf_parser import PDFValidationError

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse)
async def upload(
    file: UploadFile,
    session: AsyncSession = Depends(get_session),
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    if file.content_type not in ("application/pdf", "application/x-pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Not supported file format"
        )
    try:
        document = await service.process_pdf(
            session, await file.read(), file.filename or "uploaded.pdf"
        )
    except PDFValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    return DocumentResponse.model_validate(document)


@router.get("/history", response_model=list[DocumentResponse])
async def history(
    session: AsyncSession = Depends(get_session),
) -> list[DocumentResponse]:
    documents = await last_n_documents(session, n=5)
    return [DocumentResponse.model_validate(d) for d in documents]
