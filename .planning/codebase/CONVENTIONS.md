# Coding Conventions

**Analysis Date:** 2026-08-21

## Naming Patterns

**Files:**
- Module files: `snake_case.py` (e.g., `marker_detect.py`, `supabase_client.py`)
- Test files: `test_*.py` (e.g., `test_pipeline_e2e.py`, `test_api.py`)
- Helper modules: `generate_synthetic.py`, `annotate.py`

**Functions:**
- `snake_case` for all functions (e.g., `detect_markers()`, `build_homography()`, `process_rectangle()`)
- Private functions: prefix with underscore `_squareness_error()`, `_validate_points_in_bounds()`
- Test functions: `test_*` prefix (pytest convention)

**Variables:**
- `snake_case` for local variables: `marker_size_mm`, `corners_px`, `blur_score`
- Constants: `SCREAMING_SNAKE_CASE` (e.g., `DEFAULT_MARKER_SIZE_MM`, `FLAG_THRESHOLD_MM`, `REASSEMBLY_LINE_MM`)
- Private module-level: `_bucket_name`, `_origins`

**Types:**
- Classes: `PascalCase` (e.g., `MarkerDetection`, `Homography`, `MeasurementResult`)
- Dataclasses preferred over plain classes (using `@dataclass` decorator)
- Pydantic models: `PascalCase` (e.g., `MeasureRequest`, `MeasureResponse`, `Point`)

## Code Style

**Formatting:**
- No automated formatter detected (no `.prettierrc`, `.black`, or `pyproject.toml` config)
- Indentation: 4 spaces (Python standard)
- Line length: ~80-100 characters observed in practice
- Blank lines: 2 between top-level definitions, 1 between methods

**Linting:**
- No linter config detected (no `.pylintrc`, `.flake8`, `pyproject.toml`)
- Code follows PEP 8 conventions by observation

## Import Organization

**Order:**
1. `from __future__ import annotations` (always first when present)
2. Standard library imports (`os`, `sys`, `json`, `uuid`, `datetime`)
3. Third-party imports (`cv2`, `numpy`, `fastapi`, `pydantic`, `pytest`, `supabase`)
4. Local module imports (`from api import ...`, `from measurement import ...`, `from tests import ...`)

**Absolute imports preferred:**
```python
# Explicit absolute imports for each module (not combined)
from measurement import marker_detect
from measurement import rectify
from measurement import arch_fit
from measurement import confidence
from measurement import annotate
```

**Why:** Vercel Python bundler traces imports statically. Combined relative imports (`from . import marker_detect, rectify, ...`) silently dropped modules from deployment bundle (real incident 2026-07-26).

**Path Aliases:**
- None detected. Uses relative package imports (`from api.routes import measure`)

## Error Handling

**Patterns:**

**Custom exceptions for domain errors:**
```python
class MarkerNotFoundError(Exception):
    """No usable reference marker detected in the uploaded photo."""

class InvalidPointsError(Exception):
    """Tapped points are malformed, out of image bounds, or geometrically invalid."""

class SupabaseNotConfiguredError(Exception):
    """SUPABASE_URL / SUPABASE_SERVICE_KEY missing from the environment."""
```

**HTTP error mapping in API routes:**
```python
try:
    result = pipeline.process_rectangle(image_bgr, corners_px, marker_size_mm=marker_size_mm)
except pipeline.MarkerNotFoundError as e:
    raise HTTPException(status_code=422, detail=str(e))
except pipeline.InvalidPointsError as e:
    raise HTTPException(status_code=422, detail=str(e))
```

**Validation before processing:**
```python
def _validate_points_in_bounds(points_px: np.ndarray, image_shape: tuple[int, int]):
    h, w = image_shape[:2]
    pts = np.asarray(points_px, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[1] != 2:
        raise InvalidPointsError("tapped points must be an array of [x, y] pixel pairs")
    if np.any(pts[:, 0] < 0) or np.any(pts[:, 0] > w) or np.any(pts[:, 1] < 0) or np.any(pts[:, 1] > h):
        raise InvalidPointsError("one or more tapped points fall outside the photo's bounds")
```

**Graceful degradation:**
```python
if under_sqrt >= 0 and circle.r > 0:
    # Normal path: compute arc from circle fit
    angles = np.linspace(apex_angle - half_angle, apex_angle + half_angle, 30)
    curve_mm = np.stack([circle.cx + circle.r * np.cos(angles), circle.cy + circle.r * np.sin(angles)], axis=1)
else:
    # Fallback: circle fit degenerate, use straight line through points
    curve_px_h = np.vstack([left_springline_px, apex_px, right_springline_px])
```

## Type Hints

**Usage:** Extensive throughout codebase

**Function signatures:**
```python
def detect_markers(
    image_bgr: np.ndarray,
    dictionary_id: int = DEFAULT_DICTIONARY,
) -> tuple[list[np.ndarray], np.ndarray | None, list[np.ndarray]]:
```

**Return types always specified:**
```python
def pixels_to_mm(homography: Homography, points_px: np.ndarray) -> np.ndarray:
```

**Optional types:**
```python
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
```

**Dataclass types:**
```python
@dataclass
class MarkerDetection:
    marker_id: int
    corners_px: np.ndarray  # shape (4, 2), order: TL, TR, BR, BL
    squareness_error: float  # 0 = perfect square, higher = more distorted
    side_lengths_px: tuple[float, float, float, float]
```

