"""Pydantic request/response models for the measure endpoint."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class Point(BaseModel):
    x: float
    y: float


class MeasureRequest(BaseModel):
    """
    Sent as a JSON string in the `points` form field alongside the `photo`
    file upload (multipart/form-data) — see api/routes/measure.py.
    """
    opening_type: Literal["rectangle", "arch"]
    customer_reference: Optional[str] = Field(default=None, max_length=200)
    marker_size_mm: Optional[float] = None

    # Rectangle: exactly 4 points, tapped order TL, TR, BR, BL.
    corners: Optional[list[Point]] = None

    # Arch: named points.
    bottom_left: Optional[Point] = None
    bottom_right: Optional[Point] = None
    left_springline: Optional[Point] = None
    right_springline: Optional[Point] = None
    apex: Optional[Point] = None
    extra_arch_points: Optional[list[Point]] = None

    @field_validator("corners")
    @classmethod
    def _validate_corners(cls, v, info):
        if info.data.get("opening_type") == "rectangle" and v is not None and len(v) != 4:
            raise ValueError("rectangle jobs need exactly 4 corner points (TL, TR, BR, BL)")
        return v


class DimensionsRectangle(BaseModel):
    width_mm: float
    height_mm: float


class MeasureResponse(BaseModel):
    job_id: str
    created_at: str
    customer_reference: Optional[str]
    opening_type: Literal["rectangle", "arch"]
    capture_path: str
    dimensions_mm: dict
    confidence_score: int
    confidence_band: Literal["high", "medium", "low"]
    flagged_for_verification: bool
    flag_reasons: list[str]
    annotated_image_url: Optional[str]
    original_photo_url: Optional[str]
    marker_size_mm: float
