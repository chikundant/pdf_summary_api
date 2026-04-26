from datetime import datetime
from uuid import UUID

from app.schemas.base import BaseSchema


class DocumentResponse(BaseSchema):
    id: UUID
    filename: str
    summary: str
    created_at: datetime
