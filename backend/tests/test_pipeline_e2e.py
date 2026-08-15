"""
End-to-end pipeline tests against synthetic scenes with known ground truth.
Run directly: `python tests/test_pipeline_e2e.py` (prints actual measured
error per scenario) or via pytest.

Real limitation this test suite discovered and now documents/calibrates
against (see README.md for the full writeup): a single 4-point ArUco-marker
homography is an EXACT fit through only 4 points, so small (0.1-0.8px)
sub-pixel corner-detection noise gets extrapolated into real-world error that
grows with the RATIO of (distance from marker to a tapped point) / (marker's
own printed size) — confirmed resolution-independent across marker sizes.
That finding drove three real changes to the shipped pipeline:
  1. default printed marker size raised to 150mm (marker_detect.py)
  2. confidence.py's distance-based penalty, fit to the measured curve below
  3. the web capture UI instructs centering the marker ON the opening,
     not placing it in a corner
"""

from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import cv2

from measurement import marker_detect, rectify, arch_fit, confidence
from tests.generate_synthetic import make_scene, add_rectangle_opening, add_arch_opening


def _detect_and_build_homography(canvas):
    corners, ids, _rejected = marker_detect.detect_markers(canvas)
    det = marker_detect.select_reference_marker(corners, ids)
    assert det is not None, "marker not detected"
    H = rectify.build_homography(det.corners_px, marker_detect.DEFAULT_MARKER_SIZE_MM)
    return det, H


def test_marker_detection_and_scale_recovery():
    """Marker detected, and pixel->mm homography recovers a KNOWN reference distance correctly."""
    canvas, H_true, mm_to_px, draw_marker = make_scene()
    det, H = _detect_and_build_homography(canvas)

    reproj_err = rectify.homography_reprojection_error_mm(H, det.corners_px)
    assert reproj_err < 0.5, f"homography reprojection error too high: {reproj_err}mm"

    # Known reference: two points 300mm apart (2x marker size), close to the marker.
    p1_mm = np.array([[0.0, 0.0]])
    p2_mm = np.array([[300.0, 0.0]])
    p1_px = mm_to_px(p1_mm)
    p2_px = mm_to_px(p2_mm)
    recovered = rectify.pixels_to_mm(H, np.vstack([p1_px, p2_px]))
    recovered_dist = float(np.linalg.norm(recovered[1] - recovered[0]))
    error_mm = abs(recovered_dist - 300.0)
    print(f"[marker/scale] known 300.00mm reference (2x marker size away) -> recovered {recovered_dist:.2f}mm (error {error_mm:.2f}mm)")
    assert error_mm < 5.0, f"scale recovery error too high: {error_mm}mm"

    angle = rectify.estimate_off_perpendicular_angle_deg(det.corners_px, marker_detect.DEFAULT_MARKER_SIZE_MM, canvas.shape)
    print(f"[marker/angle] estimated off-perpendicular angle: {angle:.1f} deg (scene has mild simulated tilt)")
    assert 0.0 <= angle < 45.0

    print(f"[marker/quality] squareness_error={det.squareness_error:.4f}, side_lengths_px={[round(s,1) for s in det.side_lengths_px]}")


