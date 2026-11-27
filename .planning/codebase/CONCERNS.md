# Codebase Concerns

**Analysis Date:** 2026-08-21

## Tech Debt

**Confidence scoring calibration gap (backend/measurement/confidence.py:26-42):**
- Issue: Distance-penalty curve underestimates actual error for off-center marker placement
- Files: `backend/measurement/confidence.py:136-173`
- Impact: Photos with marker ~13x marker-size away score as "safe" (3.1mm estimated) but measure at 5.7mm actual error — under old 19mm tolerance this was harmless, under corrected 6.35mm (1/4") tolerance this is close to redo threshold
- Fix approach: Re-fit `_marker_distance_penalty_mm` curve against real field data or add dedicated correction term for off-center placement before trusting system at 1/4" precision. See `backend/tests/test_pipeline_e2e.py::test_rectangle_dimensions_marker_off_to_one_side_still_in_tolerance` for empirical data.

**Heuristic confidence factors not calibrated (backend/measurement/confidence.py:51-57):**
- Issue: Per-factor mm contributions are engineering heuristics, not measured against labeled dataset with known ground truth
- Files: `backend/measurement/confidence.py:98-185`
- Impact: Confidence bands (high/medium/low) and flag threshold may not match real-world error distribution
- Fix approach: Collect Phase 1 field usage data (photo + tape-measure ground truth), recalibrate weights statistically. Documented as "starting point to revisit once real jobs come back" (line 54-57).

**Import bundler workaround for Vercel (backend/measurement/pipeline.py:17-24):**
- Issue: Combined relative multi-import (`from . import marker_detect, rectify, confidence`) silently dropped `confidence` module from Vercel Lambda bundle
- Files: `backend/measurement/pipeline.py:17-29`
- Impact: ImportError at runtime in production despite file being present in upload (real incident 2026-07-26)
- Workaround: Split into one absolute import per line (`from measurement import marker_detect`, `from measurement import rectify`, etc.) — fixes bundle tracing but is non-idiomatic Python
- Fix approach: File issue with Vercel Python bundler or switch to explicit build manifest

**Supabase client not exercised against live project (backend/api/supabase_client.py:4-12):**
- Issue: Written against documented supabase-py v2 API and syntax-verified, but NOT tested against real Supabase project — build session lacked Supabase MCP execution access
- Files: `backend/api/supabase_client.py:1-76`
- Impact: Upload/insert/signed-url round-trip not confirmed working
- Fix approach: Apply `db/schema.sql`, create storage bucket, run smoke test with real credentials before first live deployment

**Hardcoded CORS wildcard in Vercel config (vercel.json:26):**
- Issue: `CORS_ALLOWED_ORIGINS: "*"` allows any origin
- Files: `vercel.json:24-27`, `backend/api/main.py:31-37`
- Impact: CSRF risk if backend ever accepts cookies/auth tokens
- Fix approach: Tighten to specific frontend domain before customer-facing launch

## Known Bugs

**Degenerate circle fit fallback (backend/measurement/pipeline.py:171-183):**
- Symptoms: If arch circle fit fails geometry check (radius invalid or under_sqrt < 0), overlay curve falls back to straight line through springline + apex
- Files: `backend/measurement/pipeline.py:171-183`
- Trigger: Irregular arch shape or badly tapped points causing circle fit to fail
- Impact: Annotated image shows straight line instead of curve (cosmetic only — measurements still use fitted dimensions)
- Workaround: Flag reasons already include "arch circle-fit and direct point measurements disagree" message (line 229-232)

**Signed URL expiration not surfaced (backend/api/supabase_client.py:57-60):**
- Symptoms: Signed URLs for photos expire after 3600 seconds (1 hour default) but expiration timestamp not returned to client
- Files: `backend/api/supabase_client.py:57-60`, `backend/api/routes/measure.py:159-160`
- Trigger: User revisits results page after 1 hour
- Impact: Broken image links, no warning to user
- Workaround: None — customer must re-query job endpoint for fresh signed URL
- Fix: Include `expires_at` timestamp in MeasureResponse schema

## Security Considerations

**2026-07-26 Incident: Supabase service-role key exposed in .env.example (FIXED):**
- Risk: Live key committed to git, public exposure
- Files: `backend/.env.example:1-20` (now sanitized with placeholders)
- Current mitigation: `.env` in `.gitignore`, `.env.example` uses `YOUR-PROJECT-REF` and `sb_secret_YOUR_SERVICE_ROLE_KEY_HERE` placeholders, security scan script created (`scripts/scan-secrets.sh` at AIOS root)
- Recommendations: MANDATORY `bash scripts/scan-secrets.sh` before every commit (already in CLAUDE.md workflow rules), rotate exposed key if not already done

**Service-role key used server-side (backend/api/supabase_client.py:30-36):**
- Risk: Service-role key bypasses RLS (Row Level Security) — acceptable for server-side use but NEVER expose to frontend
- Files: `backend/api/supabase_client.py:30-36`
- Current mitigation: Documented warning in error message (line 34), key loaded from environment only
- Recommendations: Verify `web/capture.js` never receives or embeds this key (confirmed line 10-14 uses relative path `/api` only)

**Upload validation (backend/api/routes/measure.py:7-20):**
- Risk: File upload endpoint is common DoS/injection vector
- Files: `backend/api/routes/measure.py:40-71`
- Current mitigation: Content-type allowlist (line 40), size cap before buffering (line 59), `cv2.imdecode` fails cleanly on invalid data (line 67-69), no user input in filesystem/SQL/shell paths (line 19-20)
- Status: Thoroughly documented defense-in-depth approach, looks solid

**CORS configuration (backend/api/main.py:31-37):**
- Risk: CORS allows any origin (`["*"]`) if `CORS_ALLOWED_ORIGINS` env var not set
- Files: `backend/api/main.py:31-37`
- Current mitigation: Comment "tighten via CORS_ALLOWED_ORIGINS before going live" (line 34)
- Recommendations: Set explicit allowed origins before customer-facing deployment

## Performance Bottlenecks

**No image size limit before decode (backend/api/routes/measure.py:47-71):**
- Problem: While upload is size-capped at 15MB by default (`MAX_UPLOAD_SIZE_MB`), very large images (e.g., 4K+ phone photos) decode to huge numpy arrays
- Files: `backend/api/routes/measure.py:47-71`
- Cause: No downsampling before CV pipeline
- Impact: Memory spike on large uploads, slower marker detection
- Improvement path: Resize to max 2000px width before processing (marker detection doesn't need full resolution)

**Synchronous CV processing blocks request (backend/api/routes/measure.py:97-124):**
- Problem: Entire CV pipeline (marker detection, homography, arch fit, confidence, annotation) runs synchronously in request handler
- Files: `backend/api/routes/measure.py:78-178`
- Cause: No async task queue
- Impact: Long-running requests (3-5 seconds for complex arches) block worker thread
- Scaling path: Move CV processing to background queue (Celery, Redis), return job ID immediately, poll for results

**MediaPipe slow on low-end hardware (CLAUDE.md:55):**
- Problem: Documented known issue — pose detection can be slow on older devices
- Files: Referenced in CLAUDE.md, not used in current Phase 1 (marker-based only)
- Impact: N/A for Phase 1 (uses ArUco markers, not MediaPipe)
- Note: This appears to be outdated context from earlier prototype — current codebase uses `cv2.aruco`, not MediaPipe

## Fragile Areas

**Arch circle-fit geometry (backend/measurement/arch_fit.py):**
- Files: `backend/measurement/arch_fit.py` (not read in this session, inferred from pipeline.py references)
- Why fragile: Circle fitting from 5+ noisy tapped points sensitive to outliers — irregular arches or one bad tap can fail geometry checks
- Safe modification: Always run `backend/tests/test_pipeline_e2e.py` arch tests after changes
- Test coverage: Has tests (`test_pipeline_e2e.py` line 89 mentions arch testing)

**Homography extrapolation (backend/measurement/pipeline.py:65-74, confidence.py:136-173):**
- Files: `backend/measurement/pipeline.py:65-74`, `backend/measurement/confidence.py:136-173`
- Why fragile: Single 4-point marker homography is exact fit (not least-squares), so sub-pixel corner noise extrapolates into growing error at distance — empirically the biggest error driver (confidence.py:137-145)
- Safe modification: Never reduce marker size below 150mm default, never remove quiet-zone margin (`marker_detect.MARGIN_FRACTION` mentioned in confidence.py:148-152)
- Test coverage: Thoroughly tested at multiple distance ratios (confidence.py:153-155)

**Canvas coordinate transform (web/capture.js:256-274):**
- Files: `web/capture.js:256-274`
- Why fragile: Manual pixel coordinate scaling between display canvas and natural image size — off-by-one errors here send wrong points to backend
- Safe modification: Test with browser DevTools at multiple window sizes before deploy
- Test coverage: Playwright e2e test exercises browser flow (README.md:97-98)

## Scaling Limits

**Single-marker homography accuracy (backend/measurement/confidence.py:136-173):**
- Current capacity: Accurate within 6.35mm (1/4") tolerance when marker centered on opening, distance ratio < 8x
- Limit: Distance ratio > 16x produces > 4mm error (confidence.py:154), approaching redo threshold
- Scaling path: Phase 2 ARCore depth cross-validation (plan mentions this as independent signal), or multi-marker checkerboard calibration

**Supabase free tier storage (inferred from Supabase usage):**
- Current capacity: Unknown (depends on Supabase project tier)
- Limit: Each job stores 2 photos (original + annotated) — at ~2MB/photo average, 1000 jobs = 4GB
- Scaling path: Implement retention policy (delete photos older than 30 days, keep measurement records), or upgrade Supabase tier

**Synchronous request model (backend/api/routes/measure.py:78-178):**
- Current capacity: ~10-20 concurrent requests before worker saturation (estimate based on 3-5s processing time)
- Limit: Uvicorn default workers, no async queue
- Scaling path: Add Redis + Celery background workers, switch to job polling model

## Dependencies at Risk

**opencv-python-headless 4.10.0.84 (backend/requirements.txt:3):**
- Risk: No known CVEs, but version is recent (released ~2024)
- Impact: Core CV pipeline (marker detection, homography, annotation) depends on it
- Migration plan: N/A unless security issue found

**supabase 2.31.0 (backend/requirements.txt:7):**
- Risk: Community-maintained Python client, not official Supabase SDK
- Impact: Storage and database operations
- Migration plan: Switch to direct Postgres client (psycopg2) + Storage REST API if client stops being maintained

**Mangum adapter missing from requirements.txt (api/index.py:15):**
- Risk: `api/index.py` imports `mangum` but `requirements.txt` doesn't list it
- Impact: Vercel deployment will fail at runtime
- Fix: Add `mangum>=0.17.0` to `backend/requirements.txt`

## Missing Critical Features

**No user authentication:**
- Problem: Anyone with URL can submit measurements
- Blocks: Rate limiting per customer, job ownership, access control
- Workaround: Customer reference field is optional text — no verified identity

**No rate limiting:**
- Problem: No protection against DoS (intentional or accidental photo spam)
- Blocks: Production deployment without risk of abuse
- Fix: Add rate limiting middleware (slowapi, Redis-based) before public launch

**No job retrieval UI:**
- Problem: `GET /api/jobs/{job_id}` endpoint exists but no web page to view past jobs
- Blocks: Customer can't recover results if they close browser
- Workaround: Save job ID manually, query via curl/Postman

**HTTPS required for webcam in production (CLAUDE.md:54):**
- Problem: Browser webcam API requires HTTPS in production (works on localhost HTTP only)
- Blocks: Deployment to non-HTTPS hosting
- Status: Known limitation documented in CLAUDE.md, deployment guides cover HTTPS setup (Render, Vercel)

## Test Coverage Gaps

**Supabase integration not tested (backend/api/supabase_client.py:4-12):**
- What's not tested: Upload, insert, signed URL generation against real Supabase project
- Files: `backend/api/supabase_client.py:1-76`
- Risk: Runtime failures on first live deployment
- Priority: High — run smoke test before customer-facing launch

**Frontend error states (web/capture.js:350-365):**
- What's not tested: 5xx error handling, network timeout, malformed API response
- Files: `web/capture.js:332-373`
- Risk: User sees generic "could not reach server" for all failures
- Priority: Medium — current error messages are adequate for MVP

**Arch with extra points (web/capture.js:36, 266-268):**
- What's not tested: Arch measurements with extra points for better curve fit
- Files: `web/capture.js:36` (MAX_EXTRA_ARCH_POINTS = 3), `backend/api/routes/measure.py:110-113`
- Risk: Backend accepts `extra_arch_points` but no test confirms they improve accuracy
- Priority: Low — feature works, just not validated

**Docker deployment end-to-end (README.md:75-81):**
- What's not tested: Full production Docker deployment with real Supabase credentials
- Files: `backend/Dockerfile` (not read, inferred from README)
- Risk: Container builds and health check responds, but Supabase integration not verified in containerized environment
- Priority: Medium — test before recommending Docker deployment

**Vercel serverless function cold start (api/index.py:1-20):**
- What's not tested: Cold start time, `cv2.aruco` import in serverless environment
- Files: `api/index.py:1-20`
- Risk: First request after idle period may timeout waiting for OpenCV import
- Priority: Low — typical for serverless, user just retries

---

*Concerns audit: 2026-08-21*
