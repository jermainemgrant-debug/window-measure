"""
Arch curvature fitting for arched window openings.

Input is human-tapped points in real-world millimetres (already mapped through
rectify.pixels_to_mm) — automatic curve segmentation is explicitly out of
scope for Phase 1 per the plan. Expected named points from the web capture UI:

  bottom_left, bottom_right   — jamb bottom corners (straight part of frame)
  left_springline, right_springline — where the vertical jamb meets the curve
                                       (the arc's start points on each side)
  apex                        — top-most point of the arc
  extra_arch_points           — 0+ additional points along the curve between
                                 the springline points and the apex, for a
                                 better-constrained circle fit

Minimum for a circle fit: left_springline, right_springline, apex (3 points,
matches the plan's "3+ arch points"). More points improve the fit and are
folded into the same least-squares problem.

Two independent computation paths, cross-checked (per plan / discovery brief D4):
  1. from the fitted circle (Kasa least-squares)
  2. directly from the tapped points via the sagitta (chord/rise) formula

Fallback: cv2.fitEllipse for arches that aren't well described by a circle
(Tudor/segmental/gothic profiles) — the circle-fit RMS residual decides
whether the circle result should be trusted or flagged.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np


@dataclass
class CircleFit:
    cx: float
    cy: float
    r: float
    rms_residual_mm: float  # how far the input points sit from the fitted circle, on average


def kasa_circle_fit(points_mm: np.ndarray) -> CircleFit:
    """
    Kasa algebraic least-squares circle fit.

    Circle: x^2 + y^2 + D*x + E*y + F = 0
    Solved via linear least squares on [x, y, 1] * [D, E, F]^T = -(x^2 + y^2).
    Center = (-D/2, -E/2), radius = sqrt((D^2 + E^2)/4 - F).

    Fast, closed-form, no iteration — the standard "small function, no special
    library" approach the plan calls for. Known limitation vs. Pratt/Taubin:
    Kasa can be biased toward smaller radii when points span a short arc (as
    springline-to-apex arcs on shallower/segmental profiles do); the
    rms_residual_mm output plus the direct sagitta cross-check in
    compute_dimensions() below is what catches that bias rather than trusting
    the fit blindly.
    """
    pts = np.asarray(points_mm, dtype=np.float64)
    if len(pts) < 3:
        raise ValueError("Kasa circle fit needs at least 3 points")

    x = pts[:, 0]
    y = pts[:, 1]
    A = np.column_stack([x, y, np.ones_like(x)])
    b = -(x ** 2 + y ** 2)
    (D, E, F), *_ = np.linalg.lstsq(A, b, rcond=None)

    cx = -D / 2.0
    cy = -E / 2.0
    r_sq = (D ** 2 + E ** 2) / 4.0 - F
    r = float(np.sqrt(max(r_sq, 0.0)))

    residuals = np.abs(np.sqrt((x - cx) ** 2 + (y - cy) ** 2) - r)
    rms_residual = float(np.sqrt(np.mean(residuals ** 2)))

    return CircleFit(cx=cx, cy=cy, r=r, rms_residual_mm=rms_residual)


@dataclass
class EllipseFit:
    center: tuple[float, float]
    axes: tuple[float, float]  # (major, minor) full-length, mm
    angle_deg: float


def fit_ellipse_fallback(points_mm: np.ndarray) -> EllipseFit | None:
    """cv2.fitEllipse fallback for non-circular arches. Needs >= 5 points; returns None otherwise."""
    pts = np.asarray(points_mm, dtype=np.float64)
    if len(pts) < 5:
        return None
    ellipse = cv2.fitEllipse(pts.astype(np.float32))
    (cx, cy), (minor_ax, major_ax), angle = ellipse
    return EllipseFit(center=(float(cx), float(cy)), axes=(float(major_ax), float(minor_ax)), angle_deg=float(angle))


@dataclass
class ArchDimensions:
    radius_mm: dict  # {"from_circle_fit": float, "from_direct_points": float}
    springline_width_mm: dict
    rise_mm: dict
    jamb_height_mm: float  # single value: straight section, no curve-fit ambiguity
    circle_fit: CircleFit
    ellipse_fallback: EllipseFit | None
    max_cross_check_discrepancy_mm: float
    used_fallback: bool
    fallback_reason: str | None = None
    warnings: list[str] = field(default_factory=list)


# Above this Kasa RMS residual, the circle fit is flagged as a poor model for
# the tapped arc (real, non-circular profile, or noisy taps) and the ellipse
# fallback / a warning is surfaced. Originally chosen well under the 19mm
# reassembly tolerance -- reassembly tolerance corrected 2026-07-27 to 1/4"
# (6.35mm, see measurement/confidence.py), against which 4.0mm is no longer
# comfortably under (63% of the new line, not a small fraction of it). Left
# unchanged for now since this checks curve-fit quality, not dimensional
# error directly, but it's a real candidate for tightening alongside the
# confidence-scoring recalibration flagged in confidence.py.
CIRCLE_FIT_RESIDUAL_WARN_MM = 4.0


def compute_dimensions(
    bottom_left: np.ndarray,
    bottom_right: np.ndarray,
    left_springline: np.ndarray,
    right_springline: np.ndarray,
    apex: np.ndarray,
    extra_arch_points: np.ndarray | None = None,
) -> ArchDimensions:
    """
    Compute radius / springline width / rise / jamb height two independent
    ways and cross-check them. All inputs are (x, y) mm points already mapped
    through the marker homography (y increases upward, matches rectify.py's
    marker-plane convention).
    """
    arch_points = [left_springline, right_springline, apex]
    if extra_arch_points is not None and len(extra_arch_points) > 0:
        arch_points.extend(list(np.asarray(extra_arch_points)))
    arch_points = np.array(arch_points, dtype=np.float64)

    circle = kasa_circle_fit(arch_points)

    warnings: list[str] = []
    used_fallback = False
    fallback_reason = None
    ellipse: EllipseFit | None = None

    if circle.rms_residual_mm > CIRCLE_FIT_RESIDUAL_WARN_MM:
        ellipse = fit_ellipse_fallback(arch_points)
        used_fallback = ellipse is not None
        fallback_reason = (
            f"circle-fit RMS residual {circle.rms_residual_mm:.1f}mm exceeds "
            f"{CIRCLE_FIT_RESIDUAL_WARN_MM}mm — arc may not be a true circular "
            "segment; ellipse fit computed as a fallback reference"
        )
        warnings.append(fallback_reason)

    # --- Path 1: from the fitted circle ---
    springline_y = float((left_springline[1] + right_springline[1]) / 2.0)
    dy = springline_y - circle.cy
    under_sqrt = circle.r ** 2 - dy ** 2
    if under_sqrt < 0:
        # springline points fall outside the fitted circle's y-range entirely —
        # fit is degenerate for this purpose; fall back to direct-only and warn.
        warnings.append(
            "fitted circle does not reach the springline height; "
            "circle-derived springline width/rise unavailable, using direct measurement only"
        )
        springline_width_circle = None
        rise_circle = None
    else:
        springline_width_circle = float(2 * np.sqrt(under_sqrt))
        rise_circle = float((circle.cy + circle.r) - springline_y)
    radius_circle = circle.r

    # --- Path 2: direct, from raw tapped points (sagitta formula) ---
    springline_width_direct = float(np.linalg.norm(np.array(right_springline) - np.array(left_springline)))
    rise_direct = float(apex[1] - springline_y)
    if rise_direct <= 0:
        raise ValueError("apex point must be above the springline — check tapped point order")
    # sagitta -> radius: r = h/2 + w^2/(8h), for chord width w and rise (sagitta) h
    radius_direct = float(
        rise_direct / 2.0 + (springline_width_direct ** 2) / (8.0 * rise_direct)
    )

    jamb_height = float(
        (
            abs(left_springline[1] - bottom_left[1])
            + abs(right_springline[1] - bottom_right[1])
        )
        / 2.0
    )
    jamb_height_diff = abs(abs(left_springline[1] - bottom_left[1]) - abs(right_springline[1] - bottom_right[1]))
    if jamb_height_diff > 6.0:
        warnings.append(
            f"left/right jamb heights disagree by {jamb_height_diff:.1f}mm — opening may not be level, or a tap was mis-placed"
        )

    discrepancies = [abs(radius_circle - radius_direct)]
    if springline_width_circle is not None:
        discrepancies.append(abs(springline_width_circle - springline_width_direct))
    if rise_circle is not None:
        discrepancies.append(abs(rise_circle - rise_direct))
    max_discrepancy = float(max(discrepancies))

    return ArchDimensions(
        radius_mm={"from_circle_fit": radius_circle, "from_direct_points": radius_direct},
        springline_width_mm={"from_circle_fit": springline_width_circle, "from_direct_points": springline_width_direct},
        rise_mm={"from_circle_fit": rise_circle, "from_direct_points": rise_direct},
        jamb_height_mm=jamb_height,
        circle_fit=circle,
        ellipse_fallback=ellipse,
        max_cross_check_discrepancy_mm=max_discrepancy,
        used_fallback=used_fallback,
        fallback_reason=fallback_reason,
        warnings=warnings,
    )
