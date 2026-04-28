from functools import lru_cache
import os

from pinecone import Pinecone, ServerlessSpec
from pinecone.db_data import IndexAsyncio

from app.core.settings import settings



@lru_cache
def provide_pinecone_client() -> Pinecone:
    pinecone_client = Pinecone(api_key=settings.pinecone.API_KEY)
    return pinecone_client


@lru_cache
def pinecone_index() -> IndexAsyncio:
    pinecone_client = provide_pinecone_client()
    existing_indexes = [i.name for i in pinecone_client.list_indexes()]
    if settings.pinecone.INDEX_NAME not in existing_indexes:
        pinecone_client.create_index(settings.pinecone.INDEX_NAME, dimension=settings.pinecone.OPEN_AI_EMBEDDING_DIMENSION, metric="cosine", spec=ServerlessSpec(cloud="aws", region="us-east-1"))

    index = pinecone_client.IndexAsyncio(settings.pinecone.INDEX_NAME)
    
    return index