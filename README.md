# window-measure

Computer-vision window-opening measurement app for a friend of Xham's who
runs an aluminium window installation business in Jamaica. Real, paid client
project, not a demo or portfolio piece.

**`window-measure` is a placeholder slug.** The business's real name hasn't
been collected yet — rename this folder and any branding once it is.

## The problem this solves

The business currently has to visit every prospective customer just to
measure the window opening (including tracing arched openings) before
quoting or fabricating. That site visit is the bottleneck. This app lets a
customer photograph their own opening (with a printed reference marker card
for scale) and get back real-world dimensions, a confidence score, and an
annotated image, without a visit for well-captured jobs.

## Full context

Read these two files first. Everything below assumes that context, it isn't
re-derived here:

1. **The approved architecture plan**: `C:\Users\Xham\.claude\plans\can-you-conduct-research-indexed-bee.md`
2. **The Phase 0 client-discovery brief**: `context/projects/window-measure-brief.md` (in the root AIOS repo, not this project folder)

Key facts from those docs, for quick reference: customer self-serve capture,
Android/Samsung-majority audience, arches are common (in MVP scope, not
deferred), real fabrication tolerance is **1/4" (6.35mm)** (corrected
2026-07-27 — brief D4 originally said 3/4"), distribution is a
WhatsApp-shared link (no app install).

## Phase 1 scope (this build)

**Marker-based mobile-web capture, covering both rectangular and arched
openings.** Human-assisted point tapping (no automatic segmentation — that's
an explicitly later, data-gated phase). No ARCore/native app (Phase 2). No
trained segmentation model (Phase 3).

```
window-measure/
├── PRODUCT.md, DESIGN.md      # Impeccable design-system records (see "How the web UI was designed" below)
├── backend/                   # FastAPI CV service
│   ├── api/                   # routes, Supabase client, Pydantic schemas
│   ├── measurement/           # marker_detect, rectify, arch_fit, confidence, annotate, pipeline
│   ├── db/schema.sql           # Supabase Postgres schema (applied live 2026-07-24 — see below)
│   ├── tests/                  # real synthetic-image tests, see "What was tested" below
│   ├── requirements.txt, requirements-dev.txt, Dockerfile, .env.example
├── web/                       # mobile-web capture flow (plain HTML/CSS/JS, no build step)
│   └── assets/marker-card.{svg,html}   # the printable reference marker
└── docs/spec-sheet-template.{md,html}  # per-job output format
```

## Running it locally

Backend:
```
cd backend
pip install -r requirements.txt
cp .env.example .env   # fill in SUPABASE_URL / SUPABASE_SERVICE_KEY once the project exists (see below)
uvicorn api.main:app --reload --port 8000
```

