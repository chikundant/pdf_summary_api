"""
In the production environment I would split it into separate modules and used Repository pattern
But for one table and 2-3h task it is overkill
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, Text, func, select
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    filename: Mapped[str] = mapped_column(String(512), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


async def save_document(
    session: AsyncSession, *, filename: str, summary: str
) -> Document:
    document = Document(filename=filename, summary=summary)
    session.add(document)
    await session.commit()
    await session.refresh(document)
    return document


async def last_n_documents(session: AsyncSession, n: int = 5) -> list[Document]:
    stmt = select(Document).order_by(Document.created_at.desc()).limit(n)
    result = await session.execute(stmt)
    return list(result.scalars().all())
