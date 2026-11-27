# Codebase Structure

**Analysis Date:** 2026-08-21

## Directory Layout

```
window-measure/
├── backend/                 # Python FastAPI application
│   ├── api/                 # HTTP layer (routes, schemas, Supabase client)
│   │   ├── routes/          # Endpoint definitions
│   │   ├── main.py          # FastAPI app initialization
│   │   ├── schemas.py       # Pydantic request/response models
│   │   └── supabase_client.py # Supabase SDK wrapper
│   ├── measurement/         # Computer vision pipeline (stateless, no I/O)
│   │   ├── pipeline.py      # Orchestrates full CV chain (marker→dimensions)
│   │   ├── marker_detect.py # ArUco marker detection
│   │   ├── rectify.py       # Homography and perspective correction
│   │   ├── arch_fit.py      # Circle/ellipse curve fitting for arches
│   │   ├── confidence.py    # Error budget estimation and flagging
│   │   └── annotate.py      # Overlay dimensions on photos
│   ├── tests/               # Test suite (pytest)
│   │   ├── test_pipeline_e2e.py     # End-to-end synthetic image tests
│   │   ├── test_pipeline_module.py  # Unit tests for CV modules
│   │   ├── test_api.py              # FastAPI route integration tests
│   │   └── generate_synthetic.py    # Synthetic test image generator
│   ├── db/                  # Database schema
│   │   └── schema.sql       # Supabase PostgreSQL schema + RLS policies
│   ├── requirements.txt     # Python dependencies (production)
│   ├── requirements-dev.txt # Development dependencies (pytest, etc.)
│   └── Dockerfile           # Container build (for non-Vercel deployments)
├── web/                     # Static frontend (no build step)
│   ├── index.html           # Main UI (step-by-step capture flow)
│   ├── capture.js           # Photo upload + point-tapping logic
│   ├── styles.css           # Blueprint/spec-sheet visual direction
│   └── assets/              # Printable marker card and graphics
│       ├── marker-card.html # Printable ArUco marker card (150mm)
│       └── marker-card.svg  # SVG version of marker for web rendering
├── api/                     # Vercel serverless adapter
│   └── index.py             # Mangum wrapper for FastAPI app
├── docs/                    # Project documentation
│   ├── spec-sheet-template.md   # Output spec format reference
│   ├── spec-sheet-template.html # HTML version for client delivery
│   └── physical-validation-worksheet.md # Manual QA checklist
├── research/                # Architecture research artifacts
│   ├── architecture.md      # System design decisions
│   ├── dependencies.md      # Dependency justification
│   └── security.md          # Security threat model
├── vercel.json              # Vercel deployment config (routes, builds)
├── requirements.txt         # Top-level deps (for Vercel Python runtime)
├── CLAUDE.md                # AI assistant project memory
├── DESIGN.md                # Visual direction contract
├── PRODUCT.md               # Product vision and requirements
├── README.md                # Quick start guide
├── SLA.md                   # Service-level expectations
└── .planning/               # GSD framework planning artifacts
    └── codebase/            # Codebase analysis documents
        ├── ARCHITECTURE.md  # (this document's sibling)
        └── STRUCTURE.md     # (this document)
```

## Directory Purposes

**`backend/`:**
- Purpose: Python FastAPI backend application
- Contains: API routes, CV pipeline, Supabase client, tests
- Key files:
  - `api/main.py` — FastAPI app entry point
  - `measurement/pipeline.py` — End-to-end CV orchestration
  - `db/schema.sql` — Database schema for Supabase setup

**`backend/api/`:**
- Purpose: HTTP interface layer
- Contains: FastAPI routes, Pydantic schemas, middleware, Supabase client
- Key files:
  - `routes/measure.py` — POST /api/measure, GET /api/jobs/{id}
  - `schemas.py` — `MeasureRequest`, `MeasureResponse` Pydantic models
  - `supabase_client.py` — Upload, insert, signed URL helpers

**`backend/measurement/`:**
- Purpose: Computer vision measurement logic (pure functions, no I/O)
- Contains: ArUco detection, homography, geometry, confidence scoring, annotation
- Key files:
  - `pipeline.py` — `process_rectangle()`, `process_arch()` entry points
  - `marker_detect.py` — ArUco marker detection with subpixel corner refinement
  - `rectify.py` — Homography-based pixel→mm calibration
  - `arch_fit.py` — Kasa circle fit + ellipse fallback for arched openings
  - `confidence.py` — Heuristic error budget estimation
  - `annotate.py` — Overlay dimensions on images for results

