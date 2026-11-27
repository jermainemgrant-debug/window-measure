<!-- refreshed: 2026-08-21 -->
# Architecture

**Analysis Date:** 2026-08-21

## System Overview

```text
┌────────────────────────────────────────────────────────────────┐
│                     Web Frontend (SPA)                          │
│         `web/index.html`, `web/capture.js`                      │
│                                                                  │
│  • Photo capture UI                                             │
│  • Point-tapping interface                                      │
│  • Results display                                              │
└─────────────────────────┬──────────────────────────────────────┘
                          │
                          │ POST /api/measure
                          │ (multipart: photo + JSON points)
                          ▼
┌────────────────────────────────────────────────────────────────┐
│                    FastAPI Application                          │
│                  `backend/api/main.py`                          │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │           Routes Layer                                    │  │
│  │     `backend/api/routes/measure.py`                       │  │
│  │                                                            │  │
│  │  • POST /api/measure    (submit job)                      │  │
│  │  • GET /api/jobs/{id}   (retrieve result)                 │  │
│  │  • GET /health          (healthcheck)                     │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                         │
│                       ▼                                         │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │      Computer Vision Pipeline                             │  │
│  │      `backend/measurement/pipeline.py`                    │  │
│  │                                                            │  │
│  │  → marker_detect → rectify → arch_fit/dimensions          │  │
│  │                            → confidence → annotate         │  │
│  └──────────────┬───────────────────────────────────────────┘  │
│                 │                                               │
│                 ▼                                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │         Supabase Client                                   │  │
│  │    `backend/api/supabase_client.py`                       │  │
│  │                                                            │  │
│  │  • Storage upload (photos)                                │  │
│  │  • Database insert (job records)                          │  │
│  │  • Signed URL generation                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────┬──────────────────────────────────────┘
                          │
                          ▼
┌────────────────────────────────────────────────────────────────┐
│                   Supabase Backend                              │
│                                                                  │
│  • PostgreSQL (jobs table - schema at `backend/db/schema.sql`)  │
│  • Storage bucket (photo uploads)                               │
│  • RLS policies (private bucket, signed URLs only)              │
└────────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| Web Frontend | Photo capture, point-tapping UI, results display | `web/index.html`, `web/capture.js` |
| API Entry Point | FastAPI app initialization, CORS, route mounting | `backend/api/main.py` |
| Measure Route | Request validation, pipeline orchestration, persistence | `backend/api/routes/measure.py` |
| CV Pipeline | End-to-end measurement processing (marker→dimensions) | `backend/measurement/pipeline.py` |
| Marker Detection | ArUco marker detection and corner extraction | `backend/measurement/marker_detect.py` |
| Rectification | Homography computation, pixel→mm calibration | `backend/measurement/rectify.py` |
| Arch Fitting | Circle/ellipse curve fitting for arched openings | `backend/measurement/arch_fit.py` |
| Confidence Scoring | Error budget estimation, flagging thresholds | `backend/measurement/confidence.py` |
| Annotation | Overlay dimensions on photos for results | `backend/measurement/annotate.py` |
| Supabase Client | Storage upload, database insert, signed URL generation | `backend/api/supabase_client.py` |
| Schemas | Pydantic request/response validation | `backend/api/schemas.py` |
| Vercel Adapter | Serverless function wrapper (Mangum) | `api/index.py` |

## Pattern Overview

**Overall:** Three-tier web application with stateless API and external persistence

**Key Characteristics:**
- **Stateless API design** — each request is self-contained, no session state
- **Pipeline architecture** — CV processing is a pure function chain (image + points → result)
- **External persistence** — Supabase handles all storage (photos) and database (job records)
- **Serverless-ready** — Mangum adapter allows Vercel deployment without modification
- **Security-first upload handling** — content-type validation, size caps, no filesystem writes

## Layers

**Presentation Layer (Web Frontend):**
- Purpose: Customer-facing UI for photo capture and measurement workflow
- Location: `web/`
- Contains: HTML, CSS, vanilla JavaScript (no build step)
- Depends on: FastAPI backend via `/api/measure` endpoint
- Used by: End users (accessed via WhatsApp-shared link on Android phones)

**API Layer:**
- Purpose: HTTP interface between frontend and CV pipeline
- Location: `backend/api/`
- Contains: FastAPI routes, Pydantic schemas, CORS middleware
- Depends on: Measurement pipeline, Supabase client
- Used by: Web frontend, external API consumers (future)

**Business Logic Layer (CV Pipeline):**
- Purpose: ArUco-based measurement computation
- Location: `backend/measurement/`
- Contains: OpenCV operations, geometric computations, confidence heuristics
- Depends on: OpenCV, NumPy (no database or API dependencies)
- Used by: API routes
- **Critical constraint:** All modules are stateless pure functions (no global state, no I/O except image arrays)

**Persistence Layer:**
- Purpose: Photo storage and job record database
- Location: `backend/api/supabase_client.py` (client), Supabase cloud (server)
- Contains: Storage operations, database queries
- Depends on: `supabase-py` SDK
- Used by: API routes (after pipeline completes)

## Data Flow

### Primary Request Path (Rectangle Measurement)

1. **Upload** — User submits photo + 4 corner points via `POST /api/measure` (`backend/api/routes/measure.py:78`)
2. **Validation** — `_read_and_validate_upload()` checks content-type, size limit, decodes image (`backend/api/routes/measure.py:47`)
3. **Pipeline entry** — `pipeline.process_rectangle()` receives BGR image + pixel corners (`backend/measurement/pipeline.py:92`)
4. **Marker detection** — `marker_detect.detect_markers()` finds ArUco marker, extracts corners (`backend/measurement/marker_detect.py:49`)
5. **Calibration** — `rectify.build_homography()` computes pixel→mm transform from marker geometry (`backend/measurement/rectify.py:44`)
6. **Dimension computation** — `rectify.pixels_to_mm()` maps tapped corners to real-world coordinates, averages width/height (`backend/measurement/pipeline.py:100-102`)
7. **Confidence scoring** — `confidence.compute_confidence()` estimates error budget from image quality signals (`backend/measurement/confidence.py:187`)
8. **Annotation** — `annotate.annotate_rectangle()` + `add_status_banner()` overlay dimensions on photo (`backend/measurement/pipeline.py:107-111`)
9. **Persistence** — `supabase_client.upload_photo()` stores original + annotated images, `insert_job()` writes job record (`backend/api/routes/measure.py:136-158`)
10. **Response** — Signed URLs + dimensions returned as JSON (`backend/api/routes/measure.py:164-178`)

### Arch Measurement Flow

1. Upload (same as rectangle)
2. Validation (same as rectangle)
3. **Pipeline entry** — `pipeline.process_arch()` receives 5+ points (bottom corners, springline points, apex) (`backend/measurement/pipeline.py:127`)
4. Marker detection + calibration (same as rectangle)
5. **Point mapping** — All arch points mapped to mm coordinates (`backend/measurement/pipeline.py:144-149`)
6. **Curve fitting** — `arch_fit.compute_dimensions()` fits circle via Kasa least-squares, computes radius/springline/rise (`backend/measurement/arch_fit.py:125`)
7. **Cross-check** — Circle-fit dimensions vs. direct sagitta formula; discrepancy feeds confidence (`backend/measurement/arch_fit.py:202-207`)
8. **Ellipse fallback** — If circle RMS residual > 4mm, `fit_ellipse_fallback()` computes ellipse as alternative (`backend/measurement/arch_fit.py:151-159`)
9. Confidence scoring + annotation + persistence (same as rectangle)

**State Management:**
- **Frontend:** In-memory JavaScript object (`state` in `web/capture.js:47`) — resets on page reload
- **Backend:** Stateless — no session, no server-side state between requests
- **Database:** Job records persisted to Supabase `jobs` table with UUID primary key

## Key Abstractions

**Homography:**
- Purpose: Perspective transform mapping pixel coordinates to real-world millimeters
- Examples: `backend/measurement/rectify.py:39-54`
- Pattern: Computed once per image from marker corners, applied to all tapped points

**Pipeline Result:**
- Purpose: Standardized output format for measurement jobs
- Examples: `backend/measurement/pipeline.py:40-51` (`MeasurementResult` dataclass)
- Pattern: Contains dimensions, confidence, flags, annotated image, diagnostics — consumed by API route for response serialization

**Marker Detection:**
- Purpose: Reference object for scale recovery
- Examples: `backend/measurement/marker_detect.py:42-46` (`MarkerDetection` dataclass)
- Pattern: ArUco DICT_4X4_50 marker ID 0, 150mm printed size, detected via OpenCV `ArucoDetector` with subpixel corner refinement

**Confidence Scoring:**
- Purpose: Heuristic error-budget estimation from image quality signals
- Examples: `backend/measurement/confidence.py:82-90` (`ConfidenceResult` dataclass)
- Pattern: Combines 6 penalty factors (squareness, angle, blur, marker size, distance, arch cross-check) into mm estimate, flags if > 3.5mm threshold

## Entry Points

**Web Frontend:**
- Location: `web/index.html`
- Triggers: User navigates to URL (e.g., Vercel deployment or localhost)
- Responsibilities: Renders UI, handles photo upload, calls `/api/measure`

**FastAPI Application:**
- Location: `backend/api/main.py:29` (`app = FastAPI(...)`)
- Triggers: `uvicorn api.main:app` or Vercel serverless invocation via `api/index.py`
- Responsibilities: CORS setup, route mounting, health endpoint

**Serverless Function (Vercel):**
- Location: `api/index.py:19` (`handler = Mangum(app, lifespan="off")`)
- Triggers: HTTP requests to `*.vercel.app/api/*`
- Responsibilities: Adapts FastAPI to AWS Lambda/Vercel runtime

## Architectural Constraints

- **Threading:** Single-threaded event loop (FastAPI async, but CV pipeline is synchronous blocking I/O)
- **Global state:** None — `load_dotenv()` runs once at import time (`backend/api/main.py:22`), Supabase client is `@lru_cache(maxsize=1)` singleton (`backend/api/supabase_client.py:27`)
- **Circular imports:** None detected (explicit absolute imports in `pipeline.py` to avoid Vercel bundler issues)
- **Deployment constraint:** Vercel serverless functions have 10s timeout — large images or slow CV processing may hit limit
- **Security constraint:** Service-role Supabase key required server-side, NEVER shipped to `web/` (see `backend/api/supabase_client.py:34`)

## Anti-Patterns

### Combined Relative Imports (FIXED)

**What happens:** Using `from . import module1, module2, module3` in `pipeline.py`
**Why it's wrong:** Vercel's Python bundler traces imports statically and silently dropped `confidence` module from deployed Lambda, causing runtime ImportError in production despite file being present
**Do this instead:** One absolute import per line: `from measurement import module1` (`backend/measurement/pipeline.py:18-29`)

### Marker Without Quiet Zone (FIXED)

**What happens:** Bare ArUco pattern with no white margin printed on card
**Why it's wrong:** Loses detection contrast when held against dark background (shadowed window), detection reliability drops 5-10x in error tests
**Do this instead:** `generate_marker_card_image()` with 25% margin fraction (`backend/measurement/marker_detect.py:148-165`)

### Trusting Content-Type Header

**What happens:** Accepting uploaded file based on `Content-Type` header alone
**Why it's wrong:** Client can lie about content-type, malicious/corrupt file could bypass validation
**Do this instead:** Decode with `cv2.imdecode()` and check for `None` — non-image files fail cleanly without executing anything (`backend/api/routes/measure.py:66-69`)

## Error Handling

**Strategy:** Fail-fast with descriptive HTTP errors, never silently degrade

**Patterns:**
- **Validation errors** → `HTTPException(422)` with user-facing message (`backend/api/routes/measure.py:86, 99, 105`)
- **Marker not found** → `MarkerNotFoundError` → `HTTPException(422)` with retake instructions (`backend/measurement/pipeline.py:69-72`, `backend/api/routes/measure.py:121-122`)
- **Invalid tapped points** → `InvalidPointsError` → `HTTPException(422)` (`backend/measurement/pipeline.py:58-62`, `backend/api/routes/measure.py:123-124`)
- **Supabase config missing** → `SupabaseNotConfiguredError` → `HTTPException(500)` (`backend/api/supabase_client.py:32-35`, `backend/api/routes/measure.py:161-162`)
- **Pipeline failures** → Raised exceptions propagate to FastAPI error handler, returned as 500 with traceback in dev mode

## Cross-Cutting Concerns

**Logging:** `uvicorn` request/response logs (default FastAPI behavior), no custom application logging

**Validation:** Pydantic schemas at API boundary (`backend/api/schemas.py`), NumPy array shape checks in CV pipeline (`backend/measurement/pipeline.py:54-62`)

**Authentication:** None (Phase 1 MVP — public endpoint, no user accounts)

**CORS:** Wildcard `allow_origins=["*"]` in development, configurable via `CORS_ALLOWED_ORIGINS` env var (`backend/api/main.py:31-37`)

**Environment Configuration:**
- `.env` file loaded via `python-dotenv` (`backend/api/main.py:22`)
- Required: `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`
- Optional: `CORS_ALLOWED_ORIGINS`, `MAX_UPLOAD_SIZE_MB`, `MARKER_SIZE_MM`, `SUPABASE_STORAGE_BUCKET`

**Testing:** Separate test suite (not loaded by production code):
- `backend/tests/test_pipeline_module.py` — Unit tests for individual CV modules
- `backend/tests/test_pipeline_e2e.py` — End-to-end synthetic image tests with known ground truth
- `backend/tests/test_api.py` — FastAPI route integration tests
- `backend/tests/generate_synthetic.py` — Utility to generate synthetic test images with ArUco markers

---

*Architecture analysis: 2026-08-21*
