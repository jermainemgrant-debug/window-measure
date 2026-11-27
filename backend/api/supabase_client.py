"""
Thin Supabase wrapper: Storage (photo uploads) + Postgres (job records).

HONEST STATUS: written against the documented supabase-py v2 API and
import/syntax-verified in this environment, but NOT exercised against a live
Supabase project — this build session didn't have Supabase MCP execution
access (only local file/shell tools). Before this goes live:
  1. Apply db/schema.sql to the real project.
  2. Create the Storage bucket named by SUPABASE_STORAGE_BUCKET (private,
     not public — see schema.sql's RLS note).
  3. Run backend/tests/test_supabase_smoke.py (or equivalent) against real
     credentials to confirm upload + insert + signed-url round-trip.
"""

from __future__ import annotations

import os
import hashlib
from functools import lru_cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from supabase import Client


class SupabaseNotConfiguredError(Exception):
    """SUPABASE_URL / SUPABASE_SERVICE_KEY missing from the environment."""


@lru_cache(maxsize=1)
def get_client() -> "Client":
    # Imported lazily so deployments that intentionally omit the supabase
    # package (see root requirements.txt for Vercel) can still import this
    # module and serve requests — they only fail at the point storage is
    # actually used, with SupabaseNotConfiguredError below.
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_KEY")
    if not url or not key:
        raise SupabaseNotConfiguredError(
            "SUPABASE_URL and SUPABASE_SERVICE_KEY must be set (see .env.example) — "
            "the service-role key is required server-side; never ship it to web/."
        )

    try:
        from supabase import create_client
    except ImportError as e:
        raise SupabaseNotConfiguredError(
            "the 'supabase' package is not installed in this deployment — "
            "add it to the deployed requirements"
        ) from e
    return create_client(url, key)


def _bucket_name() -> str:
    return os.getenv("SUPABASE_STORAGE_BUCKET", "window-measure-photos")


def upload_photo(path: str, content: bytes, content_type: str) -> str:
    """
    Uploads bytes to the configured bucket at `path`. Returns the storage
    path (not a public URL — see get_signed_url for that).
    """
    client = get_client()
    client.storage.from_(_bucket_name()).upload(
        path=path,
        file=content,
        file_options={"content-type": content_type, "upsert": "true"},
    )
    return path


def get_signed_url(path: str, expires_in_seconds: int = 3600) -> str:
    client = get_client()
    result = client.storage.from_(_bucket_name()).create_signed_url(path, expires_in_seconds)
    return result["signedURL"] if "signedURL" in result else result.get("signed_url", "")


def insert_job(record: dict) -> dict:
    """Inserts a job row and returns the inserted row (including generated id/created_at)."""
    client = get_client()
    response = client.table("jobs").insert(record).execute()
    if not response.data:
        raise RuntimeError("Supabase insert into 'jobs' returned no data — check schema.sql was applied")
    return response.data[0]


def hash_access_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_job(job_id: str, access_token: str) -> dict | None:
    client = get_client()
    response = (
        client.table("jobs")
        .select("*")
        .eq("id", job_id)
        .eq("access_token_hash", hash_access_token(access_token))
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None
