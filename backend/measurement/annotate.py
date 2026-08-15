"""
Annotated-image generation: overlay the fitted boundary/arc and dimension
labels on the CUSTOMER'S ORIGINAL PHOTO (not a rectified/warped view) — a
hard requirement from the plan ("Always output an annotated image ... so the
fabricator can visually sanity-check before cutting").
"""

from __future__ import annotations

import cv2
import numpy as np

GREEN = (60, 200, 60)
YELLOW = (0, 210, 255)
RED = (40, 40, 235)
WHITE = (255, 255, 255)


def _font_scale_for(img: np.ndarray) -> float:
    """Scale text relative to image width so labels stay readable regardless of the photo's resolution
    (a mid-range Android photo might be ~2000px wide, a modern flagship ~4000-5000px)."""
    return max(0.8, img.shape[1] / 1400.0)


def _put_label(img: np.ndarray, text: str, org: tuple[int, int], color=WHITE, scale: float | None = None):
    s = scale if scale is not None else _font_scale_for(img)
    thickness_outline = max(3, int(round(s * 5)))
    thickness_fill = max(2, int(round(s * 2.5)))
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, s, (0, 0, 0), thickness_outline, cv2.LINE_AA)
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, s, color, thickness_fill, cv2.LINE_AA)


def annotate_rectangle(
    image_bgr: np.ndarray,
    corners_px: np.ndarray,  # (4,2) TL,TR,BR,BL in original-photo pixel coords
    width_mm: float,
    height_mm: float,
    band_color: tuple[int, int, int] = GREEN,
) -> np.ndarray:
    out = image_bgr.copy()
    line_w = max(3, out.shape[1] // 750)
    dot_r = max(6, out.shape[1] // 375)
    pts = corners_px.astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(out, [pts], isClosed=True, color=band_color, thickness=line_w, lineType=cv2.LINE_AA)
    for p in corners_px.astype(np.int32):
        cv2.circle(out, tuple(p), dot_r, band_color, -1, lineType=cv2.LINE_AA)

    top_mid = ((corners_px[0] + corners_px[1]) / 2).astype(int)
    left_mid = ((corners_px[0] + corners_px[3]) / 2).astype(int)
    _put_label(out, f"{width_mm:.0f}mm", (top_mid[0] - 40, top_mid[1] - 15))
    _put_label(out, f"{height_mm:.0f}mm", (left_mid[0] - 90, left_mid[1] + 5))
    return out


def annotate_arch(
    image_bgr: np.ndarray,
    bottom_left_px: np.ndarray,
    bottom_right_px: np.ndarray,
    left_springline_px: np.ndarray,
    right_springline_px: np.ndarray,
    curve_px: np.ndarray,  # (N,2) ordered curve points from left springline to right springline
    radius_mm: float,
    springline_width_mm: float,
    rise_mm: float,
    jamb_height_mm: float,
    band_color: tuple[int, int, int] = GREEN,
) -> np.ndarray:
    out = image_bgr.copy()
    line_w = max(3, out.shape[1] // 750)
    dot_r = max(6, out.shape[1] // 375)
    boundary = np.vstack([
        bottom_left_px.reshape(1, 2), left_springline_px.reshape(1, 2),
        curve_px, right_springline_px.reshape(1, 2), bottom_right_px.reshape(1, 2),
    ]).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(out, [boundary], isClosed=True, color=band_color, thickness=line_w, lineType=cv2.LINE_AA)

    for p in [bottom_left_px, bottom_right_px, left_springline_px, right_springline_px]:
        cv2.circle(out, tuple(p.astype(int)), dot_r, band_color, -1, lineType=cv2.LINE_AA)

    apex_px = curve_px[len(curve_px) // 2] if len(curve_px) else (left_springline_px + right_springline_px) / 2
    _put_label(out, f"radius {radius_mm:.0f}mm", (int(apex_px[0]) - 60, int(apex_px[1]) - 20))
    spring_mid = ((left_springline_px + right_springline_px) / 2).astype(int)
    _put_label(out, f"springline {springline_width_mm:.0f}mm", (spring_mid[0] - 90, spring_mid[1] - 10))
    _put_label(out, f"rise {rise_mm:.0f}mm", (spring_mid[0] - 40, spring_mid[1] - 50))
    jamb_mid = ((bottom_left_px + left_springline_px) / 2).astype(int)
    _put_label(out, f"jamb {jamb_height_mm:.0f}mm", (jamb_mid[0] - 90, jamb_mid[1]))
    return out


def add_status_banner(
    image_bgr: np.ndarray,
    confidence_score: int,
    confidence_band: str,
    flagged: bool,
) -> np.ndarray:
    out = image_bgr.copy()
    h, w = out.shape[:2]
    banner_h = max(70, h // 18)
    color = RED if flagged else (GREEN if confidence_band == "high" else YELLOW)
    overlay = out.copy()
    cv2.rectangle(overlay, (0, 0), (w, banner_h), color, -1)
    cv2.addWeighted(overlay, 0.55, out, 0.45, 0, out)
    status = "FLAGGED - VERIFY ON SITE" if flagged else f"confidence: {confidence_band.upper()} ({confidence_score}/100)"
    _put_label(out, status, (20, int(banner_h * 0.68)), scale=_font_scale_for(out) * 1.15)
    return out
