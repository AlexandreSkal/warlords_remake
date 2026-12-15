---
id: T043
title: "Hub UX: redesign Home as a dashboard of recent changes and next steps"
status: in-progress
implementer: codex
reviewer: codex
branch: codex/T043-hub-home-redesign
depends_on: [T040]
area: [hub, ux]
scope: [hub/public/pages/home.js, hub/server/index.js, hub/server/home.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Priority 4. The owner sees no use in the current Home ("What moved",
"open decisions", validator counts). Home becomes the place to see what
changed and what is next, with shortcuts into the Game tree.

## Requirements

1. **Needs you**: tasks waiting on the owner and pending comments (as
   today, but first and compact; hidden when empty).
2. **Recently done**: the last 5 rows of the "Done (milestones)" table in
   `PROGRESS.md`, parsed on the server (no shell or git calls), each with
   a link to its task when an id is present.
3. **Next up**: the first 5 tasks the coordinator would pick (status
   review/changes/in-progress, then todo with all dependencies done),
   with status chips.
4. **Game at a glance**: tiles for 3D Models (races, buildings, units
   counts), UI (elements), World (worlds, maps), each linking to its
   tree node.
5. Remove "What moved" and the decisions count. Validator errors appear
   only when there are any (one line linking to details).

## Acceptance checks

- [ ] Unit test for the PROGRESS.md parser and the "next up" order
      fails first, then passes.
- [ ] e2e: Home shows the four blocks on fixtures; "Needs you" is hidden
      when empty; no "What moved" text.
- [ ] `npm test`, `npm run test:e2e` green.

## Implementer report

## Review
