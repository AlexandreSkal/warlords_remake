---
id: T673
title: Kobold of the Orcs, from the approved views to the Unreal game
status: review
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
owner_action: approve light model, assembled, rig and clips of the Kobold in the Hub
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

- [x] 3D  - [x] rig v005  - [x] animation v004  - [x] Unreal: `model/assembled` v003, in review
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

Continued on 2026-12-30, asked by the owner in the chat of T674. Both open points are mended: rig v005 (joints of the back nearer to the spine, `even` bend,
`light/gaps.py`) and Death v004 (he goes over his toes, `ball` in `Take`, kneels and lies down). `kit/verify.py` passes. They wait for the owner in the Hub.
Missing: import and tests in the primary checkout, pictures and film of a match.

New in the kit: `hump`, `bend`, `melt`, `lumps` (rig), `lay`, `rags` (falls), `planted` in `Take` (feet stay where they stand). `even` (Mocap), `ball` and three frames in `planted` (Take).

## Taken up again (owner, 2026-12-30)

The skin between the knobs of the spine keeps its colour when he stoops, his feet hold as he falls. Imported and filmed in a match.
