---
id: T679
title: Troll of the Orcs, from the approved views to the Unreal game
status: review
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
waiting_on: owner
owner_action: look at the Troll in the Hub and in a match, hear his voice, mark "Check in the game"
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

- [x] 3D  - [x] rig  - [x] animation  - [x] Unreal (the step "Check in the game" is the owner's)  - [x] voice (nobody heard it)  - [x] picture  - [x] VFX

Made new: his body (one Tripo run, high detail), rig measures, throw, the C++ of the boulder (`Game/Effects/WarBoulders.*`).
Reused: the ball of `dwarves/asca` for the boulder, the humanoid skeleton and the kit of the Humans, the captures of the Kobold.
Other work this touched: the kit got clip options and two checks (feet stand in Idle, the dead lie on the ground);
`time_battle.sh` takes another shooter (`LOOK_SHOOTER`); `check_hud.py` knows `look house`, the same lines as in T675.

For the owner to judge: the base prompt of the Orcs, still not approved; the voice; the shade of the blue cloth; the belly over the
band; how long the boulder lies (1.2 s); the strength of the hit; the weight of the run at 1.17; the next boulder just appears in his hand.

## Reviews (`art-reviewer`)

- Reuse check: refused once, the list had the boulder on the right hand; it is in the left one, as in the concept and in WBC2.
- Voice v001, card v001, high body and boulder v001: approved at once.
- Light model: v001 refused (stray ivory and blue paint), v002 refused (pale lines beside the tusks), v003 approved.
- Concept of the effect: v001 refused (hurt a group, two different boulders), v002 refused (head hidden, no contact, both sides blue), v003 approved.
- Rig: v001 refused (skin and cloth tear at the hem and the throat), v002 refused (8 holes under the cloth, seen from behind in Death).
- Animation v002: walk, run and attack passed; idle refused (floats with each breath), death refused (feet skid, the boulder slides without rolling).
- Rig and joined model v003: approved. Animation v003: idle, walk, run and attack approved; death refused (hangs 10 cm over the ground, the boulder goes through the arm).
- Death v004: approved.
- In the game: `model/assembled` v004 refused (the film showed neither a run nor a death), v005 refused (the test `Troll.Heap` failed on that commit; his look was found good).
- Effect: `vfx/attack` v001 refused (no tail of dust to be seen, landed boulders in each other), v002 refused (a boulder that missed stopped in the air; `Troll.Heap` failed, although its note said it passed: the note was written before the test had ended).
- `model/assembled` v006 and `vfx/attack` v003: approved. Remarks left: skin greyer and cloth paler than the concept in the light of the match; dust of a miss faint, rim of earth barely seen.

## Tests and cost

- `Warlords.Game` run in parts, all passed except `Hud.Screen.Upgrade`, not run (over 20 GB). `Weather.Turns` failed once on a socket of the engine (port in use) and passed in the next runs.
- Frame time, 200 units, every second row a Troll: the boulders take 0.7 ms of the game thread on average (1.4 before the last change). Whole frame 9.1 ms in the fight; with crossbows it was 16.9 in an earlier run on a busy PC, so the two do not compare. With no Troll in the match nothing is drawn or moved.
- Primary checkout: built, Troll and effects imported, 77 tests of Troll, Effects, Orcs, Combat, RTSUnits and `Hud.Screen.Produce` passed there.
- After the approval of the effect the code only skips work for boulders that touch nobody; filmed again, looks the same.