def test_rectangle_dimensions_recovered():
    """
    Marker CENTRED on the opening (the capture instruction this testing
    produced) — a 900x1200mm opening with a 150mm marker held roughly in the
    middle keeps every corner within ~5x the marker's own size, which the
    calibration curve below puts well inside the client tolerance
    (confidence.REASSEMBLY_LINE_MM, corrected 2026-07-27 to 1/4"/6.35mm).
    """
    canvas, H_true, mm_to_px, draw_marker = make_scene()
    true_w, true_h = 900.0, 1200.0
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, offset_mm=(-true_w / 2, true_h / 2))
    draw_marker()  # marker card is physically held up in front of the opening -> always on top in a real photo

    det2, H2 = _detect_and_build_homography(canvas)  # re-detect against final canvas (opening + marker-on-top drawn)

    recovered_mm = rectify.pixels_to_mm(H2, corners_px)
    width_recovered = float(np.linalg.norm(recovered_mm[1] - recovered_mm[0]))
    height_recovered = float(np.linalg.norm(recovered_mm[2] - recovered_mm[1]))

    w_err = abs(width_recovered - true_w)
    h_err = abs(height_recovered - true_h)
    max_dist = float(np.max(np.linalg.norm(corners_mm_true, axis=1)))
    print(f"[rectangle/marker-centred] true 900.0x1200.0mm -> recovered {width_recovered:.1f}x{height_recovered:.1f}mm "
          f"(err {w_err:.2f}mm, {h_err:.2f}mm; farthest corner {max_dist:.0f}mm ~= {max_dist/marker_detect.DEFAULT_MARKER_SIZE_MM:.1f}x marker size)")
    # Real client tolerance (D4, corrected 2026-07-27) is 1/4" = 6.35mm — this
    # is the number that actually matters, not an arbitrary tight lab bound.
    assert w_err < confidence.REASSEMBLY_LINE_MM and h_err < confidence.REASSEMBLY_LINE_MM, \
        f"rectangle dimension error exceeds the client's {confidence.REASSEMBLY_LINE_MM}mm reassembly tolerance: {w_err}, {h_err}"


def test_rectangle_dimensions_marker_far_from_opening():
    """
    DOCUMENTS A REAL, TESTED LIMITATION: single-planar-marker homography
    extrapolation error grows with distance between the marker and the
    tapped points (see module docstring) — real, but smaller than an earlier
    version of this pipeline measured, thanks to the white-margin marker
    card fix (see confidence._marker_distance_penalty_mm's calibration
    comment). At a genuinely bad-technique distance (marker ~4m from the
    opening — a different part of a large room, not "off to one side of the
    same window"), error does grow past the client's reassembly tolerance
    margin, and the confidence score should catch it even though every other
    capture signal (blur, angle, marker squareness) is clean.
    """
    canvas, H_true, mm_to_px, draw_marker = make_scene()
    true_w, true_h = 900.0, 1200.0
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, offset_mm=(4000.0, -50.0))
    det, H = _detect_and_build_homography(canvas)
    recovered_mm = rectify.pixels_to_mm(H, corners_px)
    per_corner_err = np.linalg.norm(recovered_mm - corners_mm_true, axis=1)
    max_dist_from_marker = float(np.max(np.linalg.norm(corners_mm_true, axis=1)))
    print(f"[rectangle/marker-far] max per-corner error {per_corner_err.max():.1f}mm at opening ~{max_dist_from_marker:.0f}mm from marker "
          f"({max_dist_from_marker/marker_detect.DEFAULT_MARKER_SIZE_MM:.1f}x marker size, marker={marker_detect.DEFAULT_MARKER_SIZE_MM:.0f}mm)")

    result = confidence.compute_confidence(
        squareness_error=0.01, off_perpendicular_deg=5.0, blur_score=200.0,
        marker_side_px=float(np.mean(det.side_lengths_px)), image_width_px=canvas.shape[1],
        max_point_distance_from_marker_mm=max_dist_from_marker,
        marker_size_mm=marker_detect.DEFAULT_MARKER_SIZE_MM,
    )
    print(f"[rectangle/marker-far] confidence flagged={result.flagged_for_verification} band={result.band} "
          f"est_error={result.estimated_error_budget_mm}mm reasons={result.reasons}")
    # The point of this test: an otherwise-clean capture at this distance
    # should get flagged, because the error is real (demonstrated above) even
    # though every other signal (blur, angle, squareness) looks fine.
    assert result.flagged_for_verification, "far-from-marker capture should be flagged even with otherwise clean signals"
    assert per_corner_err.max() > confidence.FLAG_THRESHOLD_MM, "sanity check: this scenario should actually have real error above the flag threshold"


