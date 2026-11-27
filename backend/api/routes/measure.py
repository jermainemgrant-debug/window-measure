"""
POST /api/measure — the one Phase 1 endpoint. Accepts a photo + the points
the customer tapped, runs the CV pipeline, persists the job to Supabase, and
returns the spec-sheet-shaped result.

Upload handling is deliberately strict (file upload endpoints are a common
injection/DoS vector — this repo's pre-ship quality gate calls this out
explicitly):
  - content-type is checked against an allowlist, not trusted filenames/extensions
  - size is capped (MAX_UPLOAD_SIZE_MB) BEFORE the full body is buffered
  - the image is decoded with cv2.imdecode from bytes we control; a file that
    isn't actually a valid image (even with an image/* content-type header,
    which a client can lie about) fails decode and is rejected — cv2.imdecode
    never executes anything, it just returns None on invalid data, so a
    malformed image can't do more than fail cleanly here
  - customer_reference is length-capped by the Pydantic schema; no field
    from this request is ever used to build a filesystem path, SQL string,
    or shell command — the only place a user-controlled string reaches
    storage is as an opaque Supabase Storage object path we build ourselves
    (uuid-based, not user input)
"""

from __future__ import annotations

import json
import os
import secrets
import uuid
from datetime import datetime, timezone

import cv2
import numpy as np
from fastapi import APIRouter, File, Form, Header, HTTPException, Request, UploadFile

from api import supabase_client
from api.schemas import MeasureRequest, MeasureResponse
from api.rate_limit import RateLimitExceeded, enforce as enforce_rate_limit
from measurement import pipeline, marker_detect

router = APIRouter(prefix="/api", tags=["measure"])

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
MAX_IMAGE_WIDTH = 12000
MAX_IMAGE_HEIGHT = 12000
MAX_IMAGE_PIXELS = 50_000_000


def _max_upload_bytes() -> int:
    try:
        configured = float(os.getenv("MAX_UPLOAD_SIZE_MB", "15"))
    except ValueError as e:
        raise RuntimeError("MAX_UPLOAD_SIZE_MB must be numeric") from e
    if not 0 < configured <= 100:
        raise RuntimeError("MAX_UPLOAD_SIZE_MB must be greater than 0 and no more than 100")
    return int(configured * 1024 * 1024)


