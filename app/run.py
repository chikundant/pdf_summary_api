import uvicorn

from app import create_app, settings

app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        app="app.run:app",
        workers=settings.NUMBER_OF_WORKERS,
        host=settings.SERVICE_HOST,
        port=settings.SERVICE_PORT,
        reload=settings.RELOAD,
    )
