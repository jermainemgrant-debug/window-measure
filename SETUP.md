# SETUP.md — window-measure

Configuration manual: clone to running app, verified on this machine
(Windows 11, Python 3.12.10, `.venv` at repo root). Deeper docs live in
[README.md](README.md), [PRODUCT.md](PRODUCT.md), and [DESIGN.md](DESIGN.md) —
this file only covers install, configure, run, verify, and troubleshoot.

## 1. What this is

A computer-vision app that measures window and door openings (rectangles and
arches) from a customer-taken photo plus a printed ArUco reference marker card.
Customer self-serve via a mobile-web page; results include real-world mm
dimensions, a confidence score, and an annotated image. A materials estimator
(`POST /api/calculate`) turns a measurement into tile/paint/flooring quantities.

Architecture in one line: FastAPI + OpenCV/MediaPipe backend (`backend/`),
vanilla JS static capture page (`web/`), Supabase for photo/job storage.

## 2. Prerequisites

| Tool | Version | Check command | Expected |
|---|---|---|---|
| Python | 3.12 (tested on 3.12.10) | `python --version` | `Python 3.12.x` |
| pip | bundled | `pip --version` | any recent |
| Git | any | `git --version` | — |
| Supabase project | free tier OK | — | only needed for `/api/measure` persistence; everything else runs without it |
| Docker | optional | `docker --version` | only for container deploys |

Windows note: this repo was verified on Windows. Commands below use
`.venv\Scripts\python.exe`; on Linux/macOS substitute `.venv/bin/python`.

## 3. Install

```bash
git clone <repo-url> window-measure   # or use the existing checkout
cd window-measure

python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt   # pytest + httpx, for tests only
```

No codegen or build step. `web/` is plain HTML/CSS/JS served statically.
First import of OpenCV takes a few seconds; that is normal.

## 4. Configuration

Canonical template: [backend/.env.example](backend/.env.example). A synced
copy sits at [.env.example](.env.example) for root-level tooling.

For local uvicorn runs, create `backend/.env` (the backend loads it via
`python-dotenv` at startup):

```bash
cd backend
copy .env.example .env        # Windows; on *nix: cp .env.example .env
```

Then edit `backend/.env` **manually** — never paste real keys into chat or
into any file other than `.env`. `.gitignore` already covers `.env`.

| Variable | Required? | Where to get it | Example (placeholder) |
|---|---|---|---|
| `SUPABASE_URL` | For `/api/measure` only | Supabase dashboard → Project Settings → API → Project URL | `https://YOUR-PROJECT-REF.supabase.co` |
| `SUPABASE_SERVICE_KEY` | For `/api/measure` only | Supabase dashboard → API → `service_role` key (server-side only, never ship to `web/`) | `sb_secret_YOUR_SERVICE_ROLE_KEY_HERE` |
| `SUPABASE_STORAGE_BUCKET` | No | Supabase Storage bucket name; default `window-measure-photos` | `window-measure-photos` |
| `CORS_ALLOWED_ORIGINS` | Only for split frontend/backend dev | comma-separated origins of the `web/` server | `http://localhost:5500,http://127.0.0.1:5500` |
| `MARKER_SIZE_MM` | No | must match the printed marker card; default `150.0` | `150.0` |
| `MARKER_DICTIONARY`, `MARKER_ID` | No | must match `web/assets/marker-card.svg`; defaults `DICT_4X4_50` / `0` | — |
| `MAX_UPLOAD_SIZE_MB` | No | upload cap enforced before buffering; default `15`, max `100` | `15` |
| `RATE_LIMIT_MAX_REQUESTS` / `RATE_LIMIT_WINDOW_SECONDS` | No | in-process rate limit; defaults `30` / `60` | — |
| `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN` | No | Upstash Redis; leave blank for the in-process fallback. Set both in production if running >1 instance | blank |
| `WEB_DIR` | No | overrides where the API serves `web/` from; defaults to `<repo>/web` locally, `/app/web` in Docker | — |

