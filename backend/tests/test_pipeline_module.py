"""
Tests measurement/pipeline.py (the full detect->measure->annotate chain the
API route calls) end to end, including error paths and the annotated image
output — not just the lower-level modules tested in test_pipeline_e2e.py.
"""

from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import cv2

from measurement import pipeline, marker_detect
from tests.generate_synthetic import make_scene, add_rectangle_opening, add_arch_opening


def _centered_scene(**kwargs):
    """
    Bigger canvas with the marker placed dead-centre, so a full opening
    centred ON the marker (the recommended capture technique) stays fully
    within frame — the smaller default scene (marker off to one side) is
    sized for the marker-detection/homography-only tests in
    test_pipeline_e2e.py, which don't run the pipeline's image-bounds check.
    """
    h_canvas, w_canvas = 5000, 4000
    cx, cy = w_canvas * 0.5, h_canvas * 0.5
    s = (marker_detect.DEFAULT_MARKER_SIZE_MM * 3.0) / 2.0
    dst = np.array(
        [[cx - s, cy - s * 0.95], [cx + s * 1.03, cy - s], [cx + s * 0.97, cy + s], [cx - s * 0.95, cy + s * 1.02]],
        dtype=np.float32,
    )
    return make_scene(canvas_size=(h_canvas, w_canvas), mm_to_px_dst_corners=dst, **kwargs)


def test_process_rectangle_end_to_end():
    canvas, H_true, mm_to_px, draw_marker = _centered_scene()
    true_w, true_h = 900.0, 1200.0
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, offset_mm=(-true_w / 2, true_h / 2))
    draw_marker()

    # Tapped order must be TL, TR, BR, BL — corners_px from add_rectangle_opening
    # is [bottom_left, bottom_right, top_right, top_left] in mm-y-up terms,
    # which in this scene's mm convention (y up = visually up) corresponds to
    # image-pixel TL/TR/BR/BL once we reorder: mm order was
    # (ox,oy)=BL, (ox+w,oy)=BR, (ox+w,oy-h)=TR-in-pixel(top), (ox,oy-h)=TL-in-pixel.
    # i.e. index 3=TL, 2=TR, 1=BR, 0=BL in image terms.
    tapped_order_px = corners_px[[3, 2, 1, 0]]

    result = pipeline.process_rectangle(canvas, tapped_order_px, marker_size_mm=marker_detect.DEFAULT_MARKER_SIZE_MM)
    print(f"[pipeline/rectangle] dims={result.dimensions_mm} confidence={result.confidence_score}/{result.confidence_band} flagged={result.flagged_for_verification}")
    assert result.opening_type == "rectangle"
    assert abs(result.dimensions_mm["width_mm"] - true_w) < 19.0
    assert abs(result.dimensions_mm["height_mm"] - true_h) < 19.0
    assert result.annotated_image_bgr.shape == canvas.shape
    # Annotated image should actually differ from the original (something was drawn).
    assert not np.array_equal(result.annotated_image_bgr, canvas)
    ok, buf = cv2.imencode(".jpg", result.annotated_image_bgr)
    assert ok and len(buf) > 0, "annotated image must encode to a valid JPEG"


def test_process_arch_end_to_end():
    canvas, H_true, mm_to_px, draw_marker = _centered_scene()
    true_springline_w, true_rise, true_jamb_h = 1000.0, 350.0, 900.0
    offset_mm = (-true_springline_w / 2, -(true_jamb_h + true_rise) / 2)  # vertically AND horizontally centred on the marker
    gt, px = add_arch_opening(canvas, mm_to_px, true_springline_w, true_rise, true_jamb_h, offset_mm=offset_mm)
    draw_marker()

    result = pipeline.process_arch(
        canvas,
        px["bottom_left_px"], px["bottom_right_px"],
        px["left_springline_px"], px["right_springline_px"], px["apex_px"],
        px["extra_arch_points_px"],
        marker_size_mm=marker_detect.DEFAULT_MARKER_SIZE_MM,
    )
    print(f"[pipeline/arch] dims={result.dimensions_mm} confidence={result.confidence_score}/{result.confidence_band} flagged={result.flagged_for_verification}")
    assert result.opening_type == "arch"
    assert abs(result.dimensions_mm["springline_width_mm"]["from_direct_points"] - true_springline_w) < 19.0
    assert abs(result.dimensions_mm["rise_mm"]["from_direct_points"] - true_rise) < 19.0
    assert not np.array_equal(result.annotated_image_bgr, canvas)
    ok, buf = cv2.imencode(".jpg", result.annotated_image_bgr)
    assert ok and len(buf) > 0


def test_no_marker_raises_clear_error():
    """A photo with no marker at all should raise MarkerNotFoundError, not crash uninterpretably."""
    blank = np.full((800, 600, 3), 220, dtype=np.uint8)
    try:
        pipeline.process_rectangle(blank, np.array([[10, 10], [500, 10], [500, 700], [10, 700]]))
        assert False, "expected MarkerNotFoundError"
    except pipeline.MarkerNotFoundError as e:
        print(f"[pipeline/no-marker] correctly raised: {e}")


def test_out_of_bounds_points_raise_clear_error():
    canvas, H_true, mm_to_px, draw_marker = make_scene()
    try:
        pipeline.process_rectangle(canvas, np.array([[10, 10], [-50, 10], [500, 700], [10, 700]]))
        assert False, "expected InvalidPointsError"
    except pipeline.InvalidPointsError as e:
        print(f"[pipeline/out-of-bounds] correctly raised: {e}")


if __name__ == "__main__":
    tests = [
        test_process_rectangle_end_to_end,
        test_process_arch_end_to_end,
        test_no_marker_raises_clear_error,
        test_out_of_bounds_points_raise_clear_error,
    ]
    failures = 0
    for t in tests:
        print(f"\n=== {t.__name__} ===")
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception as e:
            failures += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    sys.exit(1 if failures else 0)
