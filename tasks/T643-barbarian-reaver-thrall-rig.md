---
id: T643
title: Skeleton of the Reaver and the Thrall of the Barbarians
status: done
implementer: claude
reviewer: owner
branch: claude/T643-barbarian-reaver-thrall-rig
depends_on: [T635, T638]
area: [art]
scope: [content/art/barbarians/**, art/models/barbarians/**, art/models/humans/kit/**, tasks/T635-*, tasks/T643-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-29 (chat): "aprovado tudo, pode seguir com o esqueleto do Reaver e Thrall".

## Implementer report

- The models of T635 (`model/*` and `model/light` v001 of the five units) are approved on that sentence, steps `tripo` and `light` marked.
- In the Hub, waiting for the owner: `model/assembled` and `rig/body` v001 of both units.
- Reaver 5,835 triangles, 24 bones, great axe of 1.95 m in the right hand. Thrall 5,831 triangles, 23 bones, empty hands.
- `kit/verify.py --rig` passes for both, blend and FBX. Bent in five rough poses and looked at from the front and from behind.
- Known: in a deep squat the front flap of the Thrall goes into the thighs.
- How, and what the kit got: `art/models/barbarians/units/RIG.md`. No Tripo credits used.
- No clips yet, not seen in Unreal. No independent reviewer ran.
- Next: clips of both, then join and rig of the Rider, War Dog and Titan.

## Review

Approved by the owner, 2026-12-29 (chat): "aprovado, pode fazer as animações do Reaver e do Thrall".
