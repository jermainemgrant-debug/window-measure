"""
Per-job confidence scoring.

Phase 1 has no ARCore depth cross-validation yet (that's Phase 2) — the only
independent-signal cross-check available here is the arch circle-fit vs.
direct-measurement agreement (rectangular jobs don't get that signal at all).
So confidence is built from image/capture *quality* signals that predict
measurement error, not from a second independent measurement of the same
opening:

  1. marker squareness error       — is the detected marker a clean square?
  2. off-perpendicular angle       — how tilted was the shot?
  3. image sharpness (blur)        — Laplacian variance
  4. marker size in pixels         — bigger marker in-frame = better px/mm precision
  5. (arches only) circle-fit vs. direct cross-check discrepancy

These combine into a heuristic *estimated error budget* in mm, which is then
compared against a flag threshold set with real margin below the reassembly
line from the discovery brief (D4).

**Corrected 2026-07-27 (Xham):** the real reassembly tolerance is **1/4"
(6.35mm)**, not the 3/4" (19mm) figure D4 originally recorded. This is a
materially tighter line and the margins below are much thinner than before
-- see the empirical finding flagged just below the constants.

KNOWN GAP found while re-validating against the tighter line (real, not
theoretical): for a marker placed off to one side of the opening (not
centred, not an extreme distance -- a normal capture mistake, tested in
`backend/tests/test_pipeline_e2e.py::test_rectangle_dimensions_marker_off_to_one_side_still_in_tolerance`,
~13x marker-size ratio), the ACTUAL measured per-corner error is ~5.7mm,
but this heuristic's own estimated error budget for that same ratio is only
~3.1mm (`_marker_distance_penalty_mm`'s fit undershoots real error at this
ratio). Under the old 19mm line this gap was harmless -- both numbers were
comfortably under. Under the new 6.35mm line it is NOT harmless: a capture
in this pattern can be genuinely close to the redo threshold while this
heuristic scores it as safely under FLAG_THRESHOLD_MM. Flagging this here
rather than silently tightening the threshold and calling it solved --
the distance-penalty curve fit likely needs re-fitting (or a dedicated
correction term for off-centre placement specifically) before this system
should be trusted at 1/4" precision. Revisit before relying on this for
real jobs.

A 6th factor, marker-to-opening distance, was ADDED after synthetic testing
(backend/tests/test_pipeline_e2e.py) showed it is empirically the single
largest driver of error for this single-planar-marker technique: homography
extrapolation error grows with the distance between the marker and the
tapped points, even when marker detection itself is clean. This is real,
measured behavior, not a guess — see the README's testing section for the
numbers.

IMPORTANT / honest limitation: the per-factor mm contributions below are
engineering heuristics, not measured/calibrated against a labeled dataset of
real jobs with known ground truth. There is no such dataset yet — this is
exactly the kind of thing Phase 1 field usage should start generating (see
plan's Phase 3 note). Treat the weights as a documented starting point to
revisit once real jobs with tape-measure ground truth come back, not as a
finished statistical model.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

# Reassembly line per D4, corrected 2026-07-27: 1/4" = 6.35mm (was 3/4"/19mm).
REASSEMBLY_LINE_MM = 6.35

# Flag threshold: real margin below the reassembly line, same ~45% margin
# ratio the original 10.0/19.0 design used (10.0 was 53% of 19.0; 3.5 is 55%
# of 6.35 -- same shape). Far less absolute margin than before (2.85mm vs.
# the old 9mm) since the line itself is far tighter -- see the calibration
# gap noted in this module's docstring before trusting this at the edge.
FLAG_THRESHOLD_MM = 3.5

# Band edges within the "not flagged" zone, purely for the customer-facing label.
HIGH_CONFIDENCE_MAX_MM = 2.0    # a genuinely tight capture within the new tolerance
MEDIUM_CONFIDENCE_MAX_MM = FLAG_THRESHOLD_MM


@dataclass
class ConfidenceResult:
    estimated_error_budget_mm: float
    score_0_100: int
    band: str  # "high" | "medium" | "low"
    flagged_for_verification: bool
    reasons: list[str]
    factors: dict  # raw factor values, for the spec sheet / debugging


def image_blur_score(image_bgr: np.ndarray) -> float:
    """Laplacian variance — higher = sharper. Standard, fast blur proxy, no extra dependency."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def _squareness_penalty_mm(squareness_error: float) -> tuple[float, str | None]:
    # squareness_error is a unitless ratio (std/mean of the 4 side lengths).
    # 0.00-0.02: essentially perfect. 0.02-0.06: normal photographic noise.
    # >0.06: marker distorted beyond what perspective alone explains.
    if squareness_error <= 0.02:
        return 0.0, None
    if squareness_error <= 0.06:
        return 1.5, None
    penalty = min(8.0, (squareness_error - 0.06) * 60.0 + 3.0)
    return penalty, f"marker shape distorted (squareness error {squareness_error:.3f}) — possible blur, occlusion, or bad angle"


