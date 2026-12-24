---
id: T251
title: Canvas of all mechanics in the Hub
status: review
implementer: claude
reviewer: claude
branch: claude/T251-mechanics-map
depends_on: []
area: [hub]
scope: [hub/**, content/AGENTS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24 (T248): a canvas like the art genealogy (T148) with every
mechanic by segment, so that he sees which are WBC2's, changed, our own or unused.

## Requirements

1. Reads `content/mechanics-map/*.json` (format in its README); a validator
   refuses broken files and links.
2. Segments as groups of cards; a card shows name, decision and state in Unreal.
   Drag, zoom, fit, filter by decision and state, search.
3. A chosen card shows the WBC2 rule beside ours, source, question, linked
   mechanics (lit on the canvas) and the values file.
4. In the menu under Game; keyboard and narrow screens work.

## Acceptance checks

- [x] Unit and browser tests fail before and pass after.
- [ ] Looked at on wide and narrow screens with the real files (6 of 12 existed; repeat when all do).

## Implementer report

- Page `/game/mechanics` (Game > Mechanics map), data `GET /api/mechanics-map`,
  checks in `hub/server/schema/mechanics-map.js`, used by `schema/cli.js`
  (one file or the whole folder) and `/api/validate`.
- The drag and zoom of the Genealogy moved to `hub/public/components/canvas.js`,
  shared by both; it gained two-finger zoom. Its own tests pass unchanged.
- Tests failed first, then: `npm test` 271 passed, `npm run test:e2e` 203 passed.
- Seen at 1600 and 390 px with the six segments T250 had written (107
  mechanics, no validation errors) and with 198 generated cards in 12 segments.
- Stricter than the README says in words: `same`, `changed` and `unused` need a
  `wbc2` rule. A link to a segment without a file is a warning, not an error.
- Left out: editing and comments on the page, and the Hub's global search.
- `critic-ui` was not run by the implementer.

## Review
