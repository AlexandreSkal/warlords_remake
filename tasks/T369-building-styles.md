---
id: T369
title: Building styles (skins) in the Hub
status: done
implementer: claude
reviewer: claude
branch: claude/T369-building-styles
depends_on: []
area: [hub, art]
scope: [hub/**, content/art/dwarves/**, content/AGENTS.md, art/pipeline/README.md, tasks/T369-building-styles.md, PROGRESS.md, AGENTS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-25: a base can have more than one style (skin). The Citadel we
made, in stone and metal, left the look of the original Dwarf base, which is
clay like the Tower and the Armory. A dropdown at the top of the Art pipeline
and of the building pages chooses the style. The present Citadel gets a style of
its own; the original style stays, and a clay Citadel is made in it later.

## Requirements

1. `buildingStyles` in `content/art/<race>/style.json` lists the styles of a race.
   Dwarves: `wbc2`, Original (WBC2), and `granite-iron`, Granite and Iron.
2. The art of a building says its `style`. The same building in another style is
   art of its own (`citadel-wbc2`), so steps, approvals and versions do not mix.
3. The dropdown is on the Art pipeline list, the art page of a building, the
   Buildings page of a race and the page of a building. The choice is remembered.
4. A style without art for that building says so and can start it from there.
5. The run started by the Hub tells Claude the style and the buildings to follow.
6. Tower and Armory: `wbc2`. Citadel: `granite-iron`. Nothing of theirs moves.

## Out of scope

Making the clay Citadel, and choosing a style inside the Unreal game.

## Acceptance checks

- [x] Unit and e2e tests for each requirement (written with the change; the failing run was not recorded).
- [x] Checked in the running Hub with the real Dwarf buildings.

## Implementer report

`hub/server/building-styles.js`, `hub/public/building-styles.js` and
`hub/public/components/style-picker.js` are new; tests in
`hub/test/building-styles.test.js` and `hub/e2e/building-styles.spec.js`.
The old clay versions of the Citadel (concept v001 and v002) stay in the history of
`dwarves/citadel`. No independent reviewer ran.
