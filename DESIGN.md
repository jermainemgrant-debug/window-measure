# Design

**Process note:** this project's visual world was committed directly rather than through Impeccable's interactive concept-seed/direction-roll flow, because that flow needs either a live decision-page (`serve-question.mjs`, which needs a browser this sub-agent session cannot open for a human to click) or the AskUserQuestion tool (not available in this orchestrator's toolset) — both genuinely absent here, not skipped for convenience. The direction below was chosen directly from PRODUCT.md's confirmed facts and Operate-mode guidance (system stacks and workhorse faces are the correct default for Operate, not an invention gap), self-checked against Impeccable's own generic-AI-pattern list (no cream ground, no gradient-text hero, no eyebrow labels, no default-dark-with-neon-accent). Xham should treat this as a real but reviewable decision, not a rubber-stamped default.

## Direction contract

**THESIS:** This is a measuring instrument doing a precise, one-time, financially consequential task — not a consumer app collecting engagement. The interface reads like a technical/trade instrument (blueprint and spec-sheet register) rather than a generic SaaS card-with-shadow onboarding flow. Refuses: cream/off-white default background, rounded-card-with-shadow-on-white genericism, gradient hero text, decorative icon tiles standing in for real content.

**OWN-WORLD:** Deep ink-blue/graphite ground (`#12213a`) with a faint blueprint grid texture on structural surfaces; near-white paper-toned content surfaces (`#f4f2ec`) for the actual working areas (photo, tap targets, results) so the task itself reads clearly against the instrument frame around it. One committed accent — safety amber (`#e8971c`) — reserved for the primary action and the confidence/flag indicator; this isn't an arbitrary brand color, it's the trade/construction safety-color convention the actual client's business already lives in. All measurement numerals render in a monospace face with tabular figures, like a spec sheet or caliper readout, distinct from UI copy.

**STORY:** A customer opens a link from WhatsApp, immediately understands this is a precise measuring tool (not a form, not a chatbot), follows a numbered instrument-panel-style step sequence, and trusts the confidence readout because it's rendered with the same seriousness as the dimensions themselves.

**FIRST VIEWPORT:** Mobile-first single column. Fixed step indicator strip at top (step N of 5, ink-blue ground). Below it, the current step's instruction in large, clear type on the paper-toned surface, the primary action (camera capture / next / submit) as a solid amber button anchored near the thumb zone at the bottom, not floated mid-content.

**FORM:** Restrained color strategy (correct default for an Operate surface per Impeccable's own guidance) + blueprint/technical-instrument register. No concept-seed roll was run (see process note above) — this is a directly-committed direction, disclosed as such.

## Tokens

### Color

| Role | Value | Use |
|---|---|---|
| `--ink` | `#12213a` | Structural/frame surfaces: step strip, footer, banners |
| `--ink-2` | `#1c3155` | Secondary structural surface (cards on ink ground) |
| `--paper` | `#f4f2ec` | Working-area surfaces: instruction cards, photo stage, results |
| `--paper-2` | `#e7e3d8` | Recessed/inset areas on paper (e.g. thumbnail wells) |
| `--ink-text` | `#12213a` | Body text on paper |
| `--paper-text` | `#f4f2ec` | Body text on ink |
| `--muted` | `#5b6b85` | Secondary/help text |
| `--accent` | `#e8971c` | Primary action, active step, confidence-high state |
| `--accent-ink` | `#3a2200` | Text on accent surfaces |
| `--warn` | `#c98a1a` on `#fff3d6` | Confidence-medium state |
| `--danger` | `#b3261e` on `#fbdedc` | Confidence-low / flagged state |
| `--line` | `#c9c3b2` | Hairline borders/dividers on paper |
| `--line-ink` | `#2e4570` | Hairline borders/dividers on ink |

Grid texture: a 24px blueprint-style grid at ~6% opacity of `--line-ink` on ink surfaces only — restrained, not literal graph paper.

### Type

- UI text: system sans stack (`-apple-system, "Segoe UI", Roboto, Arial, sans-serif`) — a workhorse face is correct for Operate; no display serif or expressive face needed here.
- Measurement numerals: `"IBM Plex Mono", ui-monospace, "SFMono-Regular", monospace` with `font-variant-numeric: tabular-nums` wherever a dimension, confidence score, or mm value renders — this is the one deliberate typographic signature of the direction (spec-sheet numerals reading distinctly from UI copy).
- Scale: 14/16/20/28/36px steps. Step instructions use 20-28px depending on length; numeric results use 28-36px.

### Component conventions

- Buttons: solid fill, 4px corner radius (not fully rounded — reads instrument-panel, not consumer-app), minimum 48px tap height.
- Cards/surfaces: 8px corner radius, 1px hairline border in `--line`/`--line-ink`, no drop shadows (flat, instrument-panel register — shadows are the generic-SaaS tell this direction refuses).
- Step indicator: horizontal strip, filled segments for completed/current steps in `--accent`, outline for upcoming.
- Confidence badge: pill with the confidence color role (`--accent`/`--warn`/`--danger`), always paired with the numeric score and band label as text, never color alone (accessibility — color-blind users must not lose this signal).
- Tap-point markers on the photo canvas: numbered amber dots with a thin ink outline, connecting lines in amber, labels in the mono numeral face.

## Platform notes

Mobile web, Android/Samsung-majority audience (confirmed, PRODUCT.md). No native platform guidance file loaded (platform = web, not ios/android/adaptive).

## What's provisional

Exact grid-texture SVG/CSS implementation and the precise tap-marker visual weight may adjust once built against a real photo — token values above are the durable decision, not pixel-final CSS.
