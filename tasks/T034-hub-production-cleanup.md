---
id: T034
title: Production code cleanup (playtests module, shared Update status)
status: retired
implementer: codex
reviewer: codex
branch: codex/T034-hub-production-cleanup
depends_on: [T025]
area: [hub]
scope: [hub/server/{playtests,update-status,assets,files}.js, hub/server/schema/read-content.js, hub/public/components/{comments,update-status}.js, hub/public/pages/tasks.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-architecture, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Follow-ups from the T025 review (critic-architecture and critic-ui).

1. Move the playtest parser and route into `hub/server/playtests.js`;
   `update-status.js` keeps a thin `productionRoute` dispatcher.
2. Export `parseFrontMatter` from `files.js` and use it for playtests
   (one front-matter parser).
3. Derive asset owners from the layout list in
   `schema/read-content.js` instead of a second copy in `assets.js`.
4. Move Update status into a shared header component used by every
   page; remove the capture-phase override in `pages/tasks.js`.

## Acceptance

- Behaviour unchanged: existing unit and e2e tests pass unchanged
  (except imports). The header shows Update status on every page (e2e).
- Follow the `tdd` skill. No secrets in files.

## From the T025 second review

- The 2000-file cap counts only asset files, so feedback JSON cannot hide
  real assets.
- While an Update runs, say "This Update deferred N pending comments.".
- Refresh the status on `visibilitychange`.
- Status tests poll until `idle` instead of reading once (the cooldown
  test failed once when runs were parallel).
- An invalid `?race=` names the filter as the problem.

## Retired (2026-12-14)

Owner asked to retire open tasks and prioritise the Hub and Game structure
redesign (T040-T045). Reason: Production code cleanup is deferred; the Studio area is reorganised in T040.
