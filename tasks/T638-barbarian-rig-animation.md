---
id: T638
title: Skeleton and animations of the Barbarian
status: review
implementer: claude
reviewer: owner
branch: claude/T638-barbarian-rig-animation
depends_on: [T634]
area: [art]
scope: [content/art/barbarians/barbarian/**, art/models/barbarians/**, art/models/humans/kit/*.py, tasks/T638-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the joined model, the rig and the six clips of the Barbarian
---

## Goal

Owner, 2026-12-29 (chat): the 3D models are approved, make the skeleton and the animations of the Barbarian.

## Context

- WBC2 unit ABIX; he throws his spear (missile unit, range 4). Speed 8 is 421 cm/s in the match.
- The kit of the Humans (T607, commit 230fc3bb on its branch) joins, rigs, animates and checks; it was used here with small additions.

## Implementer report

- In the Hub as review, nothing approved or marked by the agent: `model/assembled`, `rig/body`, and `animation/` `idle`, `walk`, `run`,
  `attack`, `idle-shield`, `death`, all v001.
- 5,950 triangles, 25 bones. `verify.py` on rig, clips and FBX: 116 checks, `RESULT passed`.
- Films beside WBC2 are with each clip in the Hub (media folder, not in git).
- Different from WBC2 on purpose: the Run (it has only a walk), and the spear is held at the side, not over the shoulder, while he walks.
- Kit: what was added is in `art/models/barbarians/barbarian/rig/README.md`. The clips of the Pikeman made again with it still pass.
- Not done: Unreal (import, the flying spear, far versions). No independent reviewer ran.

## Review