**`backend/tests/`:**
- Purpose: Automated test suite
- Contains: pytest tests for CV modules, API routes, synthetic image generation
- Key files:
  - `test_pipeline_e2e.py` — End-to-end tests with synthetic images + known ground truth
  - `test_pipeline_module.py` — Unit tests for individual CV functions
  - `test_api.py` — FastAPI route integration tests
  - `generate_synthetic.py` — Utility to create test images with ArUco markers

**`web/`:**
- Purpose: Customer-facing frontend (plain HTML/CSS/JS, no build step)
- Contains: Single-page app for photo capture and measurement workflow
- Key files:
  - `index.html` — UI structure (5-step capture flow)
  - `capture.js` — Photo upload, point-tapping, API calls
  - `styles.css` — Blueprint/spec-sheet visual direction
  - `assets/marker-card.html` — Printable 150mm ArUco marker card

**`api/`:**
- Purpose: Vercel serverless function adapter
- Contains: Mangum wrapper for FastAPI app
- Key files:
  - `index.py` — Serverless handler (`Mangum(app)`)

**`docs/`:**
- Purpose: Product documentation and QA templates
- Contains: Spec sheet format, validation worksheets
- Key files:
  - `spec-sheet-template.md` — Output format specification
  - `physical-validation-worksheet.md` — Manual tape-measure QA checklist

**`research/`:**
- Purpose: Technical decision documentation
- Contains: Architecture research, dependency justification, security analysis
- Key files:
  - `architecture.md` — System design decisions
  - `dependencies.md` — Why each dependency was chosen
  - `security.md` — Threat model for upload endpoint

**`.planning/`:**
- Purpose: GSD framework planning artifacts
- Contains: Codebase analysis, task planning, execution logs
- Generated: Yes (via `/gsd:map-codebase`)
- Committed: Yes

## Key File Locations

**Entry Points:**
- `backend/api/main.py:29` — FastAPI app initialization (`app = FastAPI(...)`)
- `api/index.py:19` — Vercel serverless handler (`handler = Mangum(app)`)
- `web/index.html` — Frontend UI entry point

**Configuration:**
- `.env` — Environment variables (NOT committed, see `.env.example`)
- `vercel.json` — Deployment routing and build config
- `backend/requirements.txt` — Python production dependencies
- `backend/requirements-dev.txt` — Development/test dependencies

**Core Logic:**
- `backend/measurement/pipeline.py` — CV pipeline orchestration
- `backend/api/routes/measure.py` — Main API endpoint implementation
- `backend/api/supabase_client.py` — Database and storage operations
- `web/capture.js` — Frontend state management and API interaction

**Testing:**
- `backend/tests/test_pipeline_e2e.py` — End-to-end CV pipeline tests
- `backend/tests/test_api.py` — HTTP endpoint tests
- `backend/tests/generate_synthetic.py` — Test image generation utility

**Schema:**
- `backend/db/schema.sql` — Supabase PostgreSQL table + RLS policies
- `backend/api/schemas.py` — Pydantic request/response validation

## Naming Conventions

**Files:**
- **Python modules:** `snake_case.py` (e.g., `marker_detect.py`, `supabase_client.py`)
- **Frontend:** `kebab-case.html/.css/.js` (e.g., `marker-card.html`)
- **Tests:** `test_*.py` (pytest discovery convention)
- **Config:** `lowercase.json` or `UPPERCASE.md` (e.g., `vercel.json`, `CLAUDE.md`)

**Directories:**
- **Python packages:** `lowercase` (e.g., `measurement/`, `api/`, `tests/`)
- **Frontend assets:** `lowercase` (e.g., `web/`, `assets/`)

**Functions:**
- **Public API:** `snake_case()` (e.g., `process_rectangle()`, `detect_markers()`)
- **Private helpers:** `_snake_case()` with leading underscore (e.g., `_validate_points_in_bounds()`)

**Classes:**
- **PascalCase** (e.g., `MeasurementResult`, `Homography`, `ConfidenceResult`)

**Constants:**
- **UPPER_SNAKE_CASE** (e.g., `DEFAULT_MARKER_SIZE_MM`, `FLAG_THRESHOLD_MM`, `REASSEMBLY_LINE_MM`)

## Where to Add New Code

**New CV Algorithm/Module:**
- Primary code: `backend/measurement/<module_name>.py`
- Tests: `backend/tests/test_<module_name>.py`
- Integration: Import in `backend/measurement/pipeline.py` and call from `process_rectangle()` or `process_arch()`

**New API Endpoint:**
- Route definition: `backend/api/routes/<resource>.py`
- Mount in: `backend/api/main.py` via `app.include_router(<resource>.router)`
- Schemas: Add Pydantic models to `backend/api/schemas.py`
- Tests: `backend/tests/test_api.py`