def _angle_penalty_mm(off_perpendicular_deg: float) -> tuple[float, str | None]:
    # 0-15deg: negligible for a marker-plane assumption. 15-30: growing parallax
    # risk if the opening isn't perfectly coplanar with the marker card.
    # >30: significant — flag.
    if off_perpendicular_deg <= 15.0:
        return 0.0, None
    if off_perpendicular_deg <= 30.0:
        penalty = (off_perpendicular_deg - 15.0) * 0.3
        return penalty, None
    penalty = min(12.0, 4.5 + (off_perpendicular_deg - 30.0) * 0.4)
    return penalty, f"camera angle {off_perpendicular_deg:.0f} degrees off-perpendicular — reshoot straighter-on if possible"


def _blur_penalty_mm(blur_score: float) -> tuple[float, str | None]:
    # Laplacian variance thresholds are scene-dependent in general, but for a
    # phone photo of a marker+opening at typical capture distance, <50 is
    # visibly soft, <15 is unusable for sub-pixel corner refinement.
    if blur_score >= 80:
        return 0.0, None
    if blur_score >= 30:
        penalty = (80 - blur_score) * 0.05
        return penalty, None
    penalty = min(10.0, 2.5 + (30 - blur_score) * 0.15)
    return penalty, f"photo appears blurry (sharpness score {blur_score:.0f}) — retake with a steadier hand or better light"


def _marker_distance_penalty_mm(max_point_distance_from_marker_mm: float, marker_size_mm: float) -> tuple[float, str | None]:
    """
    Empirically the biggest error driver found in synthetic testing: a single
    4-point marker homography is an EXACT (not least-squares) fit through
    just 4 corners, so sub-pixel corner-detection noise (0.1-0.8px in
    testing, not itself a defect) gets extrapolated into growing real-world
    error the further a tapped point is from the marker — and the relevant
    quantity is the RATIO (distance / marker's own real size), confirmed
    resolution-independent by testing at multiple marker sizes.

    Curve fit (exponent form) to measured data points from
    backend/tests/test_pipeline_e2e.py, AFTER adding a printed white
    quiet-zone margin to the marker card (see marker_detect.MARGIN_FRACTION
    — an earlier bare-pattern-no-margin version of the card measured ~5-10x
    worse here, because a marker with no margin loses detection contrast
    against a dark background, e.g. a shadowed window opening; the margin
    fix is a real, shipped change, not a hypothetical):
    (1.1x, 0.25mm) (2.1x, 0.28mm) (4.1x, 0.43mm) (6.1x, 0.73mm)
    (8.1x, 1.16mm) (12.1x, 2.44mm) (16.1x, 4.25mm).
    Fit: error_mm ~= 0.084 * (ratio - 1) ** 1.45, capped at 40mm.

    This is why the default printed marker is 150mm (marker_detect.py) and
    why the capture UI instructs centering the marker on the opening rather
    than placing it in a corner — both directly reduce this ratio, though
    with the margin fix the pipeline now tolerates a much larger ratio
    before it matters in practice.
    """
    ratio = max_point_distance_from_marker_mm / max(marker_size_mm, 1.0)
    penalty = min(40.0, 0.084 * max(ratio - 1.0, 0.0) ** 1.45)
    if ratio <= 3.0:
        return penalty, None
    if penalty <= FLAG_THRESHOLD_MM:
        return penalty, None
    return penalty, (
        f"tapped points are far from the reference marker (~{ratio:.1f}x the marker's own size away) — "
        "centre the marker on the opening (not in a corner) and/or move it closer, then retake"
    )