def test_rectangle_dimensions_marker_off_to_one_side_still_in_tolerance():
    """
    Marker placed off to one side of the SAME window (not centred, not
    metres away — a realistic "didn't quite follow the centring instruction"
    case) still lands inside the client's reassembly tolerance, but only
    just: measured error here is ~5.7mm against a 6.35mm (1/4") line, ~0.65mm
    of margin (found 2026-07-27 when the tolerance was corrected from 3/4" to
    1/4" — under the old 19mm line this same 5.7mm was comfortably inside,
    not a near-miss). confidence.py's own estimated error budget for this
    same capture is only ~3.1mm — a real calibration gap, not just a thin
    margin, flagged in that module's docstring. Treat this test as
    documenting a real risk area, not a clean pass.
    """
    canvas, H_true, mm_to_px, draw_marker = make_scene()
    true_w, true_h = 900.0, 1200.0
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, offset_mm=(600.0, -50.0))
    det, H = _detect_and_build_homography(canvas)
    recovered_mm = rectify.pixels_to_mm(H, corners_px)
    per_corner_err = np.linalg.norm(recovered_mm - corners_mm_true, axis=1)
    max_dist_from_marker = float(np.max(np.linalg.norm(corners_mm_true, axis=1)))
    print(f"[rectangle/marker-off-side] max per-corner error {per_corner_err.max():.1f}mm at ~{max_dist_from_marker/marker_detect.DEFAULT_MARKER_SIZE_MM:.1f}x marker size away")
    assert per_corner_err.max() < confidence.REASSEMBLY_LINE_MM, \
        f"off-to-one-side placement exceeded the {confidence.REASSEMBLY_LINE_MM}mm client tolerance: {per_corner_err.max()}mm"


def test_rectangle_dimensions_with_tap_jitter():
    """Marker centred on the opening (recommended technique) + human tap imprecision (+/-2px)."""
    canvas, H_true, mm_to_px, draw_marker = make_scene(tap_jitter_px=2.0, seed=42)
    true_w, true_h = 850.0, 1400.0
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, offset_mm=(-true_w / 2, true_h / 2))
    draw_marker()
    det, H = _detect_and_build_homography(canvas)

    recovered_mm = rectify.pixels_to_mm(H, corners_px)
    width_recovered = float(np.linalg.norm(recovered_mm[1] - recovered_mm[0]))
    height_recovered = float(np.linalg.norm(recovered_mm[2] - recovered_mm[1]))
    w_err = abs(width_recovered - true_w)
    h_err = abs(height_recovered - true_h)
    print(f"[rectangle+jitter/centred] true 850.0x1400.0mm -> recovered {width_recovered:.1f}x{height_recovered:.1f}mm "
          f"(err {w_err:.2f}mm, {h_err:.2f}mm) with 2px tap jitter")
    assert w_err < confidence.REASSEMBLY_LINE_MM and h_err < confidence.REASSEMBLY_LINE_MM, \
        f"rectangle+jitter dimension error exceeds the client's {confidence.REASSEMBLY_LINE_MM}mm tolerance: {w_err}, {h_err}"


