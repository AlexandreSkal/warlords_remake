---
id: T702
title: Hero of the Orcs, from the approved views to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T702-orc-hero-to-unreal
depends_on: [T668]
area: [art, gameplay]
scope: [content/art/orcs/orc-hero/**, art/models/orcs/orc-hero/**, art/models/orcs/orc/light/make_sword.py, art/models/humans/kit/make_clips.py, content/art/unit-standard.json, content/art/unreal-units.json, content/mechanics/attack-rate.json, unreal/units/orc-hero.json, tasks/T702-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: look at the Hero of the Orcs in the Hub and approve model, rig, clips and voice
---

## Goal

Owner, 2026-12-30: continue the Orcs that stand still at a step without an agent on them. The Hero had approved views and nothing after them.

## Done

- 3D: one Tripo run for the body (the only one), standard and sword by script. Light model 5,989 triangles of 6,000.
- Rig of 25 bones; Walk, Run, Idle, Attack (hits on 26 of 46), Convert and Death; all checks of the kit pass.
- Voice: the 14 lines of `AOHX`. No person heard them.

## Only a person can judge

- He stands stooped, like the Orc. Whether a hero should stand taller.
