# Spec sheet format

Per-job output format, matching the plan's "Output/handoff format" section
(`C:\Users\Xham\.claude\plans\can-you-conduct-research-indexed-bee.md`). This
is the field list every job produces, whether the fabricator reads it from
the `web/` results screen, a `GET /api/jobs/{job_id}` response, or a printed
copy of `spec-sheet-template.html` filled from a job record.

## Fields

| Field | Source | Notes |
|---|---|---|
| Customer reference | customer-entered, optional | Name and/or phone number |
| Date | `created_at` | Job creation timestamp (UTC) |
| Capture path | `capture_path` | Always `marker_only` in Phase 1 — diagnostic field, becomes meaningful once Phase 2 (ARCore) adds `arcore_depth` as a second possible value |
| Opening type | `opening_type` | `rectangle` or `arch` |
| Numeric fields (rectangle) | `dimensions_mm.width_mm`, `dimensions_mm.height_mm` | mm primary, per the plan (confirm with client whether inches matter day-to-day — open item, see README) |
| Numeric fields (arch) | `dimensions_mm.radius_mm`, `.springline_width_mm`, `.rise_mm` (each computed two ways: `from_circle_fit` / `from_direct_points`), `.jamb_height_mm`, `.max_cross_check_discrepancy_mm` | The two-way computation and its cross-check discrepancy are shown explicitly, not just the final number — the plan calls for internal-consistency to be visible, not hidden |
| Confidence score | `confidence_score` | 0-100 |
| Confidence band | `confidence_band` | `high` / `medium` / `low` |
| Verification flag | `flagged_for_verification` + `flag_reasons` | Explicit, stated reasons when flagged (poor angle, blur, marker too far, arch cross-check disagreement) — never a blanket disclaimer, per the plan |
| Annotated image | `annotated_image_url` | Original photo with fitted boundary/arc and dimension lines overlaid (`measurement/annotate.py`) — hard requirement, not optional |
| Original photo | Supabase Storage, `original_photo_path` | Retained as an audit trail / reprocessing safety net |
| Raw tapped points | `raw_tapped_points_px` (stored, not shown on the customer-facing results screen) | Pixel coordinates of every point the customer tapped, kept so a job can be recomputed if the pipeline improves later without re-asking the customer to re-tap |

## Printable version

`spec-sheet-template.html` in this folder is the print-oriented layout of
the same fields, meant to be filled from a `GET /api/jobs/{job_id}` response
(manually today; a small fill script is a reasonable follow-up once there's
real job volume, not built in Phase 1 since it wasn't asked for and no
volume exists yet to justify it).