async def _read_and_validate_upload(photo: UploadFile) -> tuple[bytes, np.ndarray]:
    if photo.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail=f"unsupported content-type '{photo.content_type}' — send a JPEG, PNG, or WEBP photo")

    max_bytes = _max_upload_bytes()
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await photo.read(1024 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(status_code=413, detail=f"photo exceeds the {max_bytes // (1024*1024)}MB upload limit")
        chunks.append(chunk)
    content = b"".join(chunks)
    if not content:
        raise HTTPException(status_code=400, detail="empty upload")

    arr = np.frombuffer(content, dtype=np.uint8)
    image_bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image_bgr is None:
        raise HTTPException(status_code=400, detail="could not decode photo — file may be corrupt or not a real image")

    height, width = image_bgr.shape[:2]
    if width > MAX_IMAGE_WIDTH or height > MAX_IMAGE_HEIGHT or width * height > MAX_IMAGE_PIXELS:
        raise HTTPException(status_code=413, detail="photo dimensions exceed the supported limit")

    return content, image_bgr


def _points_to_px(p) -> np.ndarray:
    return np.array([p.x, p.y], dtype=np.float64)


def _validate_points(req: MeasureRequest, image_bgr: np.ndarray) -> None:
    height, width = image_bgr.shape[:2]
    points = req.corners if req.opening_type == "rectangle" else [
        req.bottom_left, req.bottom_right, req.left_springline, req.right_springline, req.apex,
        *(req.extra_arch_points or []),
    ]
    for point in points:
        if point is not None and not (0 <= point.x < width and 0 <= point.y < height):
            raise HTTPException(status_code=422, detail="all points must fall inside the uploaded photo")


@router.post("/measure", response_model=MeasureResponse)
async def measure(
    request: Request,
    photo: UploadFile = File(...),
    points: str = Form(..., description="JSON-encoded MeasureRequest fields other than the photo itself"),
):
    try:
        enforce_rate_limit(request.client.host if request.client else "unknown")
    except RateLimitExceeded as exc:
        raise HTTPException(status_code=429, detail="too many measurement requests; try again later") from exc
    try:
        payload = json.loads(points)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="`points` form field must be valid JSON")

    try:
        req = MeasureRequest.model_validate(payload)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"invalid points payload: {e}")

    original_bytes, image_bgr = await _read_and_validate_upload(photo)
    _validate_points(req, image_bgr)

    try:
        marker_size_mm = req.marker_size_mm or float(os.getenv("MARKER_SIZE_MM", marker_detect.DEFAULT_MARKER_SIZE_MM))
    except ValueError as e:
        raise HTTPException(status_code=500, detail="measurement configuration is invalid") from e
    if not 1 < marker_size_mm <= 1000:
        raise HTTPException(status_code=500, detail="measurement configuration is invalid")

    try:
        if req.opening_type == "rectangle":
            if not req.corners or len(req.corners) != 4:
                raise HTTPException(status_code=422, detail="rectangle jobs need `corners`: exactly 4 points (TL, TR, BR, BL)")
            corners_px = np.array([_points_to_px(p) for p in req.corners])
            result = pipeline.process_rectangle(image_bgr, corners_px, marker_size_mm=marker_size_mm)
        else:
            required = [req.bottom_left, req.bottom_right, req.left_springline, req.right_springline, req.apex]
            if any(p is None for p in required):
                raise HTTPException(
                    status_code=422,
                    detail="arch jobs need bottom_left, bottom_right, left_springline, right_springline, and apex",
                )
            extra = (
                np.array([_points_to_px(p) for p in req.extra_arch_points])
                if req.extra_arch_points else None
            )
            result = pipeline.process_arch(
                image_bgr,
                _points_to_px(req.bottom_left), _points_to_px(req.bottom_right),
                _points_to_px(req.left_springline), _points_to_px(req.right_springline),
                _points_to_px(req.apex), extra,
                marker_size_mm=marker_size_mm,
            )
    except pipeline.MarkerNotFoundError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except pipeline.InvalidPointsError as e:
        raise HTTPException(status_code=422, detail=str(e))

    ok, annotated_buf = cv2.imencode(".jpg", result.annotated_image_bgr, [cv2.IMWRITE_JPEG_QUALITY, 90])
    if not ok:
        raise HTTPException(status_code=500, detail="failed to encode annotated image")

    job_id = str(uuid.uuid4())
    access_token = secrets.token_urlsafe(32)
    date_prefix = datetime.now(timezone.utc).strftime("%Y/%m/%d")
    original_path = f"{date_prefix}/{job_id}/original.jpg"
    annotated_path = f"{date_prefix}/{job_id}/annotated.jpg"

    try:
        supabase_client.upload_photo(original_path, original_bytes, photo.content_type or "image/jpeg")
        supabase_client.upload_photo(annotated_path, annotated_buf.tobytes(), "image/jpeg")

        raw_points = payload.copy()
        raw_points.pop("customer_reference", None)  # kept as its own column, not duplicated in the audit blob

        record = {
            "id": job_id,
            "customer_reference": req.customer_reference,
            "opening_type": result.opening_type,
            "capture_path": result.capture_path,
            "dimensions_mm": result.dimensions_mm,
            "confidence_score": result.confidence_score,
            "confidence_band": result.confidence_band,
            "flagged_for_verification": result.flagged_for_verification,
            "flag_reasons": result.flag_reasons,
            "original_photo_path": original_path,
            "annotated_photo_path": annotated_path,
            "raw_tapped_points_px": raw_points,
            "marker_size_mm": marker_size_mm,
            "diagnostics": result.diagnostics,
            "access_token_hash": supabase_client.hash_access_token(access_token),
        }
        inserted = supabase_client.insert_job(record)
        annotated_url = supabase_client.get_signed_url(annotated_path)
        original_url = supabase_client.get_signed_url(original_path)
    except supabase_client.SupabaseNotConfiguredError as e:
        raise HTTPException(status_code=500, detail="measurement storage is temporarily unavailable") from e

    return MeasureResponse(
        job_id=job_id,
        created_at=inserted.get("created_at", datetime.now(timezone.utc).isoformat()),
        customer_reference=req.customer_reference,
        opening_type=result.opening_type,
        capture_path=result.capture_path,
        dimensions_mm=result.dimensions_mm,
        confidence_score=result.confidence_score,
        confidence_band=result.confidence_band,
        flagged_for_verification=result.flagged_for_verification,
        flag_reasons=result.flag_reasons,
        annotated_image_url=annotated_url,
        original_photo_url=original_url,
        marker_size_mm=marker_size_mm,
        access_token=access_token,
    )


@router.get("/jobs/{job_id}", response_model=MeasureResponse)
async def get_job(job_id: str, x_job_access_token: str | None = Header(default=None)):
    if not x_job_access_token:
        raise HTTPException(status_code=401, detail="job access token required")
    row = supabase_client.get_job(job_id, x_job_access_token)
    if row is None:
        raise HTTPException(status_code=404, detail="job not found")
    annotated_url = supabase_client.get_signed_url(row["annotated_photo_path"])
    original_url = supabase_client.get_signed_url(row["original_photo_path"])
    return MeasureResponse(
        job_id=row["id"],
        created_at=row["created_at"],
        customer_reference=row.get("customer_reference"),
        opening_type=row["opening_type"],
        capture_path=row["capture_path"],
        dimensions_mm=row["dimensions_mm"],
        confidence_score=row["confidence_score"],
        confidence_band=row["confidence_band"],
        flagged_for_verification=row["flagged_for_verification"],
        flag_reasons=row.get("flag_reasons") or [],
        annotated_image_url=annotated_url,
        original_photo_url=original_url,
        marker_size_mm=row["marker_size_mm"],
    )
