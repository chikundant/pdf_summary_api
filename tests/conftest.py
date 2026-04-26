from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.settings import settings
from app.db.connections import provide_async_db_pool
from app.routers.rest.documents import router
from app.services.document_service import DocumentService, get_document_service

CV_PDF = Path(__file__).parent / "data" / "dmytro_chikunda_CV.pdf"


@asynccontextmanager
async def _lifespan(app: FastAPI):
    app.state.db_pool = await provide_async_db_pool(settings.db)
    try:
        yield
    finally:
        await app.state.db_pool.dispose()


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    tmp_root = tmp_path_factory.mktemp("doc_service")
    app = FastAPI(lifespan=_lifespan)
    app.include_router(router, prefix="/api")
    app.dependency_overrides[get_document_service] = lambda: DocumentService(
        tmp_root=tmp_root
    )
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def uploaded(client):
    with CV_PDF.open("rb") as f:
        response = client.post(
            "/api/upload",
            files={"file": ("dmytro_chikunda_CV.pdf", f, "application/pdf")},
        )
    assert response.status_code == 200, response.text
    return response.json()
