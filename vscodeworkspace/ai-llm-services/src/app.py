import logging
import os

from fastapi import FastAPI

from controllers.llm_inference_controller import router as llm_router

logger = logging.getLogger(__name__)

app = FastAPI(title="AI Services", version="1.0.0")
app.include_router(llm_router)

logger.info(
    "FastAPI app initialised | OPENAI_API_KEY configured=%s | GEMINI_API_KEY configured=%s",
    bool(os.getenv("OPENAI_API_KEY")), bool(os.getenv("GEMINI_API_KEY")),
)


@app.get("/health")
def health():
    logger.info("/health endpoint called")
    return {"status": "ok"}
