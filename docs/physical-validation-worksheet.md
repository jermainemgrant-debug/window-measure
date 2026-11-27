# Physical Validation Worksheet

Real-world verification against `README.md`'s open item #2: "print the marker card,
tape-measure real openings, compare." Fill this in as you go — tape-measure each
opening BEFORE photographing it, so you have independent ground truth.

**Printed marker check (do this once, before sample 1):**
Marker card printed at 100% scale (no "fit to page")? [ ] Yes
Calibration ruler on the printed card measures exactly what it says? [ ] Yes — if no, reprint before continuing.

---

## Sample log

| # | Opening type | Tape measurement (mm) | Marker placement | App measurement (mm) | Error (mm) | Confidence band | Flagged? | Pass/Fail |
|---|---|---|---|---|---|---|---|---|
| 1 | Rectangle — small (~600-900mm) | | Centered | | | | | |
| 2 | Rectangle — medium (~900-1200mm) | | Centered | | | | | |
| 3 | Rectangle — large (~1500mm+) | | Centered | | | | | |
| 4 | Rectangle — any | | **Off to the side (deliberate edge case)** | | | | | |
| 5 | Arch — springline/rise/radius | | Centered | | | | | |
| 6 | Arch — springline/rise/radius | | Centered | | | | | |
| 7 | Any — shadowed/backlit | | Centered | | | | | |

**For arches**, tape-measure and record all three: springline width, rise, and radius (or jamb height) — record the app's three numbers against each in the same row (use extra rows/notes below if you need more space per opening).

---

## Pass/fail criteria (tied to the app's real thresholds, not guessed)

**Corrected 2026-07-27:** the client's real reassembly tolerance is **1/4"
(6.35mm)**, not 3/4" (19mm) as this worksheet originally stated — see
`backend/measurement/confidence.py`'s `REASSEMBLY_LINE_MM`. This is a real
tightening, and synthetic testing (`backend/tests/test_pipeline_e2e.py`)
already found that even a clean, well-executed capture's baseline error
estimate (~5mm, from ordinary hand-tilt/blur alone, no marker-distance
penalty) now exceeds the flag threshold — i.e. most real jobs may end up
flagged under this line, not just deliberately bad ones. **This worksheet
is the real test of that finding** — watch specifically for how many of
samples 1-3/5-6 (the "good capture" ones) end up flagged despite careful
technique, not just sample 4.

- **Samples 1-3, 5-6 (good captures):** app measurement within ~3.5mm of tape measurement, confidence band **high** or **medium**, not flagged. If most of these DO get flagged despite careful technique, that confirms the synthetic-test finding in the real world — a real product problem to raise, not a worksheet error.
- **Sample 4 (deliberately off-center):** more error is OK here — but it MUST show **lower confidence and/or get flagged**. If this one comes back "high confidence," that's a real problem with the safety mechanism, not just an accuracy miss.
- **Sample 7 (shadow test):** marker must still detect reliably — this is specifically testing the printed white margin fix already shipped for this.
- **Hard fail, any sample:** real error over **6.35mm (1/4")** — the client's actual reassembly tolerance — **without being flagged**. That's a confidently-wrong result — the one outcome the whole confidence system exists to prevent.

---

## Notes / anything unexpected

(Anything that didn't fit the table — lighting conditions, phone model used, retakes needed, error messages, anything that felt harder than it should for a non-technical user.)

