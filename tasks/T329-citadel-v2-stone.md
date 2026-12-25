---
id: T329
title: Citadel VA07, the look of VA02 with real stone at the foot of the walls
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T329-citadel-v2-stone
depends_on: [T318]
area: [art]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T329-citadel-v2-stone.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body v007 (VA07) in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-25), after comparing the versions: VA02 is the one that looks right (moss, greenish stone,
roof, everything). Its only fault is the lower part of the towers, where the stones are wiped out; it should
be like the outer wall, with stones a bit thicker. VA06 has too many small bricks. Reference: a War for
Westeros screenshot, where one sees that a wall is made of stone but not every brick, so nothing looks repeated.
This Citadel sets the style of the other buildings.

## Requirements

1. Start from `model/body` v002, not from v006. Roof, domes, iron, doors and colours stay as they are.
2. Stone from foot to top on the keep, the four towers, forge, store, gatehouses and the inside of the ring wall.
3. Stones larger than those of the outer wall, big ones at the foot, joints that show and fade.
4. In the Hub as review. The light model and stages (VA04) come from VA06: they are redone only after the
   owner approves VA07.

## Implementer report

`fortress/stone_transfer.py`; see "VA02 with real stone" in `art/models/dwarves/citadel/README.md`.
No independent reviewer ran.
