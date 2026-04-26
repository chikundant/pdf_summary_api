import asyncio
import json
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any, AsyncGenerator

from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from starlette.requests import HTTPConnection

from app.core.settings import DBSettings


class AsyncDBPoolProvisionError(Exception):
    pass


def _db_json(obj: Any) -> str:
    if isinstance(obj, datetime):
        return f"{obj.isoformat()}Z"
    return obj


async def provide_async_db_pool(
    settings: DBSettings, max_retries: int = 3, retry_interval: int = 2
) -> AsyncEngine:
    for attempt in range(max_retries + 1):
        try:
            pool = create_async_engine(
                settings.ASYNC_DSN,
                echo=settings.ECHO,
                pool_size=settings.POOL_SIZE,
                max_overflow=settings.POOL_OVERFLOW,
                pool_recycle=settings.POOL_RECYCLE,
                json_serializer=lambda obj: json.dumps(obj, default=_db_json),
            )
            async with pool.begin() as conn:
                await conn.execute(text("SELECT 1;"))

            return pool
        except Exception as exc:
            if attempt < max_retries:
                await asyncio.sleep(retry_interval)
            else:
                raise AsyncDBPoolProvisionError("failed to connect to db") from exc


@asynccontextmanager
async def session_scope(pool: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSession(pool, expire_on_commit=False) as session:
        yield session


def _get_db_pool(request: HTTPConnection) -> AsyncEngine:
    return request.app.state.db_pool


async def get_session(
    pool: AsyncEngine = Depends(_get_db_pool),
) -> AsyncGenerator[AsyncSession, None]:
    async with session_scope(pool) as session:
        yield session
