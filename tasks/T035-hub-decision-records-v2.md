---
id: T035
title: Decision records v2 (stable anchors, typed values)
status: retired
implementer: codex
reviewer: codex
branch: codex/T035-hub-decision-records-v2
depends_on: [T026]
area: [hub, content]
scope: [hub/server/{decisions,files}.js, hub/server/schema/**, hub/public/pages/decisions.js, hub/README.md, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-gameplay, critic-data, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Follow-ups from the T026 review (critic-gameplay, critic-ui).

1. Knowledge question anchors derive from the question text (slug), not
   its position, so reordering does not move a "Decided" badge.
2. `validate-content` fails when a decision `knowledge:` reference does
   not resolve; the decision page shows a visible "Stale reference"
   warning.
3. Typed balance values in decision front matter: `values:` (name to
   number) and `band: {metric, min, max}`; validated by the schema and
   readable by the balance views (T023).
4. `superseded_by:` field; a superseded record shows a link to its
   replacement and drops out of "Decided" badges.
5. `affects` paths link to their entity pages; `validate-content` warns
   when a path does not exist.

## Acceptance

- Unit tests for the anchor slug, reference check, schema fields.
- e2e: stale reference warning, superseded link, affects link.
- Follow the `tdd` skill. No secrets in files.

## From the T026 second review

- A cache hit in `history.js` does not take one of the 3 git slots.
- One `changesPanel` (a second copy is in `components/entity.js`).
- Reject impossible dates such as `2026-99-99`.

## Retired (2026-12-14)

Owner asked to retire open tasks and prioritise the Hub and Game structure
redesign (T040-T045). Reason: Decision records leave the navigation; task files already record decisions (owner, 2026-12-14).
