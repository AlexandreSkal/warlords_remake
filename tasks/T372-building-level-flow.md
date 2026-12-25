---
id: T372
title: Work on every level of a building in the Hub
status: review
implementer: claude
reviewer: claude
branch: claude/T372-building-level-flow
depends_on: []
area: [hub, art]
scope: [hub/**, content/art/building-standard.json, content/art/dwarves/citadel/**, art/pipeline/README.md, tasks/T372-building-level-flow.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Open the Citadel in the Hub, Level 2, and press the button when there are credits; then a mine
---

## Goal

Owner, 2026-12-25: the pipeline of a building only takes level 1 to the end. The
Citadel has concepts of levels 2 to 5 but no way to go on to their sides, 3D and
animation; the mines have levels 2 and 3 and only level 1 can be worked on. A
building of level 2 is never built from nothing: level 1 is built and then raised,
so its animation is the upgrade. New buildings should do their levels together.

## Context

- Buildings with levels in WBC2 (`/api/catalog`): the Keep of the 12 races (5),
  Eyrie (3), Summoning Tower (3) and Lightning Spire (2) of the Daemons, and the
  four mines (3).
- Mines never change level (`economy/mine-types`, confirmed): each level is a size
  that stands on the map. They need no upgrade, but a razed one comes back, so each
  level has its own ruin, half restored stage and return.
- T369 (styles) and T371 (Unreal in the flow) change the same files at the same time.

## Decision

One art and one page per building, with a flow of its own for each level. Not one
art per level: the levels share the concept, the plot and the lower walls, and a
new concept of level 1 must send the levels back.

## Requirements

1. `levels` in `content/art/building-standard.json` says which buildings have
   levels, how many, whether they are upgraded or fixed sizes, and the steps.
2. The page of a building has a Level switch: flow, summary and sections of that level.
3. Level 2 and up: concept, sides, 3D, then the upgrade animation (from the finished
   level below to the finished level). Mines: stages and return of their own.
4. A run can take several levels that stand at the same stage; all of them is the
   default. Going on from level 1 of a new building takes its levels along.
5. A level that is upgraded never gets ahead of the one below it.
6. Approving level 1 does not approve another level that is not on the screen.
7. The Flow list shows the levels and what each waits for.
8. The levels 2 to 5 already drawn for the Citadel become their concepts, for review.

## Out of scope

Generating any new art. Levels inside Unreal.

## Acceptance checks

- [x] Unit and e2e tests for each requirement, failing before the change.
- [x] Checked in a Hub with the real content: Citadel and Gold Mine.
- [ ] The owner has used it.

## Implementer report

New: `hub/public/building-levels.js`, `hub/public/components/level-tabs.js`, `levels` in the building standard,
`levelFlows` and `levelGoals` in `hub/server/art-flow.js`. The tests failed first (module missing). After merging T369
and T371: 320 unit and 219 e2e tests pass. The list of buildings was checked against `/api/catalog`: the same 19.
Each level also ends in Unreal, as T371 does for level 1. No real run was started and no art was generated.

## Review

Self-review by Claude; no independent reviewer ran.
