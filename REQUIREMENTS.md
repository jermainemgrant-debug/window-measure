# Requirements

**Last Updated**: 2026-08-21
**Status**: LIVE (Phase 1 Complete, Phase 2 security hardening complete; external launch gates remain)

---

## Phase 1: MVP (COMPLETE ✅)

### FR-001: ArUco Marker Detection
- [x] Detect ArUco markers using OpenCV (DICT_4X4_50 dictionary)
- [x] Extract 4 corner points with sub-pixel accuracy
- [x] Handle marker at various distances and angles
- **File**: `backend/measurement/marker_detect.py`
- **Tests**: 3 test cases in `test_pipeline_module.py`

### FR-002: Homography-Based Calibration
- [x] Compute homography matrix from marker corners
- [x] Convert pixel coordinates to millimeter measurements
- [x] Support 200mm reference marker size
- **File**: `backend/measurement/rectify.py`
- **Tests**: Verified in end-to-end tests

### FR-003: Rectangle Window Measurement
- [x] Measure width and height from 4 tapped points
- [x] Calculate dimensions using homography calibration
- [x] Accuracy: ±1.2-4.6mm (straight windows)
- **File**: `backend/measurement/pipeline.py` (lines 94-129)
- **Tests**: 6 test cases covering various marker placements

### FR-004: Arched Window Measurement
- [x] Support 6-point tap (4 corners + 2 springline points)
- [x] Circle fitting for arch curve
- [x] Calculate arch radius, apex height, total height
- [x] Accuracy: ±6.35mm (1/4 inch tolerance)
- **File**: `backend/measurement/pipeline.py` (lines 130-183), `arch_fit.py`
- **Tests**: 2 test cases (centered marker, off-center marker)

### FR-005: Confidence Scoring
- [x] Error budget estimation based on marker placement
- [x] Confidence levels: HIGH, MEDIUM, LOW
- [x] Flagging threshold for unreliable measurements
- **File**: `backend/measurement/confidence.py`
- **Known Issue**: Calibration gap for off-center markers (see CONCERNS.md)

### FR-006: Web Frontend
- [x] Photo capture interface (mobile-responsive)
- [x] Point-tapping UI (4-point or 6-point modes)
- [x] Results display with dimensions overlay
- **Files**: `web/index.html`, `web/capture.js`

### FR-007: API Endpoints
- [x] POST /api/measure (submit measurement job)
- [x] GET /api/jobs/{id} (retrieve results)
- [x] GET /health (healthcheck)
- **File**: `backend/api/routes/measure.py`
- **Tests**: API integration tests in `test_api.py`

### FR-008: Supabase Persistence
- [x] Store job records in PostgreSQL
- [x] Upload photos to Supabase Storage
- [x] Generate signed URLs for photo access
- **File**: `backend/api/supabase_client.py`
- **Schema**: `backend/db/schema.sql`

---

## Phase 2: Production Hardening (IN PROGRESS 🟡)

### FR-009: Security Hardening
- [x] Zero hardcoded credentials (uses .env)
- [x] Security scan mandatory before commits
- [x] CORS tightening with explicit origins only
- [x] Scoped access tokens for job retrieval
- [x] Rate limiting with optional shared Upstash Redis backend
- **Status**: Complete in code; configure deployment secrets before launch

### FR-010: Field Validation
- [ ] Print 200mm ArUco marker
- [ ] Test with real camera vs tape measure ground truth
- [ ] Validate ±6.35mm accuracy claim in real-world conditions
- **Status**: BLOCKED (requires physical marker)

### FR-011: Confidence Recalibration
- [ ] Collect field data (photo + ground truth measurements)
- [ ] Recalibrate confidence scoring weights
- [ ] Address off-center marker calibration gap
- **Status**: DEFERRED (needs Phase 2.2 field data)

### FR-012: Error Handling Improvements
- [ ] Surface signed URL expiration to client
- [ ] Better arch fit fallback messaging
- [ ] Client-side validation feedback
- **Status**: PLANNED

---

## Phase 3: Public Launch (PLANNED 📋)

### FR-013: Marketing Integration
- [ ] Portfolio showcase page
- [ ] Case study documentation
- [ ] Demo video/screenshots
- **Status**: PLANNED

### FR-014: Client Onboarding
- [ ] User documentation (how to print marker, take photos)
- [ ] Troubleshooting guide
- [ ] Support contact flow
- **Status**: PLANNED

### FR-015: Monitoring & Analytics
- [ ] Usage metrics (jobs submitted, success rate)
- [ ] Error rate tracking
- [ ] Performance monitoring
- **Status**: PLANNED

---

## Out of Scope

### Not Included in Current Version
- Multi-window batch processing
- PDF report generation
- Mobile app (native iOS/Android)
- Offline mode
- 3D room scanning
- Integration with window treatment e-commerce

### Explicitly Rejected
- Manual measurement entry (defeats core value prop)
- Support for non-ArUco reference markers

---

## Deferred to Future Versions

### Version 2.0 Candidates
- Machine learning for automatic window edge detection (reduce manual tapping)
- Support for circular/irregular window shapes beyond arches
- Client portal with measurement history
- Integration with fabrication systems

---

## Requirements Traceability

| Requirement | Status | Tests | Files |
|-------------|--------|-------|-------|
| FR-001 | ✅ Complete | 3 tests | marker_detect.py |
| FR-002 | ✅ Complete | E2E tests | rectify.py |
| FR-003 | ✅ Complete | 6 tests | pipeline.py (rect) |
| FR-004 | ✅ Complete | 2 tests | pipeline.py (arch), arch_fit.py |
| FR-005 | ✅ Complete | Implicit | confidence.py |
| FR-006 | ✅ Complete | Manual | web/ |
| FR-007 | ✅ Complete | API tests | routes/measure.py |
| FR-008 | ✅ Complete | Smoke test | supabase_client.py |
| FR-009 | 🟡 Partial | Security scan | .env, CORS config |
| FR-010 | ⏸️ Blocked | N/A | (requires hardware) |
| FR-011 | ⏸️ Deferred | N/A | confidence.py |
| FR-012 | 📋 Planned | N/A | - |
| FR-013 | 📋 Planned | N/A | - |
| FR-014 | 📋 Planned | N/A | - |
| FR-015 | 📋 Planned | N/A | - |

---

**Total Requirements**: 15
**Complete**: 8 (53%)
**In Progress**: 1 (7%)
**Planned**: 3 (20%)
**Blocked**: 1 (7%)
**Deferred**: 2 (13%)
