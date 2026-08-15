"""
ArUco reference-marker detection.

Phase 1 scale-recovery path: the customer photographs the window opening with a
printed ArUco marker card (known real-world side length) held in the same plane
as the opening. Detecting that marker's four corners in pixel space is the first
step of recovering real-world scale — see rectify.py for the homography that
turns those pixel corners into a pixel->mm mapping.

Dictionary: DICT_4X4_50 — small dictionary, high per-marker robustness at the
printed sizes (5-10cm card) we expect customers to use, plenty of headroom
(50 IDs) for multiple printed cards without collision risk.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

# Default reference marker: DICT_4X4_50, ID 0, 150mm printed side length.
# 150mm (not a business-card-sized marker) is a deliberate, test-driven
# choice. Synthetic testing (backend/tests/test_pipeline_e2e.py) found that
# for a single 4-point marker homography, error at a tapped point grows with
# the RATIO of (distance from marker to point) / (marker's own real size),
# NOT with pixel resolution — a bigger printed marker directly reduces that
# ratio for a given window size, which is the only lever Phase 1 has without
# adding a second marker or depth data. 150mm (~6in square, fits on A4/
# Letter) keeps a typical 900-1500mm opening's far corner within roughly a
# 6-10x ratio when the marker is centred on the opening (see the README's
# "Real limitations found during testing" section for the measured numbers)
# — not perfect, but the practical ceiling for a printable single-card MVP.
# These match docs/spec-sheet-template's printed marker-card spec and
# web/assets/marker-card.svg — keep in sync if either changes.
DEFAULT_DICTIONARY = cv2.aruco.DICT_4X4_50
DEFAULT_MARKER_ID = 0
DEFAULT_MARKER_SIZE_MM = 150.0


@dataclass
class MarkerDetection:
    marker_id: int
    corners_px: np.ndarray  # shape (4, 2), order: TL, TR, BR, BL (cv2.aruco convention)
    squareness_error: float  # 0 = perfect square, higher = more distorted quad (unitless ratio)
    side_lengths_px: tuple[float, float, float, float]


def detect_markers(
    image_bgr: np.ndarray,
    dictionary_id: int = DEFAULT_DICTIONARY,
) -> tuple[list[np.ndarray], np.ndarray | None, list[np.ndarray]]:
    """Run cv2.aruco detection. Returns (corners, ids, rejected) straight from OpenCV."""
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr
    aruco_dict = cv2.aruco.getPredefinedDictionary(dictionary_id)
    params = cv2.aruco.DetectorParameters()
    # Corner refinement matters a lot here: measurement accuracy is downstream
    # of corner-position accuracy, not just detect/no-detect.
    params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    params.cornerRefinementWinSize = 5
    params.cornerRefinementMaxIterations = 50
    detector = cv2.aruco.ArucoDetector(aruco_dict, params)
    corners, ids, rejected = detector.detectMarkers(gray)
    return corners, ids, rejected


def _squareness_error(corners_px: np.ndarray) -> tuple[float, tuple[float, float, float, float]]:
    """
    How far the detected quadrilateral is from a perfect square, as a fraction
    of mean side length (0 = perfect). A real printed marker photographed at an
    angle will show *perspective* foreshortening (expected, corrected by the
    homography) — this metric instead catches detections where the four sides
    disagree by more than perspective alone would explain (motion blur smearing
    one edge, partial occlusion, a false-positive detection on a non-marker
    quad), which is why it feeds the confidence score as an independent signal
    from the off-perpendicular angle.
    """
    pts = corners_px
    sides = np.array([
        np.linalg.norm(pts[0] - pts[1]),
        np.linalg.norm(pts[1] - pts[2]),
        np.linalg.norm(pts[2] - pts[3]),
        np.linalg.norm(pts[3] - pts[0]),
    ])
    mean_side = float(sides.mean())
    if mean_side <= 0:
        return 1.0, (0.0, 0.0, 0.0, 0.0)
    error = float(sides.std() / mean_side)
    return error, tuple(float(s) for s in sides)


def select_reference_marker(
    corners: list[np.ndarray],
    ids: np.ndarray | None,
    target_id: int = DEFAULT_MARKER_ID,
) -> MarkerDetection | None:
    """
    Pick the reference marker out of everything detected in frame. Prefers an
    exact ID match; if the target ID isn't present but exactly one marker was
    found, falls back to it (customers will not always print the exact
    default ID, and there's no ambiguity when only one marker is in frame).
    Returns None if nothing usable was found.
    """
    if ids is None or len(ids) == 0:
        return None

    ids_flat = ids.flatten()
    chosen_idx = None
    if target_id in ids_flat:
        chosen_idx = int(np.where(ids_flat == target_id)[0][0])
    elif len(ids_flat) == 1:
        chosen_idx = 0
    else:
        return None  # ambiguous: multiple markers, none matching target

    marker_id = int(ids_flat[chosen_idx])
    corners_px = corners[chosen_idx].reshape(4, 2).astype(np.float64)
    squareness_error, side_lengths = _squareness_error(corners_px)
    return MarkerDetection(
        marker_id=marker_id,
        corners_px=corners_px,
        squareness_error=squareness_error,
        side_lengths_px=side_lengths,
    )


def generate_marker_image(
    marker_id: int = DEFAULT_MARKER_ID,
    dictionary_id: int = DEFAULT_DICTIONARY,
    pixels: int = 600,
) -> np.ndarray:
    """Render just the ArUco pattern itself (no margin)."""
    aruco_dict = cv2.aruco.getPredefinedDictionary(dictionary_id)
    return cv2.aruco.generateImageMarker(aruco_dict, marker_id, pixels)


# Real, tested requirement (found via backend/tests/test_pipeline_e2e.py): a
# bare ArUco pattern with NO white margin detects poorly/unreliably when
# whatever is behind the printed card is dark (e.g. a customer holds the
# card in front of a shadowed window opening) — the detector loses the
# contrast boundary it needs. A printed quiet-zone margin around the pattern
# is standard ArUco practice for exactly this reason; this generator bakes
# it into the printable asset rather than relying on the customer's
# background to provide it.
MARGIN_FRACTION = 0.25  # white margin width, as a fraction of the marker pattern's own side length


def generate_marker_card_image(
    marker_id: int = DEFAULT_MARKER_ID,
    dictionary_id: int = DEFAULT_DICTIONARY,
    marker_pixels: int = 600,
    margin_fraction: float = MARGIN_FRACTION,
) -> np.ndarray:
    """
    Render the full printable card: the ArUco pattern plus a white quiet-zone
    margin. This is what should actually get printed and what
    web/assets/marker-card.svg mirrors for the browser-rendered version.
    """
    marker = generate_marker_image(marker_id, dictionary_id, marker_pixels)
    margin_px = int(round(marker_pixels * margin_fraction))
    card = cv2.copyMakeBorder(
        marker, margin_px, margin_px, margin_px, margin_px,
        cv2.BORDER_CONSTANT, value=255,
    )
    return card
