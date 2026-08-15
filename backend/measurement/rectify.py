"""
Perspective correction: turn the marker's detected pixel corners into a
pixel -> real-world-millimetre mapping (a homography), using ONLY the marker
detection. Everything else the customer tapped (opening corners, arch points)
is assumed to lie on the same physical plane as the marker card — the
standard, stated simplifying assumption for the marker-only Phase 1 MVP (the
plan's Phase 2 ARCore path is what removes this assumption via real depth).

Also estimates the camera's off-perpendicular viewing angle via solvePnP with
an approximate pinhole intrinsic (no calibration step for the customer — a
FOV assumption is the deliberate, documented trade-off for a zero-friction
capture flow). That angle is informational input to confidence.py, not used
to correct the homography itself.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

# Marker corners in cv2.aruco order (TL, TR, BR, BL), centred at the marker's
# own centroid, in millimetres, for a given side length.
def _marker_object_points(marker_size_mm: float) -> np.ndarray:
    h = marker_size_mm / 2.0
    return np.array(
        [
            [-h, h],   # TL
            [h, h],    # TR
            [h, -h],   # BR
            [-h, -h],  # BL
        ],
        dtype=np.float64,
    )


@dataclass
class Homography:
    H: np.ndarray  # 3x3, maps pixel (x, y, 1) -> mm (x, y, 1) in the marker's plane
    marker_size_mm: float


def build_homography(marker_corners_px: np.ndarray, marker_size_mm: float) -> Homography:
    """
    Exact 4-point planar homography from the marker's 4 detected pixel corners
    to its known real-world square (in mm, centred at origin). This is what
    recovers scale: once H is known, any pixel that lies on the marker's plane
    maps to a real-world mm coordinate.
    """
    src = marker_corners_px.astype(np.float64)
    dst = _marker_object_points(marker_size_mm)
    H = cv2.getPerspectiveTransform(src.astype(np.float32), dst.astype(np.float32))
    return Homography(H=H.astype(np.float64), marker_size_mm=marker_size_mm)


def pixels_to_mm(homography: Homography, points_px: np.ndarray) -> np.ndarray:
    """Map an (N, 2) array of pixel points to (N, 2) mm points via the homography."""
    pts = np.asarray(points_px, dtype=np.float64).reshape(-1, 1, 2)
    mapped = cv2.perspectiveTransform(pts, homography.H)
    return mapped.reshape(-1, 2)


def homography_reprojection_error_mm(homography: Homography, marker_corners_px: np.ndarray) -> float:
    """
    Sanity check: re-map the marker's own corners through the homography and
    compare against the known mm square. Should be ~0 by construction for an
    exact 4-point transform (no least-squares slack with exactly 4 points) —
    this function exists mainly as a regression guard and as a template for
    the >4-point case if a future version detects multiple markers.
    """
    mapped = pixels_to_mm(homography, marker_corners_px)
    expected = _marker_object_points(homography.marker_size_mm)
    return float(np.mean(np.linalg.norm(mapped - expected, axis=1)))


def estimate_off_perpendicular_angle_deg(
    marker_corners_px: np.ndarray,
    marker_size_mm: float,
    image_shape: tuple[int, int],
    assumed_fov_deg: float = 60.0,
) -> float:
    """
    Estimate how far off-perpendicular the camera was to the marker (and, by
    the coplanarity assumption, to the opening) using solvePnP with an
    approximate intrinsic matrix derived from an assumed horizontal FOV (no
    per-device calibration available for a customer's own phone in Phase 1).

    Returns the angle in degrees between the camera's viewing axis and the
    marker plane's normal (0 = dead-on, 90 = edge-on/impossible-to-use).
    This is a heuristic input to confidence scoring, not a precision pose
    estimate — documented as such because it depends on the FOV assumption
    holding roughly true across Android devices.
    """
    h_img, w_img = image_shape[:2]
    focal_px = (w_img / 2.0) / np.tan(np.radians(assumed_fov_deg / 2.0))
    camera_matrix = np.array(
        [
            [focal_px, 0, w_img / 2.0],
            [0, focal_px, h_img / 2.0],
            [0, 0, 1],
        ],
        dtype=np.float64,
    )
    dist_coeffs = np.zeros((4, 1))

    object_points_3d = np.hstack(
        [_marker_object_points(marker_size_mm), np.zeros((4, 1))]
    )  # z=0, marker plane
    image_points = marker_corners_px.astype(np.float64)

    ok, rvec, _tvec = cv2.solvePnP(
        object_points_3d, image_points, camera_matrix, dist_coeffs,
        flags=cv2.SOLVEPNP_ITERATIVE,
    )
    if not ok:
        return 90.0  # unusable pose -> treat as worst case

    R, _ = cv2.Rodrigues(rvec)
    plane_normal_camera_space = R @ np.array([0.0, 0.0, 1.0])
    viewing_axis = np.array([0.0, 0.0, 1.0])  # camera looks down +z
    cos_angle = np.clip(
        abs(np.dot(plane_normal_camera_space, viewing_axis)), -1.0, 1.0
    )
    # angle between the plane normal and the viewing axis: 0deg = normal
    # parallel to viewing axis = camera dead-on to the marker plane;
    # 90deg = normal perpendicular to viewing axis = camera edge-on
    # (physically unreachable for a marker OpenCV can still detect, but the
    # formula is continuous toward it). This IS the off-perpendicular angle —
    # no inversion needed.
    return float(np.degrees(np.arccos(cos_angle)))


def rectify_top_down(
    image_bgr: np.ndarray,
    homography: Homography,
    px_per_mm: float = 4.0,
    margin_mm: float = 200.0,
) -> np.ndarray:
    """
    Optional debug/visualization utility: warp the full image to a top-down
    view using the marker-derived homography. NOT used for the actual
    measurement math (that operates directly on homography-mapped tapped
    points against the original photo, so the annotated-image overlay in the
    API response stays on the customer's original capture) — provided because
    the plan calls out perspective correction as its own step and it's useful
    for debugging/QA to visually confirm the homography is sane.
    """
    mm_span = margin_mm * 2
    out_size = int(mm_span * px_per_mm)
    # H maps px -> mm (centred at marker origin). Shift + scale to pixel output space.
    shift_scale = np.array(
        [
            [px_per_mm, 0, out_size / 2],
            [0, px_per_mm, out_size / 2],
            [0, 0, 1],
        ]
    )
    full_transform = shift_scale @ homography.H
    return cv2.warpPerspective(image_bgr, full_transform, (out_size, out_size))
