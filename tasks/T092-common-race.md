---
id: T092
title: Group shared temple units under a Common race in the Hub
status: done
implementer: claude
reviewer: claude
branch: claude/T092-common-race
depends_on: []
area: [hub]
scope: [hub/server/catalog.js, hub/server/navigation.js, hub/public/pages/races.js, hub/test/catalog.test.js, hub/test/navigation.test.js]
validation: [unit]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-17): units every race can get from shared map
buildings, such as the Archon (angel) and the Daemon, should not appear inside
each race. The Hub lists them, with the buildings that train them, under a
race called Common.

## Context

- `hub/server/catalog.js` builds `/api/catalog`. Units whose WBC2 race mask
  holds every race (Archon, Daemon, Dragon) appear in all twelve rosters with
  no building that trains them.
- The temples (`BTCE` Celestial, `BTIN` Infernal, `BTDR` Dragon, `BTEL`
  Elemental) have no race and list their recruits in `produces`.
- The race page resolves ids through `/api/navigation` (`navigation.js`).

## Requirements

1. Units whose race mask covers every race are left out of race rosters,
   unless a building of that race trains them (the Daemon Eyrie keeps Dragon).
2. The catalog gains a race `common` / `Common` holding the raceless buildings
   that train units, and every unit they train, plus the all-race units.
3. `/races/common` and its Buildings, Units and Tech tree pages resolve.
4. Temples appear under a "Common buildings" heading, not "Tier ?".

## Acceptance checks

- [x] Catalog test fails before and passes after: no Archon in Humans, Common
      holds Celestial Temple training Archon.
- [x] Navigation lists Common when reference races exist.
- [x] `npm test` in `hub/` passes.

## Implementer report

- Changed: `hub/server/catalog.js` (shared build helper, Common race),
  `hub/server/navigation.js` (lists Common), `hub/public/pages/races.js`
  ("Common buildings" heading), tests in `hub/test/catalog.test.js` and
  `hub/test/navigation.test.js`.
- Before: the new catalog test failed (`['humans','daemons']` without
  `common`); the navigation test failed without Common.
- After: `npm test` in `hub/` passes 120 of 120.
- Real data: Archon left all twelve races. Dragon stays only where the race
  Eyrie trains it; Daemon stays in Daemons (trained at their own building).
  Common holds Celestial, Dragon, Elemental and Infernal Temples and 15
  units, with no unresolved recruit warnings. `/races/common/buildings`
  served 200 on a temporary Hub at port 5199.

## Review

Claude session opened by the owner; Claude reviewed its own work with
critic-ui and critic-data as checklists. No independent reviewer ran.