**Graceful degradation:** the app boots and `/api/calculate`, `/health`,
`/docs`, and the static UI all work with no Supabase env vars. `POST
/api/measure` returns a structured 500 ("measurement storage is temporarily
unavailable") when `SUPABASE_URL`/`SUPABASE_SERVICE_KEY` are absent. Note the
known bug in section 8: a *configured but unreachable* Supabase (dead project,
DNS failure) currently escapes that handler and returns a bare 500.

Supabase schema: [backend/db/schema.sql](backend/db/schema.sql) (already
applied to the live project; re-run only for a fresh project).

## 5. Run

Backend (from `backend/`, so `api.main:app` resolves and `backend/.env` loads):

```bash
cd backend
..\.venv\Scripts\python.exe -m uvicorn api.main:app --reload --port 8000
```

Expected: uvicorn banner, app at `http://localhost:8000`. The API also mounts
`web/` at `/`, so `http://localhost:8000/` serves the capture UI directly.
Interactive docs at `http://localhost:8000/docs`.

Frontend (optional second server, for the classic split-dev setup):

```bash
cd web
..\.venv\Scripts\python.exe -m http.server 5500
```

Open `http://localhost:5500/`. If the backend isn't on `:8000`, set
`window.WINDOW_MEASURE_API_BASE` in the browser console or edit the `API_BASE`
constant in [web/capture.js](web/capture.js). If you use port 5500, add
`http://localhost:5500` to `CORS_ALLOWED_ORIGINS` in `backend/.env` and restart
uvicorn.

Docker (full app, one container serves API + web on :8000):

```bash
docker compose up --build     # repo root; needs the Supabase vars in .env or the environment
```

## 6. Verify

You know it works when all of these pass:

```bash
# 1. Test suite — expect 36 passed, 1 skipped (the skip is the opt-in live
#    Supabase test; it skips cleanly without credentials).
cd backend
..\.venv\Scripts\python.exe -m pytest tests -q
# verified 2026-11-26: 36 passed, 1 skipped in ~13s
```

With the backend running:

```bash
curl http://localhost:8000/health
# {"status":"ok"}

curl -o NUL -w "%{http_code}" http://localhost:8000/docs
# 200

curl -X POST http://localhost:8000/api/calculate -H "Content-Type: application/json" ^
  -d "{\"area_sqm\":1.08,\"material_type\":\"tiles\",\"unit_length_mm\":300,\"unit_width_mm\":300,\"waste_pct\":10}"
# {"material_type":"tiles","area_sqm":1.08,"waste_pct":10.0,"quantity":14.0,
#  "unit":"pieces","breakdown":{...,"area_with_waste_sqm":1.188,"net_pieces":12.0}}
# (verified live 2026-11-26)

curl -o NUL -w "%{http_code}" http://localhost:8000/api/jobs/some-id
# 401 — auth header required (proves the route is mounted)
```

Static server check (if running `web/` on :5500):

```bash
curl -o NUL -w "%{http_code}" http://localhost:5500/
curl -o NUL -w "%{http_code}" http://localhost:5500/capture.js
curl -o NUL -w "%{http_code}" http://localhost:5500/assets/marker-card.svg
# all 200 (verified 2026-11-26)
```

End-to-end proof of the measurement math lives in the pytest suite
(`test_pipeline_e2e.py` recovers known ground-truth dimensions within the
client's 6.35mm tolerance). The `/api/measure` happy path additionally needs a
**live** Supabase project — see section 8.

## 7. Simulations / examples

### Measure → calculate walkthrough (tiles)

The calculator accepts either a direct `area_sqm` or an `opening_type` +
`dimensions_mm` echo from a `/api/measure` response, so the server derives the
area itself (required for arches, which the client can't area-calculate).

**Step 1 — measure.** In the UI (or via API): upload a photo containing the
printed marker card, tap the 4 rectangle corners TL, TR, BR, BL, submit.
`POST /api/measure` returns a `MeasureResponse` whose `dimensions_mm` looks
like `{"width_mm": 900.0, "height_mm": 1200.0}` (rectangle) — for an arch it
returns `springline_width_mm.from_direct_points`, `rise_mm.from_direct_points`,
and `jamb_height_mm` instead. Requires live Supabase credentials.

**Step 2 — calculate.** Feed the measurement echo straight back:

```bash
curl -X POST http://localhost:8000/api/calculate ^
  -H "Content-Type: application/json" ^
  -d "{\"opening_type\":\"rectangle\",\"dimensions_mm\":{\"width_mm\":900,\"height_mm\":1200},\"material_type\":\"tiles\",\"unit_length_mm\":300,\"unit_width_mm\":300,\"waste_pct\":10}"
```

Expected response (verified live 2026-11-26 against a 1.08 sqm equivalent):

```json
{
  "material_type": "tiles",
  "area_sqm": 1.08,
  "waste_pct": 10.0,
  "quantity": 14.0,
  "unit": "pieces",
  "breakdown": {
    "unit_length_mm": 300.0,
    "unit_width_mm": 300.0,
    "unit_area_mm2": 90000.0,
    "area_with_waste_sqm": 1.188,
    "net_pieces": 12.0
  }
}
```

14 pieces = ceil(1.08 sqm × 1.10 waste / 0.09 sqm per tile). Same math works
for `"material_type":"flooring"`, and for `"paint"` use
`coverage_sqm_per_litre` + `coats` instead of unit dimensions (quantity comes
back in litres, rounded up to the nearest half litre). `waste_pct` defaults to
10 per material when omitted; omit both area sources to get a 422 explaining
the expected shape.

### Trying `/api/measure` without Supabase

With `backend/.env` emptied of `SUPABASE_*` vars, submit any valid photo+points
payload and expect HTTP 500 with body
`{"detail":"measurement storage is temporarily unavailable"}` — the CV
pipeline itself runs first, so a 422 "marker not found" instead means your
test photo lacks a detectable marker card (print
`web/assets/marker-card.html`).

## 8. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `POST /api/measure` → bare `Internal Server Error`, no JSON, UI says "Could not reach the server" | Supabase URL is configured but the project is dead/unreachable (NXDOMAIN, network down). `httpx.ConnectError` escapes the `SupabaseNotConfiguredError` handler at `backend/api/routes/measure.py:200`. **Known bug**, found in the 2026-11-26 evidence pass (`.artifacts/window-measure/report.md`) | Point `SUPABASE_URL` at a live project, or blank the vars for the clean structured 500. Proper fix: catch transport errors in `supabase_client` and return the same structured 500 — not yet implemented |
| `GET /api/jobs/{id}` → bare 500 even with no Supabase configured | `SupabaseNotConfiguredError` isn't caught in that route | Same as above; tracked as bug #2 in the evidence report |
| `Address already in use` / uvicorn won't bind :8000 or :8001 | Other local tools hold these ports — confirmed on this machine 2026-11-26 (PID-held listeners on both) | `--port 8002` (or any free port) and update `API_BASE`/`CORS_ALLOWED_ORIGINS` accordingly; find the holder with `netstat -ano \| findstr :8000` |
| `python -m http.server 5500` fails to bind | Port 5500 in use | Pick another port, e.g. `--port 5501`, and update CORS |
| Browser blocks webcam / `getUserMedia` fails | Camera needs a secure context; plain HTTP only works on `localhost`/`127.0.0.1` | Test on `localhost`, not a LAN IP; for remote testing use HTTPS (ngrok — see DEPLOY_WITH_NGROK.md) or the Docker/HTTPS deploy path |
| Browser camera prompt never appears | Permission previously denied | Click the camera icon in the address bar → allow; or OS Settings → Privacy → Camera |
| `/api/measure` → 422 "marker not found" | Photo lacks a legible ArUco marker, bad lighting/blur, or marker size mismatch | Re-print `web/assets/marker-card.html` at true 150mm (`MARKER_SIZE_MM`), fill frame with marker centered on the opening, retake in good light |
| `/api/measure` → 422 "points must fall inside the uploaded photo" | Tap coordinates outside image bounds | Retap inside the frame; the UI maps taps to image pixels |
| `/api/measure` → 429 | Rate limit: 30 req / 60s default | Wait a minute, or raise `RATE_LIMIT_MAX_REQUESTS` for local testing |
| Vercel deploy: `/api/measure` → 500 "storage unavailable" | `api/index.py` function omits the `supabase` package to stay small (see root `requirements.txt` comment) | Add `supabase==2.31.0` to root `requirements.txt`, or use the Docker/Coolify path instead |
| Tests fail at import (`api`/`measurement` not found) | Ran pytest from repo root | Run from `backend/` — the suite expects that cwd |

## 9. Deploy notes

- **Docker / Coolify:** root `Dockerfile` + `docker-compose.yml` build the
  backend and serve `web/` from the same container on :8000 — one deployable
  unit. Set `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `SUPABASE_STORAGE_BUCKET`,
  `CORS_ALLOWED_ORIGINS` (or rely on same-origin, which needs none) in the
  platform's env UI. Healthcheck path: `GET /health`.
- **Vercel:** static `web/` + serverless `api/index.py` via Mangum; see
  `vercel.json` and the storage caveat in section 8. Camera capture over
  WhatsApp-shared links needs HTTPS — Vercel provides it.
- Other guides in repo: DEPLOYMENT_GUIDE.md, RENDER_DEPLOYMENT.md,
  DEPLOY_WITH_NGROK.md, MIGRATION-RUNBOOK.md — prefer this file for the
  canonical local setup; those cover specific hosts.

## Verification log

Commands above were run on this machine on 2026-11-26: pytest 36 passed /
1 skipped; uvicorn booted and served `/health`, `/docs`, `/api/calculate`,
`/api/jobs` (401), and the mounted `web/` UI; `python -m http.server 5500`
served all static assets 200. Ports 8000/8001 were occupied by unrelated
local services during verification, so probes ran on :8002 — the documented
commands use :8000/:5500, which are free on a clean machine.