def _marker_size_penalty_mm(marker_side_px: float, image_width_px: int) -> tuple[float, str | None]:
    # Marker occupying a tiny fraction of the frame means fewer pixels per mm,
    # so any fixed pixel-level corner error translates to more mm error.
    frac = marker_side_px / max(image_width_px, 1)
    if frac >= 0.06:
        return 0.0, None
    if frac >= 0.03:
        return 1.0, None
    penalty = min(9.0, 3.0 + (0.03 - frac) * 150.0)
    return penalty, f"reference marker is small in-frame ({frac*100:.1f}% of image width) — move closer or use a larger printed marker"


def compute_confidence(
    squareness_error: float,
    off_perpendicular_deg: float,
    blur_score: float,
    marker_side_px: float,
    image_width_px: int,
    max_point_distance_from_marker_mm: float | None = None,
    marker_size_mm: float | None = None,
    arch_cross_check_discrepancy_mm: float | None = None,
) -> ConfidenceResult:
    reasons: list[str] = []
    total_mm = 0.0

    p, r = _squareness_penalty_mm(squareness_error)
    total_mm += p
    if r:
        reasons.append(r)

    p, r = _angle_penalty_mm(off_perpendicular_deg)
    total_mm += p
    if r:
        reasons.append(r)

    p, r = _blur_penalty_mm(blur_score)
    total_mm += p
    if r:
        reasons.append(r)

    p, r = _marker_size_penalty_mm(marker_side_px, image_width_px)
    total_mm += p
    if r:
        reasons.append(r)

    if max_point_distance_from_marker_mm is not None and marker_size_mm is not None:
        p, r = _marker_distance_penalty_mm(max_point_distance_from_marker_mm, marker_size_mm)
        total_mm += p
        if r:
            reasons.append(r)

    if arch_cross_check_discrepancy_mm is not None:
        total_mm += arch_cross_check_discrepancy_mm
        if arch_cross_check_discrepancy_mm > 3.0:
            reasons.append(
                f"arch circle-fit and direct point measurements disagree by {arch_cross_check_discrepancy_mm:.1f}mm — "
                "arc may be irregular or a tapped point is off; consider re-tapping the arch points"
            )

    flagged = total_mm > FLAG_THRESHOLD_MM
    if flagged and not reasons:
        reasons.append(f"combined estimated error budget {total_mm:.1f}mm exceeds the {FLAG_THRESHOLD_MM:.0f}mm verification threshold")

    if total_mm <= HIGH_CONFIDENCE_MAX_MM:
        band = "high"
    elif total_mm <= MEDIUM_CONFIDENCE_MAX_MM:
        band = "medium"
    else:
        band = "low"

    # Score: 100 at 0mm estimated error, 0 at 2x the flag threshold, floored at 0.
    score = int(round(max(0.0, 100.0 * (1.0 - total_mm / (FLAG_THRESHOLD_MM * 2.0)))))
    score = min(score, 100)

    return ConfidenceResult(
        estimated_error_budget_mm=round(total_mm, 2),
        score_0_100=score,
        band=band,
        flagged_for_verification=flagged,
        reasons=reasons,
        factors={
            "squareness_error": squareness_error,
            "off_perpendicular_deg": off_perpendicular_deg,
            "blur_score": blur_score,
            "marker_side_px": marker_side_px,
            "image_width_px": image_width_px,
            "max_point_distance_from_marker_mm": max_point_distance_from_marker_mm,
            "marker_size_mm": marker_size_mm,
            "arch_cross_check_discrepancy_mm": arch_cross_check_discrepancy_mm,
        },
    )
