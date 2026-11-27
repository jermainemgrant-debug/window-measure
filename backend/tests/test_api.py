"""
Exercises the actual FastAPI endpoint (routing, upload validation, request
parsing, error responses) via TestClient against a real synthetic photo.

Most tests here must stay hermetic regardless of whether a real backend/.env
with live Supabase credentials happens to exist on the machine running them —
`api.main` calls `load_dotenv()` at import time (see main.py), so a developer's
real .env WILL be picked up by a plain `pytest` run unless a test explicitly
overrides it. `test_measure_rectangle_runs_pipeline_and_fails_cleanly_without_supabase`
forces SUPABASE_URL/SUPABASE_SERVICE_KEY unset via monkeypatch for exactly this
reason — without that, this test would silently start writing a real
"test-job-001" row into the live `jobs` table (and real files into Storage)
every time someone ran the suite with real creds present, which is a data-
pollution bug, not just a flaky assertion.

test_live_supabase_round_trip is the counterpart: it SKIPS unless real
credentials are present (so a fresh clone with no .env still passes cleanly),
and when it does run, it exercises the real endpoint -> real Supabase Storage
+ Postgres, then deletes exactly what it created.
"""

from __future__ import annotations

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.main import app
from api import supabase_client
from api import rate_limit
from measurement import marker_detect
from tests.generate_synthetic import make_scene, add_rectangle_opening

client = TestClient(app)


def _run_live_supabase_tests() -> bool:
    return os.getenv("RUN_LIVE_SUPABASE_TESTS") == "1"


def _centered_rectangle_photo():
    h_canvas, w_canvas = 5000, 4000
    cx, cy = w_canvas * 0.5, h_canvas * 0.5
    s = (marker_detect.DEFAULT_MARKER_SIZE_MM * 3.0) / 2.0
    dst = np.array(
        [[cx - s, cy - s * 0.95], [cx + s * 1.03, cy - s], [cx + s * 0.97, cy + s], [cx - s * 0.95, cy + s * 1.02]],
        dtype=np.float32,
    )
    canvas, H_true, mm_to_px, draw_marker = make_scene(canvas_size=(h_canvas, w_canvas), mm_to_px_dst_corners=dst)
    true_w, true_h = 900.0, 1200.0
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, offset_mm=(-true_w / 2, true_h / 2))
    draw_marker()
    tapped_order_px = corners_px[[3, 2, 1, 0]]  # TL, TR, BR, BL
    ok, buf = cv2.imencode(".jpg", canvas)
    assert ok
    return buf.tobytes(), tapped_order_px


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_job_read_requires_scoped_access_token():
    r = client.get("/api/jobs/00000000-0000-0000-0000-000000000000")
    assert r.status_code == 401


def test_measure_rejects_non_finite_points():
    r = client.post(
        "/api/measure",
        files={"photo": ("test.jpg", b"not an image", "image/jpeg")},
        data={
            "points": json.dumps(
                {
                    "opening_type": "rectangle",
                    "corners": [
                        {"x": 1, "y": 1},
                        {"x": 2, "y": 1},
                        {"x": float("nan"), "y": 2},
                        {"x": 1, "y": 2},
                    ],
                }
            )
        },
    )
    assert r.status_code == 422


