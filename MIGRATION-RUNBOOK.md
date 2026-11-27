# window-measure — Migration Runbook

**Project:** window-measure  
**Phase:** P0 (Paid client work)  
**Date:** 2026-11-25  
**Status:** 🟡 Planned — not started. The app still runs on Supabase; no code
path uses Charmed PostgreSQL, MicroCeph, or Keycloak yet. Steps below are a
proposal, not a description of deployed infrastructure.

**Deploy note:** the root `Dockerfile` + `docker-compose.yml` now build the
real FastAPI app (`backend/`) and serve `web/` from the same container on
port 8000. They do NOT provision Postgres/Keycloak/MicroCeph — those would
need to be added deliberately if this migration is ever approved.

---

## Pre-Migration Checklist

- [ ] Read project CLAUDE.md (security protocol, never expose keys)
- [ ] Run `bash scripts/scan-secrets.sh` — clean
- [ ] Backup current Supabase data
- [ ] Provision Charmed PostgreSQL on MicroK8s
- [ ] Provision MicroCeph bucket for image storage
- [ ] Provision Keycloak realm for auth

---

## Migration Steps

### Step 1: Create Charmed PostgreSQL schema
```sql
CREATE SCHEMA window_measure;
CREATE TABLE window_measure.measurements (...);
CREATE TABLE window_measure.clients (...);
CREATE TABLE window_measure.sessions (...);
CREATE TABLE window_measure.audit_log (...);
```

### Step 2: Export data from Supabase
```bash
pg_dump $SUPABASE_DB_URL > window-measure-backup.sql
```

### Step 3: Import to Charmed PostgreSQL
```bash
psql $CHARMED_PG_URL -f window-measure-backup.sql
```

### Step 4: Build Docker image
```bash
cd projects/window-measure
docker build -t window-measure:latest .
# or backend-only: docker build -t window-measure-backend backend/
```

### Step 5: Deploy to Coolify
- Add `window-measure` service in Coolify
- Connect `docker-compose.yml`
- Set environment variables from `.env.example` (fill manually)
- Deploy

### Step 6: Verify
- Run health check: `curl http://localhost:5000/health`
- Verify measurements load from Charmed PostgreSQL
- Verify image uploads to MicroCeph
- Verify Keycloak auth works

### Step 7: Rotate keys & cutover
- Rotate all Supabase keys (per CLAUDE.md security protocol)
- Update DNS/traffic to Coolify deployment
- Remove Supabase dependency after 7-day verification period

---

## Post-Migration Verification

- [ ] Health check passes
- [ ] Measurements load from Charmed PostgreSQL
- [ ] Image uploads work via MicroCeph
- [ ] Keycloak authentication works
- [ ] Security scan clean
- [ ] Tests pass (if applicable)

---

## Rollback Plan

- Keep Supabase running for 7 days post-migration
- If issues: point DATABASE_URL back to Supabase
- Document rollback in STATE.md
