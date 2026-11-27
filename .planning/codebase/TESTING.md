# Testing Patterns

**Analysis Date:** 2026-08-21

## Test Framework

**Runner:**
- pytest (no version pinned in `requirements.txt`, installed in `.venv`)
- No pytest config file (`pytest.ini`, `pyproject.toml`) detected

**Assertion Library:**
- Standard `assert` statements (pytest native)

**Run Commands:**
```bash
# Activate virtual environment first
source backend/.venv/bin/activate  # Linux/Mac
backend\.venv\Scripts\activate      # Windows

# Run all tests
pytest backend/tests/

# Run specific test file
pytest backend/tests/test_api.py

# Verbose output with print statements
pytest backend/tests/test_pipeline_e2e.py -v -s

# Run as script (standalone mode)
python backend/tests/test_pipeline_e2e.py
python backend/tests/test_pipeline_module.py
```

## Test File Organization

**Location:**
- All tests in `backend/tests/` directory (separate from source)

**Naming:**
- `test_*.py` pattern (pytest discovery convention)
- `test_api.py` - FastAPI endpoint tests
- `test_pipeline_e2e.py` - End-to-end CV pipeline tests with synthetic data
- `test_pipeline_module.py` - Module-level integration tests
- `generate_synthetic.py` - Test fixtures and synthetic scene generator (not a test file)

**Structure:**
```
backend/tests/
├── __init__.py              # Empty package marker
├── test_api.py              # HTTP endpoint tests (8 test functions)
├── test_pipeline_e2e.py     # CV algorithm tests (7 test functions)
├── test_pipeline_module.py  # Module integration tests (4 test functions)
└── generate_synthetic.py    # Fixture generator for synthetic marker scenes
```

## Test Structure

**Suite Organization:**

**Standalone runnable tests:**
```python
if __name__ == "__main__":
    tests = [
        test_marker_detection_and_scale_recovery,
        test_rectangle_dimensions_recovered,
        test_arch_dimensions_recovered,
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
```

**pytest-compatible functions:**
```python
def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}

def test_measure_rectangle_runs_pipeline_and_fails_cleanly_without_supabase(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_KEY", raising=False)
    supabase_client.get_client.cache_clear()

    photo_bytes, corners_px = _centered_rectangle_photo()
    r = client.post("/api/measure", files={"photo": ...}, data={"points": ...})

    assert r.status_code == 500
    assert "storage not configured" in r.json()["detail"]
```

**Patterns:**
- Arrange-Act-Assert structure
- Helper functions for test data generation (`_centered_rectangle_photo()`, `_centered_scene()`)
- Verbose print statements for debugging (`print(f"[test-name] result={...}")`)
- Early assertions with descriptive messages

## Mocking

**Framework:** pytest `monkeypatch` fixture (built-in)

**Patterns:**

**Environment variable mocking:**
```python
def test_measure_rectangle_runs_pipeline_and_fails_cleanly_without_supabase(monkeypatch):
    # Force "unconfigured" regardless of ambient .env
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_KEY", raising=False)
    supabase_client.get_client.cache_clear()  # Clear lru_cache
```

**Size limit mocking:**
```python
def test_measure_rejects_oversized_upload(monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_SIZE_MB", "0.001")  # ~1KB limit
    assert len(photo_bytes) > 1024, "test photo should exceed the artificially tiny limit"
```

**What to Mock:**
- Environment variables for hermetic testing
- External service configs (Supabase) when testing pipeline logic in isolation
- Size/timeout limits to force error paths

**What NOT to Mock:**
- CV pipeline logic (tested against real synthetic images)
- FastAPI framework (use `TestClient` instead)
- OpenCV functions (real image processing verified)

## Fixtures and Factories

**Test Data Generation:**

**Synthetic scene generator (`generate_synthetic.py`):**
```python
def make_scene(
    canvas_size: tuple[int, int] = (4000, 3000),
    mm_to_px_dst_corners: np.ndarray | None = None,
    tap_jitter_px: float = 0.0,
    seed: int | None = None,
):
    """
    Generate synthetic photo with ArUco marker at known position.
    Returns (canvas, H_true, mm_to_px_function, draw_marker_function).
    """
```

**Rectangle fixture:**
```python
def _centered_rectangle_photo():
    h_canvas, w_canvas = 5000, 4000
    cx, cy = w_canvas * 0.5, h_canvas * 0.5
    s = (marker_detect.DEFAULT_MARKER_SIZE_MM * 3.0) / 2.0
    dst = np.array([[cx - s, cy - s * 0.95], ...], dtype=np.float32)
    canvas, H_true, mm_to_px, draw_marker = make_scene(canvas_size=(h_canvas, w_canvas), mm_to_px_dst_corners=dst)
    true_w, true_h = 900.0, 1200.0
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, offset_mm=(-true_w / 2, true_h / 2))
    draw_marker()
    ok, buf = cv2.imencode(".jpg", canvas)
    return buf.tobytes(), corners_px
```

**Location:**
- Test data generators in `backend/tests/generate_synthetic.py`
- Helper functions prefixed with `_` in test files
- No separate `fixtures/` directory
- No `conftest.py` (no shared pytest fixtures)

## Coverage

**Requirements:** None enforced (no coverage tool detected)

**View Coverage:**
```bash
# Not configured - would need:
pip install pytest-cov
pytest --cov=backend --cov-report=html
```

**Manual coverage tracking via test names:**
- `test_marker_detection_and_scale_recovery` - Marker detection + homography
- `test_rectangle_dimensions_recovered` - Rectangle measurement accuracy
- `test_arch_dimensions_recovered` - Arch measurement accuracy
- `test_confidence_scoring_flags_bad_capture` - Confidence scoring logic
- `test_no_marker_raises_clear_error` - Error handling (no marker)
- `test_out_of_bounds_points_raise_clear_error` - Error handling (invalid points)
- `test_measure_rejects_bad_content_type` - Upload validation
- `test_measure_rejects_corrupt_image_bytes_with_valid_content_type` - Decode failures
- `test_measure_rejects_oversized_upload` - Size limit enforcement

