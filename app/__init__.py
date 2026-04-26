from contextlib import asynccontextmanager

import gradio as gr
from fastapi import FastAPI

from app.core.settings import settings
from app.db.connections import provide_async_db_pool
from app.models.document import Base
from app.routers.rest import provide_api_v1_router
from app.ui.gradio_app import CSS, THEME, build_blocks


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db_pool = await provide_async_db_pool(settings.db)
    if settings.ENVIRONMENT == "local":
        async with app.state.db_pool.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    yield
    await app.state.db_pool.dispose()


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)
    app.include_router(provide_api_v1_router(), prefix="/api")
    gr.mount_gradio_app(
        app,
        build_blocks(),
        path="/",
        max_file_size="50mb",
        theme=THEME,
        css=CSS,
    )
    return app