def test_arch_dimensions_recovered():
    """Marker centred roughly in the middle of the arch opening (same recommended technique)."""
    canvas, H_true, mm_to_px, draw_marker = make_scene()
    true_springline_w = 1000.0
    true_rise = 350.0
    true_jamb_h = 900.0
    offset_mm = (-true_springline_w / 2, true_jamb_h / 2)  # marker origin near opening's rough centre
    gt, px = add_arch_opening(canvas, mm_to_px, true_springline_w, true_rise, true_jamb_h, offset_mm=offset_mm)
    draw_marker()

    det, H = _detect_and_build_homography(canvas)

    bl = rectify.pixels_to_mm(H, px["bottom_left_px"].reshape(1, 2))[0]
    br = rectify.pixels_to_mm(H, px["bottom_right_px"].reshape(1, 2))[0]
    ls = rectify.pixels_to_mm(H, px["left_springline_px"].reshape(1, 2))[0]
    rs = rectify.pixels_to_mm(H, px["right_springline_px"].reshape(1, 2))[0]
    ap = rectify.pixels_to_mm(H, px["apex_px"].reshape(1, 2))[0]
    extra = rectify.pixels_to_mm(H, px["extra_arch_points_px"])

    dims = arch_fit.compute_dimensions(bl, br, ls, rs, ap, extra)

    r_err_circle = abs(dims.radius_mm["from_circle_fit"] - gt["true_radius_mm"])
    r_err_direct = abs(dims.radius_mm["from_direct_points"] - gt["true_radius_mm"])
    sw_err_circle = abs(dims.springline_width_mm["from_circle_fit"] - gt["true_springline_width_mm"])
    sw_err_direct = abs(dims.springline_width_mm["from_direct_points"] - gt["true_springline_width_mm"])
    rise_err_circle = abs(dims.rise_mm["from_circle_fit"] - gt["true_rise_mm"])
    rise_err_direct = abs(dims.rise_mm["from_direct_points"] - gt["true_rise_mm"])
    jamb_err = abs(dims.jamb_height_mm - gt["true_jamb_height_mm"])

    print(f"[arch] true radius={gt['true_radius_mm']:.1f}mm  circle_fit={dims.radius_mm['from_circle_fit']:.1f}mm (err {r_err_circle:.2f})  direct={dims.radius_mm['from_direct_points']:.1f}mm (err {r_err_direct:.2f})")
    print(f"[arch] true springline_width={gt['true_springline_width_mm']:.1f}mm  circle_fit={dims.springline_width_mm['from_circle_fit']:.1f}mm (err {sw_err_circle:.2f})  direct={dims.springline_width_mm['from_direct_points']:.1f}mm (err {sw_err_direct:.2f})")
    print(f"[arch] true rise={gt['true_rise_mm']:.1f}mm  circle_fit={dims.rise_mm['from_circle_fit']:.1f}mm (err {rise_err_circle:.2f})  direct={dims.rise_mm['from_direct_points']:.1f}mm (err {rise_err_direct:.2f})")
    print(f"[arch] true jamb_height={gt['true_jamb_height_mm']:.1f}mm  recovered={dims.jamb_height_mm:.1f}mm (err {jamb_err:.2f})")
    print(f"[arch] circle-fit RMS residual={dims.circle_fit.rms_residual_mm:.3f}mm, max cross-check discrepancy={dims.max_cross_check_discrepancy_mm:.2f}mm, used_fallback={dims.used_fallback}")

    # Corrected 2026-07-27: tolerance is 1/4" (6.35mm), not 3/4" (19mm).
    # jamb_height in particular now runs at ~5.8mm — under 1mm of margin
    # below this line, a real risk area worth flagging, not a comfortable
    # pass the way it was under the old 19mm line.
    for label, err in [("radius(circle)", r_err_circle), ("radius(direct)", r_err_direct),
                        ("springline(circle)", sw_err_circle), ("springline(direct)", sw_err_direct),
                        ("rise(circle)", rise_err_circle), ("rise(direct)", rise_err_direct),
                        ("jamb", jamb_err)]:
        assert err < confidence.REASSEMBLY_LINE_MM, \
            f"{label} error exceeds the client's {confidence.REASSEMBLY_LINE_MM}mm tolerance: {err}mm"
    # Cross-check discrepancy between the two independent computation paths
    # should itself be small when the underlying capture is accurate — this
    # is the internal-consistency check the plan calls for.
    assert dims.max_cross_check_discrepancy_mm < confidence.REASSEMBLY_LINE_MM, \
        f"circle-fit vs direct cross-check discrepancy too high: {dims.max_cross_check_discrepancy_mm}mm"


