"""
Synthetic test-image generator for the measurement pipeline.

Honest scope: this does NOT substitute for real photos + tape-measure ground
truth (the plan's actual verification step, which requires a printed marker
card and a real window opening — physical objects this environment doesn't
have). What it DOES give real coverage of: it renders an actual ArUco marker
bitmap (via cv2.aruco.generateImageMarker, the same call marker_detect.py's
dictionary uses) and warps it into a canvas with a KNOWN ground-truth
mm-to-pixel homography — so cv2.aruco detection runs for real against real
pixel data, and the recovered scale/dimensions can be checked against an
exact known answer, not a hand-wave. It also draws opening corners/arch
points at their true projected pixel positions (with optional tap-jitter) so
the full pipeline (detect -> homography -> point-mapping -> arch fit) is
exercised end to end.

What this does NOT test: real-world lighting/glare/motion blur variance,
real lens distortion, or whether an actual customer holds the marker
coplanar with the opening. Flagged as an open risk in the final report.
"""

from __future__ import annotations

import numpy as np
import cv2

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from measurement.marker_detect import generate_marker_card_image, DEFAULT_MARKER_SIZE_MM, MARGIN_FRACTION
from measurement.rectify import _marker_object_points


def _card_to_mm_transform(card_size_px: int, marker_size_mm: float, margin_fraction: float) -> np.ndarray:
    """
    Maps the FULL printed card (pattern + white margin) pixel extent to mm,
    centred on the same origin as the marker pattern's own mm square. The
    card is proportionally bigger than the bare pattern by (1 + 2*margin_fraction).
    """
    card_size_mm = marker_size_mm * (1 + 2 * margin_fraction)
    src = np.array([[0, 0], [card_size_px, 0], [card_size_px, card_size_px], [0, card_size_px]], dtype=np.float32)
    dst = _marker_object_points(card_size_mm).astype(np.float32)
    return cv2.getPerspectiveTransform(src, dst)


def make_scene(
    canvas_size: tuple[int, int] = (4000, 3000),  # (h, w) — ~portrait 4:3 phone-photo resolution
    marker_size_mm: float = DEFAULT_MARKER_SIZE_MM,
    marker_bitmap_px: int = 600,
    mm_to_px_dst_corners: np.ndarray | None = None,
    target_px_per_mm: float = 3.0,
    tap_jitter_px: float = 0.0,
    seed: int = 0,
):
    """
    Returns (canvas_bgr, H_mm_to_px, marker_corners_true_px) where
    H_mm_to_px is the GROUND TRUTH mm->pixel homography used to build the
    scene (used to project opening/arch mm points to pixel "taps").

    Canvas size and target_px_per_mm are chosen to represent a real phone
    photo of a typical window opening WITH the marker in frame (e.g. a
    900-1400mm opening at ~3px/mm needs ~3000-4000+ real-world mm of frame
    width/height, which a 4000x3000px capture at 3px/mm covers) — earlier
    iterations of this generator used a small fixed pixel footprint that
    didn't scale with marker_size_mm, which silently produced unrealistic
    scenes (opening geometry overlapping the marker's own pixels) once the
    marker size was changed from 50mm to 100mm during testing.
    """
    rng = np.random.default_rng(seed)
    h_canvas, w_canvas = canvas_size
    canvas = np.full((h_canvas, w_canvas, 3), 235, dtype=np.uint8)  # light grey "wall"

    marker_mm_corners = _marker_object_points(marker_size_mm).astype(np.float32)  # TL,TR,BR,BL

    if mm_to_px_dst_corners is None:
        # Default: marker roughly centred-left in frame, mild perspective tilt
        # (simulates holding the phone slightly off-axis). Marker rendered at
        # marker_size_mm * target_px_per_mm px per side, so px/mm stays
        # consistent regardless of marker_size_mm (fair, realistic scenes).
        cx, cy = w_canvas * 0.22, h_canvas * 0.58
        s = (marker_size_mm * target_px_per_mm) / 2.0  # half-side in px, with tilt below
        mm_to_px_dst_corners = np.array(
            [
                [cx - s, cy - s * 0.92],   # TL
                [cx + s * 1.05, cy - s],   # TR
                [cx + s * 0.98, cy + s],   # BR
                [cx - s * 0.95, cy + s * 1.05],  # BL
            ],
            dtype=np.float32,
        )

    H_mm_to_px = cv2.getPerspectiveTransform(marker_mm_corners, mm_to_px_dst_corners)

    def draw_marker():
        """
        Render + warp the marker bitmap into the canvas, ON TOP of whatever
        is already there. Physically correct: a customer holds up a printed
        card, so in a real photo the marker always occludes what's behind it
        — including an opening drawn "through" the same mm coordinates
        (e.g. the marker held in front of / within the opening). Exposed so
        callers can draw the opening/arch FIRST and the marker LAST, which
        matters once the marker is deliberately positioned near/inside the
        opening's footprint (the "centre the marker on the opening" capture
        technique this test suite ended up recommending).
        """
        card = generate_marker_card_image(marker_pixels=marker_bitmap_px, margin_fraction=MARGIN_FRACTION)
        card_bgr = cv2.cvtColor(card, cv2.COLOR_GRAY2BGR)
        card_size_px = card.shape[0]
        bitmap_to_mm = _card_to_mm_transform(card_size_px, marker_size_mm, MARGIN_FRACTION)
        bitmap_to_px = H_mm_to_px @ bitmap_to_mm

        warped_marker = cv2.warpPerspective(
            card_bgr, bitmap_to_px, (w_canvas, h_canvas),
            borderMode=cv2.BORDER_CONSTANT, borderValue=(235, 235, 235),
        )
        mask = cv2.warpPerspective(
            np.full((card_size_px, card_size_px), 255, dtype=np.uint8), bitmap_to_px,
            (w_canvas, h_canvas), borderMode=cv2.BORDER_CONSTANT, borderValue=0,
        )
        canvas[mask > 0] = warped_marker[mask > 0]

    draw_marker()

    def mm_to_px(points_mm: np.ndarray) -> np.ndarray:
        pts = np.asarray(points_mm, dtype=np.float64).reshape(-1, 1, 2)
        mapped = cv2.perspectiveTransform(pts.astype(np.float32), H_mm_to_px)
        out = mapped.reshape(-1, 2)
        if tap_jitter_px > 0:
            out = out + rng.normal(0, tap_jitter_px, size=out.shape)
        return out

    return canvas, H_mm_to_px, mm_to_px, draw_marker


