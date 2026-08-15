"""
Ties marker_detect -> rectify -> arch_fit -> confidence -> annotate into the
two job types the API exposes: rectangle and arch. Kept separate from the
FastAPI route so it can be unit-tested without spinning up the app (and is —
see backend/tests/test_pipeline_e2e.py, which exercises this exact chain,
just calling the individual modules directly rather than through here).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import cv2
import numpy as np

# Explicit, separate absolute imports rather than one combined
# `from . import marker_detect, rectify, ...` -- Vercel's Python function
# bundler traces imports statically to decide which files to include in the
# deployed Lambda, and a combined relative multi-import silently dropped
# `confidence` from the bundle (real, observed 2026-07-26: ImportError at
# runtime in production despite the file being present in the upload).
# Splitting into one absolute import per line fixed it there; kept this way
# locally too so the source that's tested is the source that's deployed.
from measurement import marker_detect
from measurement import rectify
from measurement import arch_fit
from measurement import confidence
from measurement import annotate


class MarkerNotFoundError(Exception):
    """No usable reference marker detected in the uploaded photo."""


class InvalidPointsError(Exception):
    """Tapped points are malformed, out of image bounds, or geometrically invalid."""


@dataclass
class MeasurementResult:
    opening_type: Literal["rectangle", "arch"]
    capture_path: str  # "marker_only" for Phase 1 (diagnostic field per plan's output format)
    dimensions_mm: dict
    confidence_score: int
    confidence_band: str
    flagged_for_verification: bool
    flag_reasons: list[str]
    diagnostics: dict
    annotated_image_bgr: np.ndarray
    marker_size_mm: float


def _validate_points_in_bounds(points_px: np.ndarray, image_shape: tuple[int, int]):
    h, w = image_shape[:2]
    pts = np.asarray(points_px, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[1] != 2:
        raise InvalidPointsError("tapped points must be an array of [x, y] pixel pairs")
    if np.any(pts[:, 0] < 0) or np.any(pts[:, 0] > w) or np.any(pts[:, 1] < 0) or np.any(pts[:, 1] > h):
        raise InvalidPointsError("one or more tapped points fall outside the photo's bounds")
    if not np.all(np.isfinite(pts)):
        raise InvalidPointsError("tapped points contain non-finite values")


def _detect_and_calibrate(image_bgr: np.ndarray, marker_size_mm: float):
    corners, ids, _rejected = marker_detect.detect_markers(image_bgr)
    det = marker_detect.select_reference_marker(corners, ids)
    if det is None:
        raise MarkerNotFoundError(
            "no reference marker detected in the photo — make sure the printed marker card is fully visible, "
            "well-lit, and not blurry, then retake"
        )
    H = rectify.build_homography(det.corners_px, marker_size_mm)
    return det, H


def _shared_confidence_inputs(image_bgr, det, H, marker_size_mm, all_tapped_points_mm):
    blur_score = confidence.image_blur_score(image_bgr)
    angle = rectify.estimate_off_perpendicular_angle_deg(det.corners_px, marker_size_mm, image_bgr.shape)
    max_dist = float(np.max(np.linalg.norm(np.asarray(all_tapped_points_mm), axis=1))) if len(all_tapped_points_mm) else 0.0
    return dict(
        squareness_error=det.squareness_error,
        off_perpendicular_deg=angle,
        blur_score=blur_score,
        marker_side_px=float(np.mean(det.side_lengths_px)),
        image_width_px=image_bgr.shape[1],
        max_point_distance_from_marker_mm=max_dist,
        marker_size_mm=marker_size_mm,
    )


def process_rectangle(
    image_bgr: np.ndarray,
    corners_px: np.ndarray,  # (4,2) in order TL, TR, BR, BL, as tapped by the customer
    marker_size_mm: float = marker_detect.DEFAULT_MARKER_SIZE_MM,
) -> MeasurementResult:
    _validate_points_in_bounds(corners_px, image_bgr.shape)
    det, H = _detect_and_calibrate(image_bgr, marker_size_mm)

    corners_mm = rectify.pixels_to_mm(H, corners_px)
    width_mm = float((np.linalg.norm(corners_mm[1] - corners_mm[0]) + np.linalg.norm(corners_mm[2] - corners_mm[3])) / 2.0)
    height_mm = float((np.linalg.norm(corners_mm[3] - corners_mm[0]) + np.linalg.norm(corners_mm[2] - corners_mm[1])) / 2.0)

    conf_inputs = _shared_confidence_inputs(image_bgr, det, H, marker_size_mm, corners_mm)
    conf = confidence.compute_confidence(**conf_inputs)

    annotated = annotate.annotate_rectangle(
        image_bgr, corners_px, width_mm, height_mm,
        band_color=annotate.RED if conf.flagged_for_verification else annotate.GREEN,
    )
    annotated = annotate.add_status_banner(annotated, conf.score_0_100, conf.band, conf.flagged_for_verification)

    return MeasurementResult(
        opening_type="rectangle",
        capture_path="marker_only",
        dimensions_mm={"width_mm": round(width_mm, 1), "height_mm": round(height_mm, 1)},
        confidence_score=conf.score_0_100,
        confidence_band=conf.band,
        flagged_for_verification=conf.flagged_for_verification,
        flag_reasons=conf.reasons,
        diagnostics=conf.factors,
        annotated_image_bgr=annotated,
        marker_size_mm=marker_size_mm,
    )


def process_arch(
    image_bgr: np.ndarray,
    bottom_left_px: np.ndarray,
    bottom_right_px: np.ndarray,
    left_springline_px: np.ndarray,
    right_springline_px: np.ndarray,
    apex_px: np.ndarray,
    extra_arch_points_px: np.ndarray | None = None,
    marker_size_mm: float = marker_detect.DEFAULT_MARKER_SIZE_MM,
) -> MeasurementResult:
    all_px = [bottom_left_px, bottom_right_px, left_springline_px, right_springline_px, apex_px]
    if extra_arch_points_px is not None and len(extra_arch_points_px) > 0:
        all_px.extend(list(np.asarray(extra_arch_points_px)))
    _validate_points_in_bounds(np.array(all_px), image_bgr.shape)

    det, H = _detect_and_calibrate(image_bgr, marker_size_mm)

    bl = rectify.pixels_to_mm(H, np.asarray(bottom_left_px).reshape(1, 2))[0]
    br = rectify.pixels_to_mm(H, np.asarray(bottom_right_px).reshape(1, 2))[0]
    ls = rectify.pixels_to_mm(H, np.asarray(left_springline_px).reshape(1, 2))[0]
    rs = rectify.pixels_to_mm(H, np.asarray(right_springline_px).reshape(1, 2))[0]
    ap = rectify.pixels_to_mm(H, np.asarray(apex_px).reshape(1, 2))[0]
    extra_mm = rectify.pixels_to_mm(H, extra_arch_points_px) if extra_arch_points_px is not None and len(extra_arch_points_px) > 0 else None

    try:
        dims = arch_fit.compute_dimensions(bl, br, ls, rs, ap, extra_mm)
    except ValueError as e:
        raise InvalidPointsError(str(e)) from e

    all_mm = [bl, br, ls, rs, ap] + (list(extra_mm) if extra_mm is not None else [])
    conf_inputs = _shared_confidence_inputs(image_bgr, det, H, marker_size_mm, all_mm)
    conf = confidence.compute_confidence(
        **conf_inputs,
        arch_cross_check_discrepancy_mm=dims.max_cross_check_discrepancy_mm,
    )

    # Curve for the annotated overlay: reuse the fitted circle in pixel space
    # by mapping a sampled arc back through the (approximately invertible,
    # since it's the same planar homography) transform — simplest correct
    # approach is to sample the arc in mm using the fitted circle, then
    # project forward through H's inverse. Since H maps px->mm, we invert it.
    H_inv = np.linalg.inv(H.H)
    circle = dims.circle_fit
    springline_y_mm = float((ls[1] + rs[1]) / 2.0)
    dy = springline_y_mm - circle.cy
    under_sqrt = circle.r ** 2 - dy ** 2
    if under_sqrt >= 0 and circle.r > 0:
        half_angle = float(np.arccos(np.clip(dy / circle.r, -1.0, 1.0)))
        apex_angle = np.pi / 2
        angles = np.linspace(apex_angle - half_angle, apex_angle + half_angle, 30)
        curve_mm = np.stack([circle.cx + circle.r * np.cos(angles), circle.cy + circle.r * np.sin(angles)], axis=1)
        curve_px_h = _perspective_transform(curve_mm, H_inv)
    else:
        # circle fit degenerate for overlay purposes — fall back to a straight
        # line through the springline points plus apex, so the annotated
        # image still shows *something* sane rather than crashing.
        curve_px_h = np.vstack([left_springline_px, apex_px, right_springline_px])

    annotated = annotate.annotate_arch(
        image_bgr,
        np.asarray(bottom_left_px), np.asarray(bottom_right_px),
        np.asarray(left_springline_px), np.asarray(right_springline_px),
        curve_px_h,
        dims.radius_mm["from_circle_fit"] or dims.radius_mm["from_direct_points"],
        dims.springline_width_mm["from_circle_fit"] or dims.springline_width_mm["from_direct_points"],
        dims.rise_mm["from_circle_fit"] or dims.rise_mm["from_direct_points"],
        dims.jamb_height_mm,
        band_color=annotate.RED if conf.flagged_for_verification else annotate.GREEN,
    )
    annotated = annotate.add_status_banner(annotated, conf.score_0_100, conf.band, conf.flagged_for_verification)

    dimensions_mm = {
        "radius_mm": dims.radius_mm,
        "springline_width_mm": dims.springline_width_mm,
        "rise_mm": dims.rise_mm,
        "jamb_height_mm": round(dims.jamb_height_mm, 1),
        "max_cross_check_discrepancy_mm": round(dims.max_cross_check_discrepancy_mm, 2),
        "used_ellipse_fallback": dims.used_fallback,
    }
    reasons = list(conf.reasons) + list(dims.warnings)

    return MeasurementResult(
        opening_type="arch",
        capture_path="marker_only",
        dimensions_mm=dimensions_mm,
        confidence_score=conf.score_0_100,
        confidence_band=conf.band,
        flagged_for_verification=conf.flagged_for_verification,
        flag_reasons=reasons,
        diagnostics=conf.factors,
        annotated_image_bgr=annotated,
        marker_size_mm=marker_size_mm,
    )


def _perspective_transform(points_mm: np.ndarray, H_inv: np.ndarray) -> np.ndarray:
    pts = np.asarray(points_mm, dtype=np.float64).reshape(-1, 1, 2)
    mapped = cv2.perspectiveTransform(pts.astype(np.float32), H_inv)
    return mapped.reshape(-1, 2)