def test_confidence_scoring_flags_bad_capture():
    """
    A deliberately bad capture (steep angle + blur) should score lower / flag vs. a clean one.

    SIGNIFICANT FINDING (2026-07-27, tolerance corrected from 3/4" to 1/4"):
    the "good" scenario below is a genuinely clean, well-executed capture —
    make_scene()'s baseline mild simulated tilt (~3 deg), normal blur, decent
    marker size — with NO marker-far-from-opening penalty even applied. Its
    estimated error budget is ~5.0mm. Under the OLD 19mm/10.0mm-flag-
    threshold regime that was comfortably "high confidence, not flagged".
    Under the corrected 6.35mm line (FLAG_THRESHOLD_MM=3.5), this same clean
    capture now gets flagged for on-site verification.

    This means: at 1/4" tolerance, baseline real-world capture noise alone
    (a few degrees of unavoidable hand-tilt, ordinary phone-camera blur) is
    enough to trip the flag on an otherwise well-executed job — not just
    genuinely bad captures. As currently built (single planar marker, no
    ARCore depth cross-validation — that's still-unbuilt Phase 2 per
    confidence.py's module docstring), this technique likely cannot reliably
    clear 1/4" without flagging most real jobs for on-site verification,
    which works against the app's core premise (skip the site visit). This
    is flagged here as a real open product question, not fixed by further
    threshold tuning -- see the report back to Xham.
    """
    canvas_good, _, mm_to_px_good, _ = make_scene()
    det_good, H_good = _detect_and_build_homography(canvas_good)
    blur_good = confidence.image_blur_score(canvas_good)
    angle_good = rectify.estimate_off_perpendicular_angle_deg(det_good.corners_px, marker_detect.DEFAULT_MARKER_SIZE_MM, canvas_good.shape)
    result_good = confidence.compute_confidence(
        squareness_error=det_good.squareness_error,
        off_perpendicular_deg=angle_good,
        blur_score=blur_good,
        marker_side_px=float(np.mean(det_good.side_lengths_px)),
        image_width_px=canvas_good.shape[1],
    )
    print(f"[confidence/good] score={result_good.score_0_100} band={result_good.band} est_error={result_good.estimated_error_budget_mm}mm flagged={result_good.flagged_for_verification}")

    # Bad capture: steep tilt (very skewed dst corners) + blur applied to the canvas.
    h_canvas, w_canvas = 4000, 3000
    cx, cy = w_canvas * 0.22, h_canvas * 0.58
    s = (marker_detect.DEFAULT_MARKER_SIZE_MM * 3.0) / 2.0
    steep_dst = np.array(
        [[cx - s * 0.4, cy - s * 1.3], [cx + s * 1.3, cy - s * 0.5], [cx + s * 0.7, cy + s], [cx - s * 0.9, cy + s * 1.1]],
        dtype=np.float32,
    )
    canvas_bad, _, _, _ = make_scene(mm_to_px_dst_corners=steep_dst)
    canvas_bad = cv2.GaussianBlur(canvas_bad, (25, 25), 12)
    corners_bad, ids_bad, _ = marker_detect.detect_markers(canvas_bad)
    det_bad = marker_detect.select_reference_marker(corners_bad, ids_bad)
    if det_bad is None:
        print("[confidence/bad] marker not detected at all under heavy blur+tilt (itself a valid 'reject and ask to reshoot' outcome)")
        return
    blur_bad = confidence.image_blur_score(canvas_bad)
    angle_bad = rectify.estimate_off_perpendicular_angle_deg(det_bad.corners_px, marker_detect.DEFAULT_MARKER_SIZE_MM, canvas_bad.shape)
    result_bad = confidence.compute_confidence(
        squareness_error=det_bad.squareness_error,
        off_perpendicular_deg=angle_bad,
        blur_score=blur_bad,
        marker_side_px=float(np.mean(det_bad.side_lengths_px)),
        image_width_px=canvas_bad.shape[1],
    )
    print(f"[confidence/bad] score={result_bad.score_0_100} band={result_bad.band} est_error={result_bad.estimated_error_budget_mm}mm flagged={result_bad.flagged_for_verification} reasons={result_bad.reasons}")

    assert result_bad.score_0_100 < result_good.score_0_100, "bad capture should score lower than good capture"
    # Was `assert not result_good.flagged_for_verification` before the 2026-07-27
    # tolerance correction. Now genuinely flips to True for this same clean
    # scenario -- see the docstring above. Asserting the new reality
    # explicitly (not silently) so this stays a documented, intentional
    # finding rather than a mysterious future regression.
    assert result_good.flagged_for_verification, (
        "expected under the corrected 1/4\" tolerance: even a clean capture's baseline "
        "error estimate now exceeds the flag threshold -- see this test's docstring"
    )


if __name__ == "__main__":
    tests = [
        test_marker_detection_and_scale_recovery,
        test_rectangle_dimensions_recovered,
        test_rectangle_dimensions_marker_far_from_opening,
        test_rectangle_dimensions_marker_off_to_one_side_still_in_tolerance,
        test_rectangle_dimensions_with_tap_jitter,
        test_arch_dimensions_recovered,
        test_confidence_scoring_flags_bad_capture,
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