def add_rectangle_opening(canvas, mm_to_px, width_mm: float, height_mm: float, offset_mm=(150.0, -50.0)):
    """
    Draws a dark rectangular opening in the same mm-plane as the marker, and
    returns its 4 corner points in mm and in projected pixel space (px = what
    a customer's tap would land on).
    """
    ox, oy = offset_mm
    corners_mm = np.array(
        [
            [ox, oy],
            [ox + width_mm, oy],
            [ox + width_mm, oy - height_mm],
            [ox, oy - height_mm],
        ]
    )
    corners_px = mm_to_px(corners_mm)
    pts = corners_px.astype(np.int32).reshape(-1, 1, 2)
    cv2.fillPoly(canvas, [pts], (40, 40, 40))
    return corners_mm, corners_px


def add_arch_opening(
    canvas, mm_to_px,
    springline_width_mm: float, rise_mm: float, jamb_height_mm: float,
    offset_mm=(150.0, -50.0), n_curve_points: int = 40,
):
    """
    Draws an arched opening: straight jambs up to the springline, then a true
    circular arc from left-springline to apex to right-springline, with rise
    = sagitta. Returns named ground-truth mm points matching arch_fit's
    expected inputs, plus their projected pixel positions.
    """
    ox, oy = offset_mm  # oy = y of the bottom corners (mm, "up" positive)
    half_w = springline_width_mm / 2.0
    springline_y = oy + jamb_height_mm

    bottom_left_mm = np.array([ox, oy])
    bottom_right_mm = np.array([ox + springline_width_mm, oy])
    left_spring_mm = np.array([ox, springline_y])
    right_spring_mm = np.array([ox + springline_width_mm, springline_y])

    # True circle radius from sagitta formula (ground truth, same formula the
    # "direct" computation path uses — independent check happens because the
    # pipeline re-derives it from pixels, not because the formula differs).
    # Centre sits BELOW the springline chord by (r - rise) for a shallow arc
    # (rise < r, the normal case for a window arch) — apex = cy + r must equal
    # springline_y + rise by definition of sagitta, which only holds with a
    # minus sign here (an earlier "+" version was a real bug this test suite
    # caught: it put the centre on the wrong side of the chord).
    r = rise_mm / 2.0 + (springline_width_mm ** 2) / (8.0 * rise_mm)
    cx = ox + half_w
    cy = springline_y - (r - rise_mm)

    angle_at_spring = np.arctan2(springline_y - cy, ox - cx)  # left spring angle from center
    apex_mm = np.array([cx, cy + r])

    # angle_at_spring is ~ pi- something on the left, decreasing toward the
    # right; sample through the top (apex at angle = +pi/2).
    # Build the arc explicitly via angle from +pi/2 outward for numerical safety.
    apex_angle = np.pi / 2
    left_delta = apex_angle - angle_at_spring if angle_at_spring < apex_angle else angle_at_spring - apex_angle
    angles = np.linspace(apex_angle - left_delta, apex_angle + left_delta, n_curve_points)
    curve_mm = np.stack([cx + r * np.cos(angles), cy + r * np.sin(angles)], axis=1)

    # Full opening boundary for drawing: bottom_left -> left_spring -> curve -> right_spring -> bottom_right
    boundary_mm = np.vstack([bottom_left_mm, left_spring_mm, curve_mm, right_spring_mm, bottom_right_mm])
    boundary_px = mm_to_px(boundary_mm)
    pts = boundary_px.astype(np.int32).reshape(-1, 1, 2)
    cv2.fillPoly(canvas, [pts], (40, 40, 40))

    n_extra = 3
    extra_idx = np.linspace(1, n_curve_points - 2, n_extra).astype(int)
    extra_arch_points_mm = curve_mm[extra_idx]

    ground_truth = {
        "bottom_left_mm": bottom_left_mm,
        "bottom_right_mm": bottom_right_mm,
        "left_springline_mm": left_spring_mm,
        "right_springline_mm": right_spring_mm,
        "apex_mm": apex_mm,
        "extra_arch_points_mm": extra_arch_points_mm,
        "true_radius_mm": r,
        "true_springline_width_mm": springline_width_mm,
        "true_rise_mm": rise_mm,
        "true_jamb_height_mm": jamb_height_mm,
    }
    px = {
        "bottom_left_px": mm_to_px(bottom_left_mm.reshape(1, 2))[0],
        "bottom_right_px": mm_to_px(bottom_right_mm.reshape(1, 2))[0],
        "left_springline_px": mm_to_px(left_spring_mm.reshape(1, 2))[0],
        "right_springline_px": mm_to_px(right_spring_mm.reshape(1, 2))[0],
        "apex_px": mm_to_px(apex_mm.reshape(1, 2))[0],
        "extra_arch_points_px": mm_to_px(extra_arch_points_mm),
    }
    return ground_truth, px
