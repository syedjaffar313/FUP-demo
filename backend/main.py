# ============================================================
# FastAPI Application — FUP Backend
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from config import get_settings
from routes import prompts, signals, chat
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="FUP — Frequently Used Prompts API",
    description="Backend for AI-powered FAQ replacement. Ranking, signals, Azure OpenAI chat.",
    version="1.0.0",
)

# ── CORS ──
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── API Routes ──
app.include_router(prompts.router)
app.include_router(signals.router)
app.include_router(chat.router)


# ── Health check ──
@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "FUP Backend"}


# ── Serve frontend (optional — for all-in-one deployment) ──
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
    logger.info(f"Serving frontend from {frontend_path}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