**Pydantic validation:**
```python
class MeasureRequest(BaseModel):
    opening_type: Literal["rectangle", "arch"]
    customer_reference: Optional[str] = Field(default=None, max_length=200)
    marker_size_mm: Optional[float] = None
    corners: Optional[list[Point]] = None
```

## Environment Configuration

**Loading:**
```python
from dotenv import load_dotenv

# Must run before any module reads os.getenv (import-time side effects)
load_dotenv(override=False)  # Real env vars win over .env
```

**Access pattern:**
```python
# With defaults
max_bytes = int(float(os.getenv("MAX_UPLOAD_SIZE_MB", "15")) * 1024 * 1024)
marker_size_mm = req.marker_size_mm or float(os.getenv("MARKER_SIZE_MM", marker_detect.DEFAULT_MARKER_SIZE_MM))

# Required vars (raise if missing)
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_KEY")
if not url or not key:
    raise SupabaseNotConfiguredError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
```

## Comments

**When to Comment:**
- Module-level docstrings: Always (every `.py` file has one)
- Complex algorithms: Detailed docstrings explaining the math/CV approach
- Edge cases: Inline comments for fallback logic
- Known limitations: Documented in module docstrings

**Docstring style:**
```python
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
```

**Inline comments for important details:**
```python
# 150mm (not a business-card-sized marker) is a deliberate, test-driven
# choice. Synthetic testing (backend/tests/test_pipeline_e2e.py) found that
# for a single 4-point marker homography, error at a tapped point grows with
# the RATIO of (distance from marker to point) / (marker's own real size),
# NOT with pixel resolution
DEFAULT_MARKER_SIZE_MM = 150.0
```

**Security comments:**
```python
# Upload handling is deliberately strict (file upload endpoints are a common
# injection/DoS vector — this repo's pre-ship quality gate calls this out
# explicitly):
#   - content-type is checked against an allowlist
#   - size is capped BEFORE the full body is buffered
#   - the image is decoded with cv2.imdecode (can't execute anything)
```

## Function Design

**Size:** Functions range from 5-80 lines. Complex functions broken into helper functions (e.g., `_validate_points_in_bounds`, `_detect_and_calibrate`).

**Parameters:**
- Named parameters preferred over positional
- Defaults for optional config (`marker_size_mm`, `assumed_fov_deg`)
- Type hints always included

**Return Values:**
- Explicit return types
- Dataclasses for multi-value returns (not tuples)
- Exceptions for error paths (not `None` returns)

**Example:**
```python
def _detect_and_calibrate(image_bgr: np.ndarray, marker_size_mm: float):
    corners, ids, _rejected = marker_detect.detect_markers(image_bgr)
    det = marker_detect.select_reference_marker(corners, ids)
    if det is None:
        raise MarkerNotFoundError(
            "no reference marker detected in the photo — make sure the printed marker card is fully visible, "
            "well-lit, and not blurry, then retake"
        )
    H = rectify.build_homography(det.corners_px, marker_size_mm)
    return det, H
```

## Module Design

**Exports:**
- No `__all__` declarations
- Public API: anything without leading underscore
- Private helpers: leading underscore

**Package structure:**
```
backend/
├── api/
│   ├── __init__.py          # Empty
│   ├── main.py              # FastAPI app + CORS
│   ├── routes/
│   │   ├── __init__.py      # Empty
│   │   └── measure.py       # POST /api/measure endpoint
│   ├── schemas.py           # Pydantic models
│   └── supabase_client.py   # Storage + DB wrapper
├── measurement/
│   ├── __init__.py          # Empty
│   ├── pipeline.py          # High-level process_rectangle/process_arch
│   ├── marker_detect.py     # ArUco detection
│   ├── rectify.py           # Homography + perspective correction
│   ├── arch_fit.py          # Circle fitting for arches
│   ├── confidence.py        # Scoring and flagging logic
│   └── annotate.py          # Overlay drawing
└── tests/
    ├── __init__.py          # Empty
    ├── test_api.py          # FastAPI endpoint tests
    ├── test_pipeline_e2e.py # End-to-end CV pipeline tests
    ├── test_pipeline_module.py  # Module integration tests
    └── generate_synthetic.py   # Test fixtures
```

**Barrel Files:** Not used. Each module imported explicitly.

## Security Conventions

**API key handling:**
```python
# NEVER expose service-role keys in code or .env.example
# Real keys only in .env (gitignored)
# Placeholders in .env.example:
SUPABASE_URL=YOUR-PROJECT-URL-HERE
SUPABASE_SERVICE_KEY=YOUR-SERVICE-KEY-HERE
```

**Input validation:**
```python
# Content-type allowlist (not file extension)
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}

# Size limit enforced during streaming (before buffering full body)
max_bytes = _max_upload_bytes()
while True:
    chunk = await photo.read(1024 * 1024)
    total += len(chunk)
    if total > max_bytes:
        raise HTTPException(status_code=413, detail=f"photo exceeds {max_bytes // (1024*1024)}MB limit")
```

**No user input in paths:**
```python
# UUID-based paths, not user-controlled strings
job_id = str(uuid.uuid4())
date_prefix = datetime.now(timezone.utc).strftime("%Y/%m/%d")
original_path = f"{date_prefix}/{job_id}/original.jpg"
```

---

*Convention analysis: 2026-08-21*
