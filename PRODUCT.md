# Product

<!-- impeccable:product-schema 1 -->

**Note on how this file was produced:** written by an autonomous orchestrator sub-agent with no interview mechanism available (no AskUserQuestion tool, no decision page in this tool surface — confirmed, not assumed). Per Impeccable's own init.md fallback, every fact below is inferred from the existing Phase 0 discovery brief (`context/projects/window-measure-brief.md`) and the approved architecture plan (`C:\Users\Xham\.claude\plans\can-you-conduct-research-indexed-bee.md`), both already the product of a real discovery conversation with the client's friend. Facts inferred rather than directly stated are marked `[inferred]`. Xham should review this file and correct anything wrong before it's treated as settled.

## Platform

web

## Users

Two distinct users, only one of whom this Phase 1 surface (`web/`) is built for:

- **Primary (this surface): the aluminium window installation business's prospective customers** in Jamaica. They photograph their own window opening on their own phone — majority Android, specifically Samsung (discovery brief D2) — self-serve, no staff involved (D1). They arrive via a link shared in a WhatsApp chat (D5), not an app-store install. `[inferred]` Likely low tolerance for friction or ambiguity — this is a favor to themselves (getting a quote without a site visit), not a task they're invested in learning a tool for.
- **Secondary (not this surface, but the audience for the OUTPUT): the friend's fabrication business** — reads the resulting spec sheet (`docs/spec-sheet-template.*`) to quote and cut. Not a `web/` user in Phase 1; relevant context for what the annotated image and dimensions must communicate clearly.

## Product Purpose

Removes the fabricator's forced site visit for measuring window openings (including arched openings) by letting the customer capture a photo themselves, using a printed reference marker card for scale recovery. Success = a spec-sheet-quality measurement (dimensions + confidence + annotated image) the fabricator can act on without visiting, for the majority of well-captured jobs, with a clear, specific flag (not a blanket disclaimer) on the minority that need on-site verification.

## Positioning

`[inferred]` A neighboring "just email us a photo" approach could not truthfully claim numeric dimensions with a stated confidence/error margin — this is what a bare photo-upload contact form cannot do. The reference-marker + tap-to-measure + confidence-scored approach is the mechanism that makes the numbers trustworthy enough to fabricate from, not just illustrative.

## Operating Context

- Customer holds/places a printed marker card (`web/assets/marker-card.html` — print instructions with an in-page calibration ruler, since print scaling errors silently corrupt every downstream measurement) at or near the window opening, then photographs it with their phone's native camera via this page.
- Real-world capture conditions: variable lighting (Jamaica, likely a mix of bright exterior daylight and interior shadow), phones of varying camera quality, a non-technical user tapping points on their own screen — not a controlled studio environment.
- Testing during the Phase 1 build (`backend/tests/test_pipeline_e2e.py`) found the single biggest accuracy driver is how close the tapped points are to the marker relative to the marker's own size — this is why the capture flow's instructions must tell the customer to position the marker roughly centred ON the opening, not off to one side, and this constraint should visibly shape the instructions step, not just live in a code comment.
- No customer accounts/login in Phase 1 (D1's self-serve framing implies low-friction, not authenticated).

## Capabilities and Constraints

- Confirmed: rectangular AND arched openings both in scope (D3) — the opening-type choice and the arch point-tapping sequence (5 named points, not just 4 corners) are core, not an edge case.
- Confirmed: mobile-web only, reached via a shared link, no native app in Phase 1 (D5).
- Confirmed: output must show the customer their result (dimensions, confidence, annotated image) — this is the last screen of the flow, not solely a backend record.
- `[inferred]` No payment/checkout in this flow — it's a quoting input, not a transaction.
- `[inferred]` Business name for branding is not yet collected (see README) — this surface should not fabricate a business name/logo it doesn't have.
- Undecided: whether the friend's business wants any staff-facing review/approval step before a flagged (or even a clean) job reaches him — out of scope for this Phase 1 customer-facing surface; assume the spec sheet/job record is what he consults directly (per Output/handoff format in the plan).

## Brand Commitments

None yet — business name not collected (see README's placeholder-slug note). This surface should use neutral, trustworthy visual language rather than inventing a brand identity that would need to be redone once the real name/brand exists.

## Evidence on Hand

- Phase 0 discovery brief (`context/projects/window-measure-brief.md`) — real, from an actual conversation with the client's friend.
- Architecture plan with resolved technical tradeoffs (`C:\Users\Xham\.claude\plans\can-you-conduct-research-indexed-bee.md`).
- Real, tested pipeline behavior and limitations (`backend/tests/test_pipeline_e2e.py`, `backend/README` findings) — no fabricated case studies, testimonials, or metrics exist for this project and none should be invented for this surface.

## Product Principles

1. Clarity over polish for a one-time, high-stakes task: a customer doing this once, on a real quote for real money, needs to know exactly what to do at each step more than they need delight.
2. Never let the customer submit ambiguity silently — validate tap counts/order before submit, and make the confidence/flag result impossible to miss on the results screen (this is the safety mechanism the whole architecture depends on).
3. Design for the printed marker card as a physical object the flow depends on — the instructions step must treat "print this correctly" as seriously as the digital steps, because a scaling error there silently corrupts every measurement after it.
4. No invented brand identity — neutral, credible visual language until the business's real name/brand exists.

## Accessibility & Inclusion

`[inferred]` No explicit standard was confirmed with the client. Given the audience (general public, self-serve, on their own Android phones, plausibly older or less tech-comfortable customers of a home-improvement trade business), default to solid practical accessibility: real tap-target sizes, readable contrast and font sizes, and instructions that don't assume prior app fluency — rather than assuming a technical or young audience.