Web (any static file server works, e.g.):
```
cd web
python -m http.server 5500
```
Then set `window.WINDOW_MEASURE_API_BASE` in the browser console (or edit
`capture.js`'s `API_BASE` constant) if the backend isn't on
`http://localhost:8000`.

Docker (backend-only API): `docker build -t window-measure-backend backend/`
then `docker run -p 8000:8000 --env-file backend/.env window-measure-backend`.

Docker (full app, for Coolify): the root `Dockerfile` + `docker-compose.yml`
build `backend/` AND serve `web/` from the same container on port 8000 —
`docker compose up` from this directory is a complete deployment (still needs
Supabase env vars; see `.env.example`). Actually built and run during this build (not assumed): `docker build`
succeeded, the container's `/health` responded, `cv2.aruco` imported and
worked inside the container (confirms `opencv-python-headless` is a valid
swap for the `opencv-python` used in local dev), and a real synthetic photo
posted to `/api/measure` on the running container reached the same
Supabase-not-configured failure point the local tests did, meaning the full
CV pipeline runs correctly inside the container, not just at import time.

## What was tested (and how)

This was real, paid client work, so nothing here was claimed without
running it.

**CV pipeline** (`backend/tests/test_pipeline_e2e.py`,
`test_pipeline_module.py`, `test_api.py`, 18 tests total, all passing):
renders an actual ArUco marker via `cv2.aruco.generateImageMarker` (the same
call the backend's detector uses), warps it into a synthetic scene with a
KNOWN ground-truth homography, draws a rectangular or arched opening at
KNOWN real-world dimensions, and runs the full detect -> homography ->
measure -> confidence -> annotate pipeline against it, checking the result
against the known answer. Also exercises the FastAPI endpoint directly
(upload validation, content-type/size limits, corrupt-file handling, error
responses) via `TestClient`, and the full browser flow via Playwright
against a live local server (see below).

Measured results, marker centred on the opening (the recommended capture
technique — see below):
- Rectangle (900x1200mm): 1.8mm / 0.9mm error on width/height
- Rectangle with 2px simulated tap jitter: 2.2mm / 0.7mm error
- Arch (1000mm springline, 350mm rise, 900mm jamb): 1.2-4.6mm error across
  radius/springline/rise, both independent computation paths (circle-fit vs.
  direct) agreeing within 0.1-1mm
- Comfortably inside the client's real reassembly tolerance — **corrected
  2026-07-27 to 1/4" (6.35mm), not the 3/4" (19mm) discovery brief D4
  originally recorded.** Two of the above (arch jamb height at 5.8mm,
  and a separate off-centre-marker test at 5.7mm — see
  `backend/tests/test_pipeline_e2e.py`) now run with under 1mm of margin,
  not the large margin the 19mm line gave them. A real, more significant
  finding: a genuinely clean capture's baseline confidence-heuristic error
  estimate (~5mm, from ordinary hand-tilt/blur alone) now exceeds the
  tightened flag threshold — meaning most real jobs may get flagged for
  on-site verification at this tolerance, not just badly-executed ones. See
  that test file's `test_confidence_scoring_flags_bad_capture` docstring.
  Physical validation (below) is the real test of whether this holds up
  outside synthetic data.

**Honest limitation on "tested":** this is real geometric/algorithmic
validation against KNOWN synthetic ground truth, not a physical test against
a real printed marker card and a real tape-measured window opening (the
plan's actual stated verification step). No printed card or real opening
existed to photograph in this build environment. **Before this goes in
front of the client, run the plan's real verification step**: print
`web/assets/marker-card.html`, measure a few real openings (rectangular and
arched) with a tape measure, photograph them per the app's instructions, and
compare.

**Web UI**: full click-through flow (instructions -> opening type -> photo
upload -> tap 4/5+ points -> submit -> result/error display) run against a
live local backend via Playwright, twice: once confirming the happy path
reaches the backend and the pipeline genuinely runs (verified by the
failure point being "Supabase not configured," not a CV error), and once
confirming the "no marker detected" 422 error displays correctly and the
customer can navigate back to retake the photo without reloading the page.
Zero JS console/page errors in either run.

Job access is scoped: a successful measurement response returns a one-time
access token. Clients must send it as `X-Job-Access-Token` when retrieving a
job with `GET /api/jobs/{job_id}`. Existing rows created before this migration
do not have a token and cannot be retrieved through the protected endpoint.

## A real, tested finding that changed the build

Testing (`backend/tests/test_pipeline_e2e.py`) found that a single 4-point
ArUco marker homography is an EXACT fit through only 4 points, so tiny
(0.1-0.8px) sub-pixel corner-detection noise gets extrapolated into
real-world error that grows with how far a tapped point is from the marker,
relative to the marker's own printed size. This drove three real changes,
not hypothetical ones:

1. Default printed marker size raised to **150mm** (`measurement/marker_detect.py`)
2. The marker card design was changed to include a **white quiet-zone
   margin** around the ArUco pattern (`MARGIN_FRACTION` in
   `marker_detect.py`) — testing showed a bare pattern with no margin
   detects unreliably against a dark background (e.g. a customer holding it
   in front of a shadowed window opening), which was a much bigger error
   source than raw corner-detection noise
3. The web capture flow instructs customers to **centre the marker card on
   the opening**, not place it in a corner (`web/index.html`,
   `web/capture.js` capture-step hint text) — confirmed by testing to be the
   single biggest lever available in Phase 1 for staying inside the client's
   reassembly tolerance (1/4"/6.35mm as of 2026-07-27, was 3/4"/19mm)
4. `measurement/confidence.py` has a distance-based penalty fit to the
   measured error curve (see that file's docstring for the actual data
   points), so a badly-placed marker gets flagged even when every other
   signal (blur, angle, marker squareness) looks clean

This is exactly the kind of thing the plan's own "why not marker-only alone"
section predicted — a single-marker technique is real and useful but has a
real accuracy ceiling, which is why Phase 2 (ARCore) is the actual "fully
remove the site visit" answer, not this phase alone.

## How the web UI was designed

Per this repo's `CLAUDE.md` pre-ship gate, `web/` (real user-facing UI) went
through Impeccable's design loop: `init` (wrote `PRODUCT.md`) -> direct
world-commitment (wrote `DESIGN.md`) -> build -> mechanical `detect.mjs`
scan -> critique (degraded single-context, disclosed) -> polish -> this
audit summary.

**Disclosed substitution**: this orchestrator sub-agent had no interview
mechanism (no `AskUserQuestion` tool, no decision-page browser flow) and no
sub-agent/Task tool to run Impeccable's normal dual-agent critique. Both are
genuine tooling gaps in this session, not shortcuts taken for convenience —
disclosed per Impeccable's own fallback rules. `PRODUCT.md` was written by
inferring from the already-real Phase 0 discovery brief (every inferred
fact is marked `[inferred]`); the visual direction in `DESIGN.md` was
committed directly rather than through the interactive concept-seed roll.
**Xham should review `PRODUCT.md` and `DESIGN.md` and correct anything
wrong** rather than treat them as settled.

Real issues found and fixed during critique/polish (verified via actual
Playwright screenshots at each step, not assumed):
- A layout bug (`flex:1` + `margin-top:auto`) left a large dead gap between
  content and the primary button on short screens; replaced with a proper
  fixed bottom action bar.
- Two real WCAG contrast failures: secondary/ghost button text at 2.98:1 on
  the dark ground (needs 4.5:1), and an overly broad CSS selector
  (`.screen .btn--outline`) that made the "Measure another window" button
  nearly invisible (ink-colored text on the ink background, ~1:1 contrast).
  Both fixed and re-verified via computed WCAG contrast math and screenshots.
- No visible keyboard focus indicator; added explicit `:focus-visible`
  styling.
- A security/UX issue: raw backend error detail (mentioning env var names)
  was shown directly to the customer on server errors; fixed to show a
  generic message to the customer and log the real detail to console only.
- Missing back-navigation from several steps (a rejected submission left
  the customer stuck on the details screen with no way to retake the
  photo); added.
- Five em-dashes in `marker-card.html`'s body copy (flagged by Impeccable's
  detector, also a voice-guide violation per this repo's `references/voice.md`
  register); rewritten.

One advisory-level detector finding was reviewed and kept deliberately: a
faint blueprint-grid background on the ink-colored structural surfaces
only. The detector's own description explicitly carves out an exception for
"actual canvas, map, blueprint, or measurement surfaces" — this is a window
*measurement* app with a directly-committed blueprint/instrument visual
direction (see `DESIGN.md`), so this is the documented exception, not an
unexamined default.

## Open items before this goes in front of the client

1. ~~Supabase not yet wired up live.~~ **Done (2026-07-24).** Live project
   `window-measure` provisioned (org "jermainemgrant-debug's Org", region
   us-east-1, Free tier — $0/mo), `db/schema.sql` applied, private Storage
   bucket `window-measure-photos` created (15MB limit, image mime-types
   only). Verified with a real round trip through the actual FastAPI
   endpoint, not just direct DB access: `backend/tests/test_api.py::test_live_supabase_round_trip`
   posts a real photo to `/api/measure`, confirms a real 200 with real
   dimensions and real signed URLs, reads it back via `GET /api/jobs/{id}`,
   then deletes exactly what it created — independently confirmed via direct
   SQL afterward that the table and bucket were left clean. That test
   `skipif`s automatically when no real credentials are present, so the
   suite still passes cleanly on a fresh clone.
   - **Real bug found and fixed getting here**: `requirements.txt` pinned
     `supabase==2.9.1`, which validates API keys against a regex expecting
     the old JWT format only — it rejected the new `sb_secret_...`-format
     service-role key Supabase's dashboard now issues with
     `SupabaseException: Invalid API key`. Upgraded to `supabase==2.31.0`,
     which accepts the new key format; re-ran the full suite to confirm
     nothing else regressed.
   - **A second real gap found and fixed**: `requirements.txt` listed
     `python-dotenv` but nothing ever called `load_dotenv()` — `.env` was
     never actually being read by the app. Added `load_dotenv(override=False)`
     to the top of `api/main.py` (before any Supabase-config-reading import
     runs). Without this, a correctly-filled-in `.env` would have silently
     done nothing.
2. **Real physical verification not done** (see "What was tested" above) —
   print the marker card, tape-measure real openings, compare.
3. **Business name/branding** not yet collected — this folder's slug and the
   UI's neutral (no invented brand) treatment are both placeholders pending
   that.
4. **CORS_ALLOWED_ORIGINS and MARKER_SIZE_MM** default values in
   `.env.example` need to be set for the actual deployed web/ origin before
   sharing a real link.
5. Two honest, disclosed a11y/perf gaps, not blocking for this audience but
   worth knowing: the tap-point canvas interaction has no keyboard
   equivalent (pointer/touch-only — reasonable given the confirmed
   mobile-self-serve audience, but a real gap for a keyboard-only user), and
   the canvas holds a full-resolution photo bitmap in memory, which hasn't
   been tested on an actual low-end Android device.
6. **Inches vs. mm**: output is mm-primary per the plan; confirm with the
   client whether inches matter day-to-day (an open question the plan
   itself flagged, not resolved here).

## Pre-ship quality gate status

Per root `CLAUDE.md`: `web/` (real UI) went through Impeccable's
critique -> polish loop (see above, real issues found and fixed). A manual
security review was run on the upload endpoint and general code (no
sub-agent/slash-command access to `/security-review` or `/code-review`
tools in this session — findings below are from direct inspection, not
assertion):

- Upload endpoint validates content-type against an allowlist, caps size
  before fully buffering, decodes via `cv2.imdecode` (rejects anything that
  isn't a real image regardless of claimed content-type/filename), and never
  uses user input to build a filesystem path, SQL string, or shell command
  (Storage paths are UUID + date, generated server-side).
- No hardcoded secrets found in the codebase (checked).
- Supabase service-role key is server-side only (`api/supabase_client.py`),
  never reaches `web/`.
- Client-side XSS: all backend-sourced strings rendered into the results
  screen go through `escapeHtml()` or `textContent`, verified by reading
  every `innerHTML` call site in `capture.js`.
- `CORS_ALLOWED_ORIGINS` has no permissive default. Set it to the exact
  customer-facing origin before deployment (also called out in `.env.example`
  and `api/main.py`).

Rate limiting uses Upstash Redis when both `UPSTASH_REDIS_REST_URL` and
`UPSTASH_REDIS_REST_TOKEN` are configured. Without them, local development
uses an in-process limiter and should not be scaled horizontally.
