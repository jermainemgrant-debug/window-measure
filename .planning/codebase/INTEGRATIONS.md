# External Integrations

**Analysis Date:** 2026-08-21

## APIs & External Services

**Database & Storage:**
- Supabase (PostgreSQL + Storage)
  - SDK/Client: `supabase==2.31.0` (Python)
  - Auth: `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` (service-role key, server-side only)
  - Implementation: `backend/api/supabase_client.py`
  - Usage: Job records + photo storage with signed URLs

**Computer Vision:**
- OpenCV ArUco (built-in module, no external API)
  - Purpose: Reference marker detection for scale recovery
  - Dictionary: DICT_4X4_50 (50 unique marker IDs)
  - Default marker: ID 0, 150mm physical size
  - Detection: Subpixel corner refinement enabled

## Data Storage

**Databases:**
- Supabase PostgreSQL
  - Connection: `SUPABASE_URL` (https://YOUR-PROJECT-REF.supabase.co)
  - Client: `supabase-py` library (`create_client()`)
  - Tables: `jobs` (measurement records with metadata)
  - Schema: `backend/db/schema.sql` (not verified as applied)

**File Storage:**
- Supabase Storage
  - Bucket: `window-measure-photos` (configurable via `SUPABASE_STORAGE_BUCKET`)
  - Access: Private bucket, server-signed URLs only (1-hour expiry default)
  - Upload flow:
    1. Client uploads photo to FastAPI endpoint
    2. Server processes image (CV pipeline)
    3. Server uploads original + annotated result to Supabase Storage
    4. Server returns signed URLs in response
  - Implementation: `backend/api/supabase_client.py` (`upload_photo()`, `get_signed_url()`)

**Caching:**
- None (stateless API, no session storage)

## Authentication & Identity

**Auth Provider:**
- None (no user authentication implemented)
  - API is open (CORS-protected only)
  - No login, no user accounts
  - Job records identified by UUID only

**Security Notes:**
- Service-role key stored server-side only (`.env` file, environment variables)
- CRITICAL: 2026-07-26 incident - Live Supabase service-role key exposed in `.env.example` (fixed)
- Mandatory pre-commit scan: `bash scripts/scan-secrets.sh`

## Monitoring & Observability

**Error Tracking:**
- None (no Sentry, Rollbar, etc.)

**Logs:**
- FastAPI default logging (stdout)
- Uvicorn access logs (local dev only)
- Vercel function logs (production)

**Monitoring:**
- None (no APM, no metrics collection)

## CI/CD & Deployment

**Hosting:**
- Vercel (serverless functions + static hosting)
  - Frontend: `web/` directory served as static files
  - Backend: `api/index.py` serverless function (Mangum adapter)
  - Python runtime: 3.11
  - Route config: `vercel.json` (`/api/*` → serverless, `/*` → static)

**CI Pipeline:**
- None (no GitHub Actions, no automated tests on push)

**Deployment Config:**
- `vercel.json` - Route mapping, environment variables
- `api/index.py` - Mangum wrapper for FastAPI app
- Environment variables set in Vercel dashboard (not in `vercel.json` for secrets)

## Environment Configuration

**Required env vars:**
- `SUPABASE_URL` - Supabase project endpoint
- `SUPABASE_SERVICE_KEY` - Service-role key (CRITICAL: server-side only, never expose to frontend)
- `SUPABASE_STORAGE_BUCKET` - Storage bucket name (default: `window-measure-photos`)

**Optional env vars:**
- `CORS_ALLOWED_ORIGINS` - Comma-separated allowed origins (default: `*`)
- `MARKER_SIZE_MM` - Physical marker size in mm (default: `150.0`)
- `MARKER_DICTIONARY` - ArUco dictionary (default: `DICT_4X4_50`)
- `MARKER_ID` - Marker ID to detect (default: `0`)
- `MAX_UPLOAD_SIZE_MB` - Upload size limit (default: `15`)

**Secrets location:**
- Local dev: `.env` file (gitignored, created from `.env.example` template)
- Vercel production: Environment variables dashboard
- Template: `backend/.env.example` (PLACEHOLDERS ONLY, no real values)

## Webhooks & Callbacks

**Incoming:**
- None

**Outgoing:**
- None (no webhook notifications, no background jobs)

## CORS Configuration

**Implementation:**
- FastAPI CORSMiddleware (`backend/api/main.py`)
- Allowed origins: `CORS_ALLOWED_ORIGINS` environment variable (comma-separated)
- Default: `["*"]` (permissive, tighten before production)
- Allowed methods: `["GET", "POST"]`
- Allowed headers: `["*"]`

**Frontend-Backend Communication:**
- Development: `http://localhost:8000` (backend) ← `http://localhost:5500` (frontend)
- Production: Relative path `/api` (same-origin, Vercel routes to serverless function)
- API base auto-detection in `web/capture.js`:
  ```javascript
  const API_BASE = window.WINDOW_MEASURE_API_BASE || (
    window.location.hostname === "localhost"
      ? "http://localhost:8000"
      : "/api"
  );
  ```

## Security Protocols

**Upload Validation:**
- Content-type allowlist: `{"image/jpeg", "image/jpg", "image/png", "image/webp"}`
- Size limit: 15MB default (configurable via `MAX_UPLOAD_SIZE_MB`)
- Stream validation: Size checked during chunk read (before full buffer)
- Decode validation: `cv2.imdecode()` rejects corrupt/invalid images
- Path safety: User input NEVER used in filesystem paths (UUID-based storage paths only)
- Implementation: `backend/api/routes/measure.py` (`_read_and_validate_upload()`)

**Secret Management:**
- `.gitignore` covers `.env` files
- `.env.example` uses placeholders only (`YOUR-API-KEY-HERE`, not real values)
- Pre-commit scan script: `scripts/scan-secrets.sh` (mandatory before commits)
- Service-role key explicitly documented as server-side only (never ship to `web/` frontend)

**Known Incidents:**
- 2026-07-26: Live Supabase service-role key pasted into `backend/.env.example` (FIXED)
- Mitigation: Security scan script created, template sanitized, `.gitignore` verified

---

*Integration audit: 2026-08-21*
