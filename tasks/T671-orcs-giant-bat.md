---
id: T671
title: "Giant Bat of the Orcs, from the options to the Unreal game"
status: in-progress
implementer: claude
reviewer: art-reviewer
branch: claude/T671-orcs-giant-bat
depends_on: [T546, T560, T665]
area: [art, gameplay]
scope: [content/art/orcs/giant-bat/**, art/concepts/orcs/giant-bat/**, art/models/orcs/giant-bat/**, art/models/dwarves/aafb/**, unreal/units/giant-bat.json, content/art/unit-standard.json, content/art/unreal-units.json, content/mechanics/attack-rate.json, content/effects/attack-sounds.json, content/ui/pictures/**, tasks/T671-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

"Do everything" for `orcs/giant-bat` (owner, Hub, 2026-12-30): options, concept, views, 3D, rig, animation, Unreal, voice, picture and
effects in one chat. The `art-reviewer` approves in the place of the owner. The unit serves Undead, Minotaurs and Orcs.

## Parts: what is reused and what is new

| Part | How | From |
|---|---|---|
| Body with head and ears | adapt: slimmer spindle (`shape.py`), own colours, no black stripes | `dwarves/aafb` `model/body` v001, `rig/body` v002 |
| Wings with claws | adapt: ochre leather, inner edge follows the slimmer body | `dwarves/aafb` `model/wing` v001 |
| Skeleton, weights | reuse | `dwarves/aafb` `rig/body` v002 |
| Idle, Walk, Run, fall | reuse | `dwarves/aafb` `animation/*`, death v001 (VA01) |
| Bite | new keys on the same bones | `art/models/orcs/giant-bat/animation/make_clips.py` |

No Tripo run, no credits. The model was adapted before the final drawings, and the drawings follow it, so that both agree.

## Log