**New Frontend Feature:**
- UI: Add section/screen to `web/index.html`
- Logic: Add state/handlers to `web/capture.js`
- Styles: Add CSS to `web/styles.css`

**New Database Table/Column:**
- Schema change: Update `backend/db/schema.sql`
- Client wrapper: Add helper to `backend/api/supabase_client.py`
- Tests: Add smoke test to `backend/tests/test_api.py` (or new `test_database.py`)

**Utilities/Helpers:**
- Shared CV helpers: `backend/measurement/<helper_name>.py` (if domain-specific) or add to existing module
- API helpers: `backend/api/<helper_name>.py`
- Frontend helpers: Add to `web/capture.js` or extract to `web/utils.js` if significant

## Special Directories

**`backend/tests/__pycache__/`:**
- Purpose: Compiled Python bytecode (pytest artifacts)
- Generated: Yes
- Committed: No (`.gitignore` excludes `__pycache__/`)

**`backend/api/__pycache__/`, `backend/measurement/__pycache__/`:**
- Purpose: Compiled Python bytecode (runtime artifacts)
- Generated: Yes (when modules imported)
- Committed: No

**`web/assets/`:**
- Purpose: Static assets (printable marker card, SVG graphics)
- Generated: No (hand-authored)
- Committed: Yes

**`.planning/`:**
- Purpose: GSD framework codebase analysis and task planning
- Generated: Yes (via `/gsd:map-codebase`, `/gsd:plan`, `/gsd:execute`)
- Committed: Yes (provides context for future AI sessions)

## Module Import Patterns

**Absolute imports (measurement pipeline):**
```python
# backend/measurement/pipeline.py
from measurement import marker_detect
from measurement import rectify
from measurement import arch_fit
from measurement import confidence
from measurement import annotate
```
**Why:** Vercel Python bundler requires one absolute import per line (combined `from . import a, b, c` silently dropped modules in production)

**Relative imports (API layer):**
```python
# backend/api/routes/measure.py
from api import supabase_client
from api.schemas import MeasureRequest, MeasureResponse
from measurement import pipeline, marker_detect
```

**Standard library:**
```python
from __future__ import annotations  # Enable forward references in type hints
import os
from dataclasses import dataclass
from typing import Literal, Optional
```

## File Organization Within Modules

**Typical module structure:**
```python
# 1. Module docstring (purpose, design decisions, known limitations)
"""
Module purpose and key design decisions.

Known gaps/limitations explicitly called out.
"""

# 2. Imports (future, stdlib, third-party, local)
from __future__ import annotations
import os
from dataclasses import dataclass
import numpy as np
from api.schemas import MeasureRequest

# 3. Constants
DEFAULT_MARKER_SIZE_MM = 150.0
FLAG_THRESHOLD_MM = 3.5

# 4. Dataclasses/types
@dataclass
class Result:
    value: float

# 5. Helper functions (private, underscore-prefixed)
def _helper(x: float) -> float:
    return x * 2

# 6. Public API functions
def public_function(x: float) -> Result:
    return Result(value=_helper(x))
```

## Testing File Mirrors Production Structure

**Production:** `backend/measurement/marker_detect.py`
**Tests:** `backend/tests/test_pipeline_module.py` (marker detection unit tests)

**Production:** `backend/api/routes/measure.py`
**Tests:** `backend/tests/test_api.py` (measure endpoint integration tests)

**Production:** `backend/measurement/pipeline.py`
**Tests:** `backend/tests/test_pipeline_e2e.py` (full pipeline with synthetic images)

## Configuration File Hierarchy

**Local development:**
1. `.env` (local overrides, NOT committed)
2. `backend/api/main.py` defaults (fallback values)

**Vercel production:**
1. Vercel environment variables (set via dashboard/CLI)
2. `vercel.json` env section (global defaults)
3. `backend/api/main.py` defaults

**Required variables:**
- `SUPABASE_URL` — Supabase project URL
- `SUPABASE_SERVICE_KEY` — Service-role key (server-side only, NEVER in `web/`)

**Optional variables:**
- `CORS_ALLOWED_ORIGINS` — Comma-separated list of allowed origins (default: `*`)
- `MAX_UPLOAD_SIZE_MB` — Upload size limit in MB (default: 15)
- `MARKER_SIZE_MM` — Default printed marker size (default: 150.0)
- `SUPABASE_STORAGE_BUCKET` — Storage bucket name (default: `window-measure-photos`)

---

*Structure analysis: 2026-08-21*