## Test Types

**Unit Tests:**
- None pure unit tests (all tests exercise multiple modules)

**Integration Tests:**
- `test_pipeline_module.py` - Tests `pipeline.py` calling multiple CV modules
- `test_pipeline_e2e.py` - Tests full CV pipeline (marker_detect → rectify → arch_fit → confidence)
- Coverage: ArUco detection, homography, dimension calculation, confidence scoring

**API Tests:**
- `test_api.py` - Tests FastAPI endpoints via `TestClient`
- Coverage: HTTP routing, upload validation, error responses, Supabase integration

**E2E Tests:**
- `test_live_supabase_round_trip()` - Real Supabase Storage + Postgres round trip
- Skipped automatically when no credentials present (`@pytest.mark.skipif`)
- Cleanup: deletes test rows/files after execution

## Common Patterns

**Async Testing:**
```python
# API endpoints are async, but TestClient handles it
@router.post("/measure", response_model=MeasureResponse)
async def measure(photo: UploadFile = File(...), points: str = Form(...)):
    ...

# Test using synchronous TestClient (no async/await needed)
def test_health():
    r = client.get("/health")
    assert r.status_code == 200
```

**Error Testing:**
```python
def test_no_marker_raises_clear_error():
    blank = np.full((800, 600, 3), 220, dtype=np.uint8)
    try:
        pipeline.process_rectangle(blank, corners)
        assert False, "expected MarkerNotFoundError"
    except pipeline.MarkerNotFoundError as e:
        print(f"[pipeline/no-marker] correctly raised: {e}")
```

**Ground-truth validation (synthetic tests):**
```python
def test_rectangle_dimensions_recovered():
    canvas, H_true, mm_to_px, draw_marker = make_scene()
    true_w, true_h = 900.0, 1200.0  # Known ground truth
    corners_mm_true, corners_px = add_rectangle_opening(canvas, mm_to_px, true_w, true_h, ...)

    # Run pipeline
    det, H = _detect_and_build_homography(canvas)
    recovered_mm = rectify.pixels_to_mm(H, corners_px)
    width_recovered = float(np.linalg.norm(recovered_mm[1] - recovered_mm[0]))
    height_recovered = float(np.linalg.norm(recovered_mm[2] - recovered_mm[1]))

    # Validate against tolerance
    w_err = abs(width_recovered - true_w)
    h_err = abs(height_recovered - true_h)
    assert w_err < confidence.REASSEMBLY_LINE_MM  # 6.35mm tolerance
    assert h_err < confidence.REASSEMBLY_LINE_MM
```

**Skip conditions:**
```python
def _has_real_supabase_creds() -> bool:
    return bool(os.getenv("SUPABASE_URL")) and bool(os.getenv("SUPABASE_SERVICE_KEY"))

@pytest.mark.skipif(not _has_real_supabase_creds(), reason="no live SUPABASE_URL/SUPABASE_SERVICE_KEY")
def test_live_supabase_round_trip():
    """Only runs when real credentials present (developer env, not CI)"""
    ...
```

**Cleanup in live tests:**
```python
def test_live_supabase_round_trip():
    # Create test data
    r = client.post("/api/measure", ...)
    job_id = r.json()["job_id"]

    # Fetch storage paths before cleanup
    row = client_sb.table("jobs").select("original_photo_path, annotated_photo_path").eq("id", job_id).execute()
    paths = [row.data[0]["original_photo_path"], row.data[0]["annotated_photo_path"]]

    # Clean up exactly what was created
    client_sb.table("jobs").delete().eq("id", job_id).execute()
    client_sb.storage.from_("window-measure-photos").remove(paths)

    # Verify cleanup succeeded
    row_after = client_sb.table("jobs").select("id").eq("id", job_id).execute()
    assert not row_after.data, "job row should be gone after cleanup"
```

## Test Documentation

**Embedded findings in test docstrings:**
```python
def test_rectangle_dimensions_marker_off_to_one_side_still_in_tolerance():
    """
    Marker placed off to one side of the SAME window (not centred, not
    metres away — a realistic "didn't quite follow the centring instruction"
    case) still lands inside the client's reassembly tolerance, but only
    just: measured error here is ~5.7mm against a 6.35mm (1/4") line, ~0.65mm
    of margin (found 2026-07-27 when the tolerance was corrected from 3/4" to
    1/4" — under the old 19mm line this same 5.7mm was comfortably inside,
    not a near-miss). Treat this test as documenting a real risk area.
    """
```

**Known limitations documented in test module:**
```python
"""
Real limitation this test suite discovered and now documents/calibrates
against: a single 4-point ArUco-marker homography is an EXACT fit through
only 4 points, so sub-pixel corner-detection noise gets extrapolated into
real-world error that grows with distance from marker.

That finding drove three real changes to the shipped pipeline:
  1. default printed marker size raised to 150mm (marker_detect.py)
  2. confidence.py's distance-based penalty
  3. the web capture UI instructs centering the marker ON the opening
"""
```

## Testing Gaps

**Not tested:**
- No frontend tests (web client interaction)
- No load/stress testing
- No performance benchmarks
- No mutation testing
- No security penetration testing (manual review only)

**Hermetic vs. live split:**
- Most tests hermetic (no network, no real credentials)
- One optional live test (`test_live_supabase_round_trip`) skipped by default
- Tests must work on fresh clone with no `.env`

---

*Testing analysis: 2026-08-21*
