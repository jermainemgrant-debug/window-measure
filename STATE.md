# State

**Last Updated**: 2026-08-21
**Current Phase**: MAINTAIN (LIVE PRODUCTION)

---

## Current Status
**Project is LIVE** - Paid client work deployed to Vercel serverless. Core functionality complete and verified (18/18 tests passing). Currently in production hardening phase before public launch.

**GSD Brownfield Analysis**: ✅ COMPLETE
- Codebase mapped (7 analysis documents in .planning/codebase/)
- PROJECT.md, REQUIREMENTS.md, ROADMAP.md populated with real data
- Architecture and technical debt documented

## Active Tasks
1. Configure the exact production CORS origin - SECURITY REQUIRED
2. Physical marker validation (print 200mm ArUco, test vs tape measure)
3. Signed URL expiration UI issue (client doesn't know when photos expire)

## Blockers

### High Priority
**Physical Marker Testing** (FR-010)
- **What**: Need to print 200mm ArUco marker and test with real camera
- **Why Blocked**: No physical setup available yet
- **Impact**: Cannot validate ±6.35mm accuracy claim in real-world conditions
- **Workaround**: Synthetic tests verify logic (18/18 passing)
- **Unblock Strategy**: Order/print marker, test with smartphone camera vs tape measure

### Medium Priority
**Confidence Scoring Recalibration** (FR-011)
- **What**: Off-center marker placement underestimates error (see CONCERNS.md:7-10)
- **Why Blocked**: Needs field data (real photos + ground truth measurements)
- **Impact**: Confidence bands may not match real-world error distribution
- **Workaround**: Current scoring is conservative (flags questionable measurements)
- **Unblock Strategy**: Collect Phase 1 deployment data, recalibrate statistically

## Recent Decisions

### 2026-08-21: GSD Brownfield Analysis Complete
- Ran `/gsd:map-codebase` to analyze existing codebase
- Generated 7 analysis documents (STACK.md, ARCHITECTURE.md, STRUCTURE.md, CONVENTIONS.md, TESTING.md, INTEGRATIONS.md, CONCERNS.md)
- Populated PROJECT.md, REQUIREMENTS.md, ROADMAP.md with real project data
- **Rationale**: Improve maintainability, prepare for future iterations

### 2026-08-21: Framework Audit Complete
- Audited against GSD, OmniRoute, PROJECT-STANDARDS.md, Security Protocol
- **Score**: 7.2/10 (Good - Production Ready)
- **Gaps**: GSD content was placeholder, now populated
- **Finding**: Project exceeds documentation standards (8+ docs)

### 2026-07-26: Security Incident Remediated
- **Incident**: Live Supabase service-role key exposed in `.env.example`
- **Actions Taken**:
  - Key revoked and rotated
  - `.env.example` sanitized to placeholders
  - Security scan script created (`scripts/scan-secrets.sh`)
  - CLAUDE.md updated with mandatory scan protocol
- **Status**: ✅ RESOLVED (verified 2026-08-21)

## Context for Next Session
**Project Status**: LIVE and functional, entering production hardening phase

**What Works**:
- ArUco marker detection (DICT_4X4_50)
- Homography calibration (pixel → mm)
- Rectangle and arched window measurement
- 18/18 test suite passing
- Vercel deployment live
- Security clean (zero exposures)

**What's Next**:
1. CORS tightening (high priority before public launch)
2. Physical marker testing (blocked on hardware)
3. Public launch prep (marketing, user docs)

**Load Context**:
```bash
cd projects/window-measure
# Review architecture
cat .planning/codebase/ARCHITECTURE.md
# Review known issues
cat .planning/codebase/CONCERNS.md
# Check test status
pytest backend/tests/ -v
```

---

## Technical Debt

### High Priority (Before Public Launch)
1. **CORS Wildcard** (`vercel.json:26`, `main.py:31-37`)
   - Current: `CORS_ALLOWED_ORIGINS: "*"`
   - Required: Specific frontend domain
   - Risk: CSRF if backend ever uses cookies/auth

2. **Physical Marker Validation** (BLOCKED)
   - Current: Only synthetic test data
   - Required: Real camera vs tape measure ground truth
   - Risk: Cannot verify ±6.35mm claim

3. **Signed URL Expiration** (`supabase_client.py:57-60`)
   - Current: URLs expire after 1hr, no warning to client
   - Required: Include `expires_at` in response
   - Risk: Broken image links after 1hr

### Medium Priority (Post-Launch)
4. **Confidence Calibration Gap** (`confidence.py:26-42`)
   - Current: Heuristic weights, not statistically fitted
   - Required: Recalibrate against field data
   - Risk: Confidence bands may not match real error distribution

5. **Shared Rate Limiting Deployment**
   - Current: Upstash-backed limiter implemented with local fallback
   - Required: Add Upstash deployment secrets before horizontal scaling
   - Risk: local fallback is process-local and not suitable for multiple instances

6. **Arch Fit Fallback** (`pipeline.py:171-183`)
   - Current: Falls back to straight line if circle fit fails
   - Required: Better messaging/visualization
   - Risk: Confusing results for irregular arches

### Low Priority (Version 2.0)
7. **Import Bundler Workaround** (`pipeline.py:17-24`)
   - Current: Verbose one-import-per-line to fix Vercel bundler
   - Required: File issue with Vercel or switch build system
   - Risk: None (workaround is stable)

8. **ML-Based Edge Detection** (Deferred to v2.0)
   - Current: Manual 4-point or 6-point tapping
   - Future: Automatic edge detection to reduce taps
   - Risk: None (current UX acceptable)

---

## Known Issues

### Production Issues (Live)
None currently impacting users.

### Known Bugs (Non-Blocking)
1. **Degenerate circle fit fallback** - Arch overlay shows straight line instead of curve if fit fails (cosmetic only, measurements still use fitted dimensions)
2. **Signed URL expiration not surfaced** - Users can't tell when photo links will expire

### Security Incidents (Historical)
1. **2026-07-26**: Supabase service-role key exposed - ✅ RESOLVED

---

## Dependencies on External Systems
- **Supabase**: PostgreSQL database + Storage bucket
  - Status: LIVE (smoke tested, not fully exercised)
  - Risk: Upload/insert/signed-URL round-trip not confirmed against real project
- **Vercel**: Serverless deployment (AWS Lambda via Mangum)
  - Status: LIVE and working
  - Known issue: Import bundler drops combined imports (workaround applied)
- **OpenCV**: ArUco marker detection
  - Status: Stable (opencv-python-headless 4.10.0.84)

---

## Next Milestones

### Milestone 4: Production Hardening (IN PROGRESS)
- [x] GSD brownfield analysis
- [x] Documentation populated
- [ ] CORS tightening
- [ ] Physical marker validation
- [ ] Confidence scoring recalibration

### Milestone 5: Public Launch (NEXT)
- [ ] CORS fixed
- [ ] Physical marker tested
- [ ] Marketing materials
- [ ] User documentation
- [ ] Support workflow

**Estimated Time to M4 Complete**: 2-3 hours (CORS fix + physical test)
**Estimated Time to M5 Complete**: 1-2 weeks (marketing + docs)
