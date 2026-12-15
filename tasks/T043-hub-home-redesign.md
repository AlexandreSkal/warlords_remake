---
id: T043
title: "Hub UX: redesign Home as a dashboard of recent changes and next steps"
status: done
implementer: codex
reviewer: codex
branch: codex/T043-hub-home-redesign
depends_on: [T040]
area: [hub, ux]
scope: [hub/public/pages/home.js, hub/server/index.js, hub/server/home.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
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

- [x] Unit test for the PROGRESS.md parser and the "next up" order
      fails first, then passes.
- [x] e2e: Home shows the four blocks on fixtures; "Needs you" is hidden
      when empty; no "What moved" text.
- [x] `npm test`, `npm run test:e2e` green.

## Implementer report

- server/home.js, server/index.js and test/home.test.js. Red missing module, then nextUp is not a function, green 2 passed. PROGRESS.md specifies newest first, so take the first five milestone rows.
- public/pages/home.js, e2e/shell.spec.js and fixtures PROGRESS.md and T103-working.md. Red waiting for Needs you, green 2 passed at phone width and with no requests.
- Windows unit 105 passed (3 skipped), browser 109 passed (2 skipped), 16 files valid.

### Revision 1

server/home.js, server/index.js and test/home.test.js. Red homeBoard is not a function, green 3 passed. Uses the latest explicit verdict and honors waiting_on. Windows 106 unit and 109 browser passed (3 and 2 skipped), content clean.

## Review

#### Revision 1

server/home.js, server/index.js and test/home.test.js. Red homeBoard is not a function, green 3 passed. Uses the latest explicit verdict and honors waiting_on. Windows 106 unit and 109 browser passed (3 and 2 skipped), content clean.

## Reviewer (Codex) 1

1. server/home.js:17 must keep approval-gated tasks in review until technical approval. Test both states.

### Reviewer (Codex) 2

Approved. Linux unit 109 passed, Playwright 111 passed twice, content and encoding clean.
