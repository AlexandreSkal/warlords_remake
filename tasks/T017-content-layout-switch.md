---
id: T017
title: Atomic content layout switch with migration script
status: todo
implementer: codex
reviewer: claude
branch: codex/T017-content-layout-switch
depends_on: [T015, T016]
area: [hub]
scope: [content/races/**, content/units/**, content/worlds/**, content/world/**, content/buildings/**, content/models/**, content/feedback/**, hub/scripts/**, hub/server/files.js, hub/server/index.js, hub/server/update-hook.js, hub/public/pages/**, hub/test/**, hub/README.md]
validation: [unit, e2e]
critics: [critic-ui, critic-data, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Hub restructure step T0c from `agents/proposals/hub-structure.md`
(section 7, owner answers in 8.1). Read sections 3-6 of the proposal for
routes, page contents and data shapes.

**Atomic layout switch.**
- Migration script (`git mv`, `--dry-run`, safe to run twice): rewrites feedback targets and adds `target.legacy`; drops `damageCalculation` (non-default text → `notes`) and `race.worlds` (written to the report).
- Switches the loader and `validTarget` (nested dotted fields, array indices).
- **Adapts the old pages so the current e2e stays green (F6).**
- Update hook: edit scopes limited to `*.json` under the new folders, validator run after each Update with the result in the log.
- README "Design content".

## Scope

`content/races/**`, `content/units/**`, `content/worlds/**`, `content/world/**`, `content/models/**`, `content/feedback/**`, `hub/scripts/**`, `hub/server/files.js`, `hub/server/index.js`, `hub/server/update-hook.js`, `hub/public/pages/**` (adaptation only), `hub/test/**`, `hub/README.md`

## Acceptance checks (tests first)

One fixture comment per old target kind passes `validTarget` after migration, keeping id, status and timestamps. A second run changes nothing. The hook's allowed tools match the new scopes and allow no `.glb` edits. Existing e2e green.

E2E rules: locators by role and label, named landmarks; no waits on CSS
classes or timers; at 360x640 each new page has `scrollWidth <= clientWidth`.
`npm test` and `npm run test:e2e` green. Files stay UTF-8.

## Owner decisions

- Q4: keep the current unit names; no WBC2 rule in the Update prompt.
- Q6: `content/worlds/**` moves to `content/world/` (world map with regions and maps per region).
- Q13: create `content/buildings/shared/` (empty is fine).

## From the T016 review

- Wire `hub/server/validate-route.js` as `GET /api/validate`; an exception
  returns 500 with a generic message (test it).
- After the migration, `npm run validate-content` on the real content
  gives no "v1 layout" warnings and no errors.
