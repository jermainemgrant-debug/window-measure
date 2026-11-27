# window-measure — Database Migration Map

> **Status (2026-11-25): PLANNED, NOT IMPLEMENTED.** The app currently runs
> entirely on Supabase (Postgres + Storage) via `backend/api/supabase_client.py`.
> No code reads `DATABASE_URL`, MicroCeph, or Keycloak — this document and
> `MIGRATION-RUNBOOK.md` describe a possible future migration off Supabase.
> Treat everything below as a plan to revisit, not a description of the
> running system.

## Source
- Supabase PostgreSQL (cloud)
- Local DuckDB/SQLite (development)

## Target
- Charmed PostgreSQL on MicroK8s
- Schema: `window_measure`

## Tables to Migrate

| Table | Source | Target | Notes |
|---|---|---|---|
| measurements | Supabase | window_measure.measurements | Window opening measurements |
| clients | Supabase | window_measure.clients | Client records |
| sessions | Supabase | window_measure.sessions | Measurement sessions |
| audit_log | Supabase | window_measure.audit_log | Security audit trail |

## Migration Steps

1. Export data from Supabase: `pg_dump` or Supabase dashboard export
2. Create schema in Charmed PostgreSQL: `CREATE SCHEMA window_measure;`
3. Import data: `psql -f measurements.sql` etc.
4. Update application DATABASE_URL to point to Charmed PostgreSQL
5. Verify row counts match between source and target
6. Rotate Supabase keys (per CLAUDE.md security protocol)
7. Remove Supabase dependency after verification

## Connection String

```
DATABASE_URL=postgresql://USER:PASSWORD@CHARMED-PG-HOST:5432/window_measure
```

## Rollback

- Keep Supabase running until migration verified
- Point DATABASE_URL back to Supabase if issues arise
- Document rollback timestamp in STATE.md
