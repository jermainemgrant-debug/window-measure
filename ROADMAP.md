# Roadmap

**Last Updated**: 2026-08-21

---

## Completed ✅

### Milestone 1: MVP Development (2026-07-26)
- [x] ArUco marker detection pipeline (OpenCV DICT_4X4_50)
- [x] Homography-based pixel→mm calibration
- [x] Rectangle window measurement (4-point tap)
- [x] Arched window measurement (6-point tap with circle fitting)
- [x] Confidence scoring with error budget estimation
- [x] FastAPI backend with CORS
- [x] Supabase integration (PostgreSQL + Storage)
- [x] Mobile-responsive web frontend
- [x] 18/18 test suite (pytest)

### Milestone 2: Deployment & Security (2026-07-26 - 2026-08-21)
- [x] Vercel serverless deployment (Mangum adapter)
- [x] Security incident remediation (2026-07-26 Supabase key exposure)
- [x] Security scan script created and integrated
- [x] .env handling verified (gitignore, placeholders in .env.example)
- [x] CLAUDE.md documentation with security protocol
- [x] SLA.md created for client delivery

### Milestone 3: Documentation & Quality (2026-08-21)
- [x] README.md (setup, usage, testing)
- [x] PRODUCT.md (vision, market fit, pricing)
- [x] DESIGN.md (UI/UX specifications)
- [x] DEPLOYMENT_GUIDE.md (multiple deployment options)
- [x] QUICK_TEST_GUIDE.md (testing workflow)
- [x] GSD framework bootstrapped
- [x] Codebase mapping (7 analysis documents)

---

## In Progress 🟡

### Milestone 4: Production Hardening (Current)
- [x] GSD brownfield analysis complete (.planning/codebase/)
- [x] PROJECT.md, REQUIREMENTS.md, ROADMAP.md populated with real data
- [x] CORS tightening (explicit origin required)
- [x] Scoped job access tokens and request validation
- [x] Upstash-compatible shared rate limiting
- [ ] Physical marker validation (print 200mm ArUco, test with camera)
- [ ] Confidence scoring recalibration (collect field data)

---

## Planned 📋

### Milestone 5: Public Launch (Next)
- [x] CORS configuration updated (no wildcard)
- [ ] Physical marker test complete (validated ±6.35mm accuracy)
- [ ] Marketing materials (portfolio showcase, case study)
- [ ] User documentation (how to print marker, take photos)
- [ ] Support workflow established

### Milestone 6: Field Deployment & Iteration (Future)
- [ ] Collect real usage data (photos + ground truth measurements)
- [ ] Recalibrate confidence scoring weights
- [ ] Address signed URL expiration UI issue
- [x] Rate limiting implementation; deploy Upstash credentials before scaling
- [ ] Monitoring & analytics dashboard

### Milestone 7: Version 2.0 Enhancements (Deferred)
- [ ] ML-based automatic edge detection (reduce manual tapping)
- [ ] Support for circular/irregular window shapes
- [ ] Client portal with measurement history
- [ ] Integration with fabrication systems
- [ ] PDF report generation

---

## Blocked 🔴

### Physical Marker Testing
**Blocker**: Requires printing 200mm ArUco marker and physical camera setup
**Impact**: Cannot validate real-world accuracy claims before public launch
**Workaround**: Synthetic tests verify logic (18/18 passing)
**Unblock**: Print marker, test with real camera vs tape measure

---

## Timeline

| Milestone | Start Date | Completion | Status |
|-----------|-----------|------------|--------|
| M1: MVP Development | ~2026-07-20 | 2026-07-26 | ✅ Complete |
| M2: Deployment & Security | 2026-07-26 | 2026-08-21 | ✅ Complete |
| M3: Documentation & Quality | 2026-08-21 | 2026-08-21 | ✅ Complete |
| M4: Production Hardening | 2026-08-21 | TBD | 🟡 In Progress |
| M5: Public Launch | TBD | TBD | 📋 Planned |
| M6: Field Deployment | TBD | TBD | 📋 Planned |
| M7: Version 2.0 | TBD | TBD | 📋 Deferred |

---

## Success Metrics

### Phase 1 (MVP) - ✅ ACHIEVED
- [x] 18/18 tests passing
- [x] Accuracy: ±1.2-6.35mm (synthetic tests)
- [x] Security scan clean (zero exposures)
- [x] Deployed to production (Vercel)

### Phase 2 (Production Hardening) - 🟡 IN PROGRESS
- [x] Documentation complete (8+ files)
- [ ] CORS tightened (currently wildcard)
- [ ] Physical marker validated
- [ ] Client acceptance for public launch

### Phase 3 (Public Launch) - 📋 PLANNED
- [ ] Portfolio showcase live
- [ ] User documentation complete
- [ ] First 10 public users
- [ ] <5% error rate on real measurements

### Phase 4 (Scale) - 📋 FUTURE
- [ ] 100+ measurements processed
- [ ] Confidence scoring recalibrated with field data
- [ ] <3% redo rate
- [ ] Client retention >80%

---

## Technical Debt Backlog

**High Priority** (Before Public Launch):
1. Configure exact production CORS origin in the deployment environment
2. Physical marker validation (print + test)
3. Signed URL expiration surfaced to client

**Medium Priority** (Post-Launch):
4. Confidence scoring recalibration (collect field data first)
5. Deploy Upstash credentials for shared rate limiting
6. Arch fit fallback messaging improvements

**Low Priority** (Version 2.0):
7. Import bundler workaround for Vercel (pipeline.py:17-24)
8. ML-based edge detection (reduce manual tapping)

---

## Decision Log

### 2026-07-26: Supabase Selected
- Chose Supabase over custom PostgreSQL for managed backend
- Rationale: Faster MVP, built-in storage + auth

### 2026-07-26: ArUco Markers Over QR Codes
- Chose ArUco (DICT_4X4_50) over QR codes for reference markers
- Rationale: Sub-pixel corner detection, better homography accuracy

### 2026-07-26: Vercel Serverless Over Always-On Server
- Chose Vercel serverless (AWS Lambda) over EC2/DigitalOcean
- Rationale: Zero idle cost, auto-scaling, simplified deployment

### 2026-08-21: GSD Framework Bootstrap
- Added GSD structure to existing live project
- Rationale: Improve maintainability, prepare for future iterations
