"""
window-measure FastAPI application (Phase 1: marker-based capture).

Startup:
  uvicorn api.main:app --host 0.0.0.0 --port 8000

Or via Docker (see Dockerfile).
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Must run before any module reads os.getenv for Supabase config (api.routes.measure
# imports api.supabase_client at import time). requirements.txt lists python-dotenv
# but nothing was actually calling load_dotenv() — .env would silently not be picked
# up even with correct values in it. override=False: real environment variables
# (e.g. set by a deploy platform) still win over .env, which is only a local-dev
# convenience.
load_dotenv(override=False)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.routes import calculate, measure

app = FastAPI(title="window-measure", version="0.1.0")

_origins = [o.strip() for o in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(measure.router)
app.include_router(calculate.router)


@app.get("/health")
async def health():
    return {"status": "ok"}


# Serve the web/ capture UI when it is present, so a single-container deploy
# (Dockerfile/docker-compose.yml) is self-contained. WEB_DIR overrides the
# default repo-relative location inside the image. Vercel keeps serving web/
# as a separate static build (vercel.json), so this is a no-op there only if
# web/ isn't shipped alongside the function.
_web_dir = Path(os.getenv("WEB_DIR", Path(__file__).resolve().parents[2] / "web"))
if _web_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(_web_dir), html=True), name="web")
