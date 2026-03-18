# ============================================================
# /api/admin — Admin authentication (server-side)
# ============================================================

from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from config import get_settings
import hashlib
import secrets
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["Admin"])


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1, max_length=200)


# In-memory session tokens (adequate for single-instance demo)
_active_tokens: set[str] = set()


@router.post("/verify")
async def admin_verify(body: LoginRequest):
    """
    Verify admin credentials server-side.
    Returns a session token for subsequent admin API calls.
    """
    settings = get_settings()

    if not settings.admin_password:
        raise HTTPException(status_code=503, detail="Admin login not configured")

    if body.username == settings.admin_username and body.password == settings.admin_password:
        token = secrets.token_urlsafe(32)
        _active_tokens.add(token)
        logger.info("Admin login successful")
        return {"token": token, "status": "authenticated"}

    logger.warning(f"Failed admin login attempt for user: {body.username}")
    raise HTTPException(status_code=401, detail="Invalid credentials")


async def require_admin(x_admin_key: str = Header(None)):
    """
    Dependency that protects admin-only endpoints.
    Accepts either the static API key or a session token from /verify.
    """
    settings = get_settings()
    if not x_admin_key:
        raise HTTPException(status_code=401, detail="Admin authentication required")

    # Check against static API key OR session token
    if x_admin_key == settings.admin_api_key and settings.admin_api_key:
        return True
    if x_admin_key in _active_tokens:
        return True

    raise HTTPException(status_code=403, detail="Invalid admin key")
