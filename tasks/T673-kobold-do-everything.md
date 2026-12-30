---
id: T673
title: Kobold of the Orcs, from the approved views to the Unreal game
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T673-kobold-do-everything
depends_on: [T633]
area: [art, gameplay]
scope: [content/art/orcs/kobold/**, content/art/unit-standard.json, content/art/unreal-units.json, content/art/shared-parts.json, content/voice/**, content/ui/pictures/**, art/models/orcs/kobold/**, art/concepts/ui/card-style/**, unreal/units/kobold.json, content/effects/library.json, tasks/T673-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `orcs/kobold`: 3D, rig, animation, Unreal, voice, picture and VFX, each
result approved by a new `art-reviewer`.

## Reuse check

| Part of the approved concept | Proposal | From |
|---|---|---|
| Body with bony knobs, blue cloth and rope (one drawn piece in the approved views) | new | one Tripo run; the Kobold is the base of `green-hunched`, no hunched body exists |
| Weapon, shield, headgear, mount | none | the unit has bare hands |
| Skeleton | reuse | `art/pipeline/skeletons/humanoid.json`, kit `art/models/humans/kit` |
| Clips | adapt | captured motion of `art/pipeline/mocap/`, first those of `barbarians/thrall`, the other builder with bare hands |

## State

- [x] 3D  - [ ] rig (v003 at the reviewer)  - [ ] animation (v002 at the reviewer)  - [ ] Unreal  - [x] voice  - [x] picture  - [x] VFX: none needed, WBC2 only shows poison on the victim and the match has no poison rule yet
