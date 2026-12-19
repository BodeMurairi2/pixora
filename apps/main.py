"""entry point"""
import uvicorn
from fastapi import FastAPI
from apps.config.settings import get_settings
from apps.starter import lifespan


app = FastAPI(
    title="Pixora AI",
    description="Pixora is an online images gallery management app",
    summary="Pixora AI",
    version="0.0.1",
    docs_url=get_settings().DOC_PATH,
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)


if __name__ == "__main__":
    uvicorn.run(
        app="apps.main:app",
        port=8000,
        reload=True
    )
