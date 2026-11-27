# Technology Stack

**Analysis Date:** 2026-08-21

## Languages

**Primary:**
- Python 3.12 - Backend API and computer vision processing

**Secondary:**
- JavaScript (ES6+) - Frontend capture interface
- HTML5 / CSS3 - Mobile web UI

## Runtime

**Environment:**
- Python 3.12.10 (development)
- Python 3.11 (Vercel serverless target)

**Package Manager:**
- pip
- Lockfile: Not present (dependencies pinned in requirements.txt)

## Frameworks

**Core:**
- FastAPI 0.115.0 - REST API framework
- Uvicorn 0.30.0 - ASGI server (local development only)
- Pydantic 2.13.4 - Request/response validation and schemas

**Testing:**
- pytest - Test runner (implied by test files, not in requirements.txt)
- FastAPI TestClient - API integration tests

**Build/Dev:**
- Mangum 0.17.0 - AWS Lambda/Vercel serverless adapter
- python-dotenv 1.0.1 - Environment configuration loader

## Key Dependencies

**Critical:**
- opencv-python-headless 4.10.0.84 - Computer vision (ArUco marker detection, homography, image processing)
- numpy 1.26.4 - Numerical arrays for CV operations
- supabase 2.31.0 - Database and file storage client (backend only, omitted from Vercel deployment)

**Infrastructure:**
- python-multipart 0.0.9 - File upload handling
- fastapi.middleware.cors - Cross-origin request support

**CV Pipeline Specifics:**
- OpenCV ArUco module - Reference marker detection using DICT_4X4_50 dictionary
- OpenCV homography - Pixel-to-millimeter scale recovery
- Custom modules: `measurement/marker_detect.py`, `measurement/rectify.py`, `measurement/arch_fit.py`, `measurement/confidence.py`, `measurement/annotate.py`, `measurement/pipeline.py`

## Configuration

**Environment:**
- `.env` file for local development (gitignored)
- `.env.example` template with placeholders
- Environment variables:
  - `SUPABASE_URL` - Supabase project endpoint
  - `SUPABASE_SERVICE_KEY` - Server-side database key (NEVER client-facing)
  - `SUPABASE_STORAGE_BUCKET` - Photo storage bucket name (default: `window-measure-photos`)
  - `CORS_ALLOWED_ORIGINS` - Comma-separated allowed origins
  - `MARKER_SIZE_MM` - Reference marker physical size (default: 150.0)
  - `MARKER_DICTIONARY` - ArUco dictionary identifier (default: DICT_4X4_50)
  - `MARKER_ID` - Marker ID to detect (default: 0)
  - `MAX_UPLOAD_SIZE_MB` - Upload limit (default: 15)

**Build:**
- `backend/Dockerfile` - Docker containerization
- `vercel.json` - Vercel serverless deployment config
- `api/index.py` - Mangum adapter wrapper for serverless

## Platform Requirements

**Development:**
- Python 3.11+ (type hints use `from __future__ import annotations`)
- OpenCV system dependencies (handled by opencv-python-headless)
- HTTPS for webcam access in browser (localhost HTTP works for dev)

**Production:**
- Vercel serverless (Python 3.11 runtime)
- Supabase project (PostgreSQL database + Storage bucket)
- HTTPS endpoint (browser security requirement for camera API)
- Storage bucket: `window-measure-photos` (private, server-signed URLs only)

## Deployment Targets

**Documented:**
- Vercel (serverless functions + static hosting) - Primary
- Docker container (Dockerfile present) - Alternative
- Render, Railway - Documented as alternatives in deployment guides
- Replit - Dev environment configuration present (`.replit`, `replit.nix`)

**Requirements Split:**
- `requirements.txt` (root) - Vercel deployment (includes Mangum, omits Supabase to reduce bundle size)
- `backend/requirements.txt` - Full backend (includes Uvicorn for local dev, Supabase client)

## Testing Infrastructure

**Test Files:**
- `backend/tests/test_api.py` - FastAPI endpoint tests
- `backend/tests/test_pipeline_module.py` - Unit tests for CV modules
- `backend/tests/test_pipeline_e2e.py` - End-to-end pipeline tests
- `backend/tests/generate_synthetic.py` - Synthetic test image generation (ArUco markers + window openings)

**Test Coverage:**
- Marker detection against synthetic images
- Homography accuracy with known ground truth
- Rectangle and arch opening measurement
- Upload validation (file size, content-type, decode failures)
- Error handling (missing marker, corrupt images)

---

*Stack analysis: 2026-08-21*
