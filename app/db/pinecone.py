from contextlib import asynccontextmanager
from functools import lru_cache
from typing import AsyncGenerator, AsyncIterator

from pinecone import Pinecone, ServerlessSpec
from pinecone.db_data import IndexAsyncio

from app.core.settings import settings


@lru_cache
def provide_pinecone_client() -> Pinecone:
    if settings.ENVIRONMENT == "local":
        return Pinecone(api_key="pclocal", host=settings.pinecone.HOST)
    return Pinecone(api_key=settings.pinecone.API_KEY)


@lru_cache
def pinecone_index_host() -> str:
    pc = provide_pinecone_client()
    name = settings.pinecone.INDEX_NAME
    if pc.has_index(name):
        host = pc.describe_index(name).host
    else:
        host = pc.create_index(
            name,
            dimension=settings.pinecone.DIMENTIONS,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
            deletion_protection=(
                "enabled"
                if settings.ENVIRONMENT in ("staging", "production")
                else "disabled"
            ),
        ).host
    if settings.ENVIRONMENT == "local" and "://" not in host:
        host = f"http://{host}"
    return host


@asynccontextmanager
async def pinecone_index() -> AsyncIterator[IndexAsyncio]:
    pc = provide_pinecone_client()
    async with pc.IndexAsyncio(host=pinecone_index_host()) as index:
        yield index


async def get_pinecone_index() -> AsyncGenerator[IndexAsyncio, None]:
    async with pinecone_index() as index:
        yield index
