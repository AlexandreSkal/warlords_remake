---
id: T669
title: Goblin of the Orcs, from the approved views to the Unreal game
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T669-goblin-do-everything
depends_on: [T633]
area: [art, gameplay]
scope: [content/art/orcs/goblin/**, content/art/unit-standard.json, content/art/unreal-units.json, content/art/shared-parts.json, content/voice/**, content/ui/pictures/**, art/models/orcs/goblin/**, art/concepts/ui/card-style/**, unreal/units/goblin.json, content/effects/library.json, tasks/T669-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `orcs/goblin`: 3D, rig, animation, Unreal, voice, picture and VFX, each
result approved by a new `art-reviewer`.

## Reuse check

| Part of the approved concept | Proposal | From |
|---|---|---|
| Body with cap, collar of fur, jerkin, shoulder flaps, back patch, belt, breeches | new | one Tripo run; the Goblin is the base of `green-small`, no goblin or other small green body exists |
| Club | new, in Blender, no credits | no club, mace, cudgel, bat or paddle exists; lofted from `views/club` like the spear of the Barbarian (`make_spear.py`) |
| Skeleton | reuse | `art/pipeline/skeletons/humanoid.json`, kit `art/models/humans/kit` |
| Clips | adapt | captured motion of `art/pipeline/mocap/` |

## State

- [x] 3D: `model/club` v001, `model/body` and `model/light` v003 (v001 and v002 refused), `model/assembled` v001; one Tripo run
- [x] rig: `rig/body` v001
- [x] animation: `idle` v001, `walk` and `attack` v002, `run` and `death` v003 (the reviewer refused walk, run, attack and death v001 and run v002; death v003 followed the refusal of the unit in the game)
- [x] Unreal: `unreal/units/goblin.json`, test `Goblin.Blow`, row in `attack-rate.json`, audit without warnings; `model/assembled` v003 in a real match (v002 refused: the dropped club sank into sloping ground, so now it falls beside his hip)
- [x] voice: `voice/lines` v001, nobody heard it
- [x] picture: `picture/card` v001, in the game
- [x] VFX: none. He strikes with a club; "Causes Disease" of WBC2 is no rule of the game yet
