# ============================================================
# FastAPI Application — FUP Backend
# ============================================================

# Fix corporate DNS that resolves Azure AD to internal IPs
import dns_fix
dns_fix.check_and_apply()

from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, RedirectResponse
from slowapi.errors import RateLimitExceeded
from config import get_settings
from routes import prompts, signals, chat, admin
from routes.admin import require_admin
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(
    title="FUP — Frequently Used Prompts API",
    description="Backend for AI-powered FAQ replacement. Ranking, signals, Azure OpenAI chat.",
    version="1.0.0",
    docs_url="/api/docs" if settings.app_env == "development" else None,
    redoc_url=None,
)

# ── Security headers middleware ──
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if settings.app_env != "development":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

# ── Global exception handler (hide internals in production) ──
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    if settings.app_env == "development":
        return JSONResponse(status_code=500, content={"detail": str(exc)})
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Admin-Key"],
)

# ── Rate limit error handler ──
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(status_code=429, content={"detail": "Too many requests. Please try again later."})

# ── API Routes ──
app.include_router(prompts.router)
app.include_router(signals.router)
app.include_router(chat.router)
app.include_router(admin.router)


# ── Pre-warm DB connection on startup ──
@app.on_event("startup")
async def startup_event():
    """Initialize DB connection and warm cache before first request.
    Do NOT let startup fail even if Cosmos is unreachable — the app should
    still start and serve health checks / static files."""
    try:
        from services.db_service import get_db
        db = get_db()
        count = len(db.get_all_prompts())
        logger.info(f"Startup: DB connected, {count} prompts cached and ready")
    except Exception as e:
        logger.error(f"Startup DB warm-up failed (app continues): {e}", exc_info=True)


# ── Health check ──
@app.get("/api/health")
async def health():
    result = {"status": "ok", "service": "FUP Backend"}
    try:
        from services.db_service import get_db
        db = get_db()
        count = len(db.get_all_prompts())
        result["database"] = "connected"
        result["prompts"] = count
    except Exception as e:
        result["status"] = "degraded"
        result["database"] = "error"
        result["db_error"] = str(e)
        logger.warning(f"Health check: DB unreachable — {e}")
    return result


# ── Debug / diagnostic endpoint (admin-only) ──
@app.get("/api/debug/db")
async def debug_db(_=Depends(require_admin)):
    """Returns Cosmos DB connection status and prompt count for debugging. Admin-only."""
    result = {"cosmos_database": settings.cosmos_database}
    try:
        from services.db_service import get_db
        db = get_db()
        items = db.get_all_prompts()
        result["status"] = "connected"
        result["prompt_count"] = len(items)
    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)
    return result


# ── Serve frontend (optional — for all-in-one deployment) ──
# In local dev: frontend is ../frontend (sibling dir). In flat deploy: same dir.
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if not os.path.isdir(frontend_path):
    frontend_path = os.path.dirname(__file__) or "."
if os.path.isdir(frontend_path):
    # Redirect root to the FUP page (the backend-connected page)
    @app.get("/", include_in_schema=False)
    async def root_redirect():
        return RedirectResponse(url="/fup.html")

    app.mount("/static", StaticFiles(directory=frontend_path, html=True), name="frontend")
    # Also mount at root but after the redirect route
    app.mount("/", StaticFiles(directory=frontend_path), name="frontend-assets")
    logger.info(f"Serving frontend from {frontend_path}")


if __name__ == "__main__":
    import uvicorn
    host = "0.0.0.0" if settings.app_env == "production" else "127.0.0.1"
    uvicorn.run("main:app", host=host, port=8000, reload=(settings.app_env == "development"))
