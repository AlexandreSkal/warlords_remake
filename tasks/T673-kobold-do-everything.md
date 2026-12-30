---
id: T673
title: Kobold of the Orcs, from the approved views to the Unreal game
status: blocked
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
waiting_on: owner
owner_action: accept rig/body v004 (VA04) and animation/death v003 (VA03) as they are, or let one more version of them be made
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

- [x] 3D  - [ ] rig: refused, stopped  - [ ] animation: 4 of 5 clips passed, Death refused, stopped  - [ ] Unreal: waits for the rig
- [x] voice (no person has heard it)  - [x] picture  - [x] VFX: none needed, WBC2 only shows poison on the victim and the match has no poison rule yet

"Do everything" is over (2026-12-30): two new versions of the rig and of the death were refused after their first ones, and the order says to stop there.

## Reviews (`art-reviewer`)

| Slot | Version | Refused for |
|---|---|---|
| `rig/body` | v002 | knobs of the spine drawn into blades, skin under the jaw torn 25 cm |
| | v003 | third knob still a spindle in Idle; a spike of calf skin behind the right knee in Run |
| | v004 | **open**: knobs no longer stretch, but the skin between them does, and it has their dark paint: a grey tail below the third knob in Idle 7 and Attack 1 (edges of 2 to 3 cm grow 9 to 10 cm at 1.16 m and 1.28 m) |
| `animation/attack` | v001, v002 | full spin, then feet that turn and drag; v003 passed |
| `animation/death` | v001 | the body floats 4 to 20 cm above the ground |
| | v002 | both feet glide 25 cm while he stands |
| | v003 | **open**: feet hold until frame 23, then the left one slides back 44 cm in frames 24 to 30 with his weight on it |

Passed: `model/assembled` v001, `idle`, `walk`, `run` and `attack` v003, voice and card. A new rig means making and checking the clips again.

## Next

1. The owner decides about the two open points (`owner_action`). No Tripo credits are needed.
2. Rig v005, if wanted: in `art/models/orcs/kobold/rig/unit.py` end each zone of `KNOBS` at its dark rim, spread the bend over the skin between and beside
   them (`bend`), or take part of the stoop from pelvis and hips in `animation/keys.py`; measure the edges between the knobs too. Smaller: skin of the
   neck in Death 36 to 42, heel in Death 33.
3. Death v004, if wanted: `FALL` in `animation/keys.py`: bring the feet to the captured stance with a real lifted step while he rears up, or tip over the
   toes; no toe on the ground may move over 2 cm a frame in 1 to 30. `kit/verify.py` has no check of the feet for Death yet. End with the legs closer.
4. Unreal: `unreal/units/kobold.json`, his line in `unit-standard.json`, his blow in `attack-rate.json` and the test `Warlords.Game.Orcs.KoboldBlow` are
   ready. A trial import in the worktree passed (5,928 triangles, 4 versions, 355 vertices in the last, walk 109 and run 423 cm/s); its audit was not
   committed, because the rig is not approved. Missing: import and tests in the primary checkout, pictures and film of a match, steps `unreal` and `audit`.
5. The base prompt of the Orcs (`art-cli.js prompt orcs`) still waits for the owner.

New in the kit: `hump`, `bend`, `melt`, `lumps` (rig), `lay`, `rags` (falls), `planted` in `Take` (feet stay where they stand).
