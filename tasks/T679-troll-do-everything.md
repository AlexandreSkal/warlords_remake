---
id: T679
title: Troll of the Orcs, from the approved views to the Unreal game
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T679-troll-do-everything
depends_on: [T633, T673]
area: [art, gameplay]
scope: [content/art/orcs/troll/**, content/art/unit-standard.json, content/art/unreal-units.json, content/art/shared-parts.json, content/voice/**, content/ui/pictures/**, art/models/orcs/troll/**, art/concepts/ui/card-style/**, unreal/units/troll.json, content/effects/**, tasks/T679-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `orcs/troll`: 3D, rig, animation, Unreal, voice, picture and VFX, each
result approved by a new `art-reviewer`.

## Reuse check

| Part of the approved concept | Proposal | From |
|---|---|---|
| Body with moss back, stone lumps, tusks, ears, blue cloth (one drawn piece in the approved views) | new | one Tripo run; `green-hunched` in `shared-parts.json` and `styles/orcs.md` say a mesh of his own, only bones and clips of the Kobold |
| Boulder | adapt | shape of `dwarves/asca model/ball@v001`, made uneven and painted with the approved `views/boulder`, brown-grey, no metal shine, in Blender, no credits; the same boulder is what flies |
| Weapon, shield, headgear, mount | none | the unit has none |
| Skeleton | reuse | `art/pipeline/skeletons/humanoid.json`, kit `art/models/humans/kit`, with `weapon_l` under `hand_l` as the bone of the boulder (`hand='l'`, as `orcs/giant`) |
| Clips | adapt | captured motion of `art/pipeline/mocap/`, the takes of `orcs/kobold` for Idle, Walk, Run and Death with the left arm round the boulder; the throw from `overhand-throw`, mirrored to the left arm |

## State

- [x] 3D  - [x] rig  - [x] animation  - [ ] Unreal  - [x] voice (nobody heard it)  - [x] picture  - [ ] VFX (concept approved, code written)

## Reviews (`art-reviewer`)

- Reuse check: refused once, the list had the boulder on the right hand; it is in the left one, as in the concept and in WBC2.
- Voice v001, card v001, high body and boulder v001: approved at once.
- Light model: v001 refused (stray ivory and blue paint), v002 refused (pale lines beside the tusks), v003 approved.
- Concept of the effect: v001 refused (hurt a group, two different boulders), v002 refused (head hidden, no contact, both sides blue), v003 approved.
- Rig: v001 refused (skin and cloth tear at the hem and the throat), v002 refused (8 holes under the cloth, seen from behind in Death).
- Animation v002: walk, run and attack passed; idle refused (floats with each breath), death refused (feet skid, the boulder slides without rolling).
- Rig and joined model v003: approved. Animation v003: idle, walk, run and attack approved; death refused (hangs 10 cm over the ground, the boulder goes through the arm).
- Death v004: approved.
