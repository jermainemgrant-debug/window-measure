# window-measure

**Status**: LIVE - PAID CLIENT WORK
**Created**: 2026-07-26 (approx)
**Phase**: MAINTAIN
**Last Updated**: 2026-08-21

---

## Vision
Enable accurate window measurement for custom window treatment ordering using only a smartphone camera and a printed reference marker (ArUco marker), eliminating the need for specialized measurement tools or on-site consultations.

## Goals
- [x] Computer vision pipeline for ArUco marker detection and homography-based measurement
- [x] FastAPI backend with Supabase persistence
- [x] Mobile-responsive web frontend with point-tapping interface
- [x] 18/18 test suite verified with 1.2-6.35mm accuracy bounds
- [x] Serverless deployment (Vercel)
- [ ] Public launch (CORS tightening required)
- [ ] Physical marker validation (print 200mm ArUco, test with real camera)
- [ ] Marketing/portfolio showcase

## Constraints
- **Budget**: Paid client work - production-ready quality required
- **Timeline**: Already deployed and verified
- **Tech Stack**: Python 3.12, FastAPI, OpenCV, Supabase (PostgreSQL + Storage), Vanilla JS frontend
- **Accuracy Requirement**: ±6.35mm (1/4 inch) precision for window measurements
- **Deployment**: Vercel serverless (AWS Lambda via Mangum adapter)
- **Security**: Zero-tolerance for exposed API keys (2026-07-26 incident remediated)

## Success Criteria
- [x] ArUco marker detection working (DICT_4X4_50)
- [x] Homography calibration (pixel → mm conversion)
- [x] Rectangle and arched window support
- [x] Confidence scoring with error budget estimation
- [x] 18/18 tests passing with real assertions
- [x] Security scan clean (no exposed secrets)
- [x] Supabase integration (storage + database)
- [ ] CORS configured for specific origin (currently wildcard)
- [ ] Physical marker test (printed ArUco vs tape measure ground truth)
- [ ] Public launch with client acceptance

## Architecture
See [.planning/codebase/ARCHITECTURE.md](.planning/codebase/ARCHITECTURE.md) for complete system diagram.

**High-level flow:**
```
Web Frontend (photo capture + point-tapping)
    ↓ POST /api/measure
FastAPI Backend (measurement pipeline)
    ↓ OpenCV ArUco detection → homography → dimensions
Supabase Backend (PostgreSQL + Storage)
```

## Current Status (2026-08-21)
- **Deployed**: Vercel serverless (LIVE)
- **Testing**: 18/18 tests passing
- **Security**: Clean (zero exposures, 2026-07-26 incident remediated)
- **Documentation**: Complete (8+ docs)
- **Known Issues**:
  - CORS wildcard (needs tightening before public launch)
  - Confidence scoring calibration gap (see CONCERNS.md)
  - Physical marker not yet tested
  - Signed URL expiration not surfaced to client

---

## Next Steps
1. Tighten CORS configuration (wildcard → specific origin)
2. Physical marker validation (print + test)
3. Public launch with marketing
4. Collect field data to recalibrate confidence scoring