def test_measure_rate_limits_requests(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_MAX_REQUESTS", "1")
    monkeypatch.setenv("RATE_LIMIT_WINDOW_SECONDS", "60")
    rate_limit._local_windows.clear()
    payload = json.dumps({"opening_type": "rectangle", "corners": [{"x": 1, "y": 1}] * 4})

    first = client.post(
        "/api/measure",
        files={"photo": ("test.txt", b"not an image", "text/plain")},
        data={"points": payload},
    )
    second = client.post(
        "/api/measure",
        files={"photo": ("test.txt", b"not an image", "text/plain")},
        data={"points": payload},
    )

    assert first.status_code == 415
    assert second.status_code == 429
    rate_limit._local_windows.clear()


def test_measure_rectangle_runs_pipeline_and_fails_cleanly_without_supabase(monkeypatch):
    # Force "unconfigured" regardless of ambient .env (see module docstring) —
    # and clear get_client's lru_cache so a real client cached by an earlier
    # test/process doesn't leak in here.
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_KEY", raising=False)
    supabase_client.get_client.cache_clear()

    photo_bytes, corners_px = _centered_rectangle_photo()
    points_payload = {
        "opening_type": "rectangle",
        "customer_reference": "test-job-001",
        "corners": [{"x": float(p[0]), "y": float(p[1])} for p in corners_px],
    }
    r = client.post(
        "/api/measure",
        files={"photo": ("test.jpg", photo_bytes, "image/jpeg")},
        data={"points": json.dumps(points_payload)},
    )
    print(f"[api/measure] status={r.status_code} body={r.text[:300]}")
    # Pipeline itself should have run successfully (marker detected, dims
    # computed) — the request should fail ONLY at the Supabase persistence
    # step, with a clear 500 "storage not configured" message, not a 422/400
    # that would indicate the CV pipeline itself broke.
    assert r.status_code == 500
    assert r.json()["detail"] == "measurement storage is temporarily unavailable"

    supabase_client.get_client.cache_clear()  # don't leak the unconfigured state into later tests either


@pytest.mark.skipif(
    not _run_live_supabase_tests(),
    reason="set RUN_LIVE_SUPABASE_TESTS=1 to opt into live Supabase tests",
)
def test_live_supabase_round_trip():
    """
    Real endpoint -> real Supabase Storage + Postgres, with real credentials.
    Skipped automatically when no real creds are present (e.g. CI, a fresh
    clone) so the suite stays runnable everywhere; only actually hits the
    network when a developer has real Supabase config in their environment.
    Cleans up exactly the row/files it creates.
    """
    supabase_client.get_client.cache_clear()

    photo_bytes, corners_px = _centered_rectangle_photo()
    points_payload = {
        "opening_type": "rectangle",
        "customer_reference": "pytest-live-round-trip",
        "corners": [{"x": float(p[0]), "y": float(p[1])} for p in corners_px],
    }
    r = client.post(
        "/api/measure",
        files={"photo": ("test.jpg", photo_bytes, "image/jpeg")},
        data={"points": json.dumps(points_payload)},
    )
    print(f"[api/measure/live] status={r.status_code} body={r.text[:300]}")
    assert r.status_code == 200, f"expected a real 200 from a live Supabase round trip, got {r.status_code}: {r.text}"

    body = r.json()
    job_id = body["job_id"]
    assert abs(body["dimensions_mm"]["width_mm"] - 900.0) < 19.0
    assert abs(body["dimensions_mm"]["height_mm"] - 1200.0) < 19.0
    assert body["annotated_image_url"], "expected a real signed URL for the annotated image"
    assert body["original_photo_url"], "expected a real signed URL for the original photo"

    # Confirm GET /api/jobs/{id} reads the same row back for real.
    r2 = client.get(
        f"/api/jobs/{job_id}",
        headers={"X-Job-Access-Token": body["access_token"]},
    )
    assert r2.status_code == 200
    assert r2.json()["customer_reference"] == "pytest-live-round-trip"

    # Clean up: this table/bucket holds real client data going forward, a test
    # run must not leave synthetic rows/files behind in it. The API response
    # only exposes signed URLs, not raw storage paths, so fetch the row
    # directly for its real paths before deleting anything.
    client_sb = supabase_client.get_client()
    row = client_sb.table("jobs").select("original_photo_path, annotated_photo_path").eq("id", job_id).limit(1).execute()
    assert row.data, "expected the row we just created to still be readable"
    paths = [row.data[0]["original_photo_path"], row.data[0]["annotated_photo_path"]]

    client_sb.table("jobs").delete().eq("id", job_id).execute()
    client_sb.storage.from_(supabase_client._bucket_name()).remove(paths)

    # Confirm the cleanup actually worked, not just that the calls didn't throw.
    row_after = client_sb.table("jobs").select("id").eq("id", job_id).execute()
    assert not row_after.data, "job row should be gone after cleanup"


def test_measure_rejects_bad_content_type():
    r = client.post(
        "/api/measure",
        files={"photo": ("test.txt", b"not an image", "text/plain")},
        data={"points": json.dumps({"opening_type": "rectangle", "corners": [{"x": 1, "y": 1}] * 4})},
    )
    print(f"[api/measure/bad-content-type] status={r.status_code} body={r.text[:200]}")
    assert r.status_code == 415


def test_measure_rejects_corrupt_image_bytes_with_valid_content_type():
    """A file lying about being a JPEG (wrong bytes, correct header) must fail decode cleanly, not crash."""
    r = client.post(
        "/api/measure",
        files={"photo": ("test.jpg", b"\xff\xd8\xff\xe0 this is not really a jpeg", "image/jpeg")},
        data={"points": json.dumps({"opening_type": "rectangle", "corners": [{"x": 1, "y": 1}] * 4})},
    )
    print(f"[api/measure/corrupt] status={r.status_code} body={r.text[:200]}")
    assert r.status_code == 400


def test_measure_rejects_oversized_upload(monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_SIZE_MB", "0.001")  # ~1KB limit
    photo_bytes, corners_px = _centered_rectangle_photo()
    assert len(photo_bytes) > 1024, "test photo should exceed the artificially tiny limit"
    r = client.post(
        "/api/measure",
        files={"photo": ("test.jpg", photo_bytes, "image/jpeg")},
        data={"points": json.dumps({"opening_type": "rectangle", "corners": [{"x": 1, "y": 1}] * 4})},
    )
    print(f"[api/measure/oversized] status={r.status_code} body={r.text[:200]}")
    assert r.status_code == 413


def test_measure_rejects_malformed_points_json():
    photo_bytes, _ = _centered_rectangle_photo()
    r = client.post(
        "/api/measure",
        files={"photo": ("test.jpg", photo_bytes, "image/jpeg")},
        data={"points": "not json"},
    )
    print(f"[api/measure/bad-json] status={r.status_code} body={r.text[:200]}")
    assert r.status_code == 400


def test_measure_no_marker_in_photo_returns_422():
    blank = np.full((800, 600, 3), 220, dtype=np.uint8)
    ok, buf = cv2.imencode(".jpg", blank)
    r = client.post(
        "/api/measure",
        files={"photo": ("test.jpg", buf.tobytes(), "image/jpeg")},
        data={"points": json.dumps({
            "opening_type": "rectangle",
            "corners": [{"x": 10, "y": 10}, {"x": 500, "y": 10}, {"x": 500, "y": 700}, {"x": 10, "y": 700}],
        })},
    )
    print(f"[api/measure/no-marker] status={r.status_code} body={r.text[:200]}")
    assert r.status_code == 422


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v", "-s"]))
