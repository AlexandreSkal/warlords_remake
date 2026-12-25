---
id: T368
title: Work only for units that changed; rules spread over the frames
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T368-changed-only
depends_on: [T333]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/scripts/**, unreal/NOTES.md, content/knowledge/unreal-engine-dossier.md, content/mechanics-map/**, tasks/T368-changed-only.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Steps 4 and 5 of "Reaching 1,600 units at 60 frames a second" in
`content/knowledge/unreal-engine-dossier.md` (owner, 2026-12-25: "pode seguir
com os passos 4 e 5"):

4. Drawing, pushing apart and the screen work only for units that changed or
   are on screen, not for all 1,600 in every frame.
5. A step of the rules no longer lands whole on one frame in three.

## Context

- Before: T264 (cheaper rules), T271 (standing units sleep), T276 (own
  walking), T333 (the actor follows a few times a second).
- Measure with `unreal/scripts/time_battle.sh <dir> 800`, and
  `LOOK_MARCH="0 4000"` for a march. Other sessions use the machine, so only
  runs of one pair compare.
