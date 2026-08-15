"""
window-measure FastAPI application (Phase 1: marker-based capture).

Startup:
  uvicorn api.main:app --host 0.0.0.0 --port 8000

Or via Docker (see Dockerfile).
"""

from __future__ import annotations

import os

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

from api.routes import measure

app = FastAPI(title="window-measure", version="0.1.0")

_origins = [o.strip() for o in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins or ["*"],  # tighten via CORS_ALLOWED_ORIGINS before going live
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(measure.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
