import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from controllers.document_controller import router as doc_router
from db.connection import engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "AI Document Services starting | DB configured=%s | OPENAI_API_KEY configured=%s",
        bool(os.getenv("DATABASE_URL")),
        bool(os.getenv("OPENAI_API_KEY")),
    )
    yield
    logger.info("AI Document Services shutting down")
    await engine.dispose()


app = FastAPI(
    title="AI Document Services",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(doc_router)


@app.get("/health")
def health():
    return {"status": "ok"}
