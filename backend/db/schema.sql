-- window-measure Phase 1 schema (Supabase Postgres).
--
-- NOT YET APPLIED to any live Supabase project as part of this build — this
-- session's tooling didn't include direct Supabase MCP execution access.
-- Apply via the Supabase SQL editor, `supabase db push`, or the Supabase MCP
-- in a session that has it, before the API can persist jobs. See README.md
-- "Before this goes in front of the client" for the full list of what's
-- implemented-but-unverified-live.

create extension if not exists "pgcrypto";

create table if not exists jobs (
    id uuid primary key default gen_random_uuid(),
    created_at timestamptz not null default now(),

    -- Who/what this job is for. Free text for Phase 1 customer self-serve.
    customer_reference text,
    -- SHA-256 hash of the one-time access token returned by POST /api/measure.
    access_token_hash text,
    access_token_hash text,

    opening_type text not null check (opening_type in ('rectangle', 'arch')),

    -- Diagnostic per the plan's output format: which capture path produced
    -- this job. Always 'marker_only' in Phase 1; Phase 2 (ARCore) would add
    -- 'arcore_depth' as a second value, not modify this column's meaning.
    capture_path text not null default 'marker_only',

    -- Structured numeric fields. Shape differs by opening_type:
    --   rectangle: {"width_mm": .., "height_mm": ..}
    --   arch: {"radius_mm": {"from_circle_fit":..,"from_direct_points":..},
    --          "springline_width_mm": {...}, "rise_mm": {...},
    --          "jamb_height_mm": .., "max_cross_check_discrepancy_mm": ..,
    --          "used_ellipse_fallback": bool}
    dimensions_mm jsonb not null,

    confidence_score int not null check (confidence_score between 0 and 100),
    confidence_band text not null check (confidence_band in ('high', 'medium', 'low')),
    flagged_for_verification boolean not null default false,
    flag_reasons text[] not null default '{}',

    -- Storage paths (bucket set by SUPABASE_STORAGE_BUCKET env var), not
    -- public URLs — the API issues signed URLs on read so photos aren't
    -- world-readable by default.
    original_photo_path text not null,
    annotated_photo_path text not null,

    -- Audit trail / reprocessing safety net (plan's explicit requirement):
    -- the exact points the customer tapped, in original-photo pixel space,
    -- plus the marker size assumed, so a job can be recomputed without
    -- asking the customer to re-tap if the pipeline improves later.
    raw_tapped_points_px jsonb not null,
    marker_size_mm numeric not null,

    -- Debug/QA factors behind the confidence score (squareness_error,
    -- off_perpendicular_deg, blur_score, marker_side_px, image_width_px,
    -- max_point_distance_from_marker_mm, arch_cross_check_discrepancy_mm).
    diagnostics jsonb not null default '{}'
);

create index if not exists jobs_created_at_idx on jobs (created_at desc);
create index if not exists jobs_flagged_idx on jobs (flagged_for_verification) where flagged_for_verification;

-- Row Level Security: customer access is scoped by the API access token, and
-- writes/reads go through the server-side service-role client.
-- Enabling RLS with no permissive policies still blocks the anon/public key
-- from touching this table directly, which is the safe default until an
-- auth model exists.
alter table jobs enable row level security;
