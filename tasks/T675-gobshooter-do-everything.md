---
id: T675
title: Gobshooter of the Orcs, from the approved concept to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T675-gobshooter-do-everything
depends_on: [T633, T669]
area: [art, gameplay]
scope: [content/art/orcs/gobshooter/**, content/art/unit-standard.json, content/art/unreal-units.json, content/art/shared-parts.json, content/voice/**, content/ui/pictures/**, art/concepts/orcs/gobshooter/**, art/models/orcs/gobshooter/**, art/concepts/ui/card-style/**, unreal/**, content/effects/**, content/mechanics/missile-flight.json, content/mechanics/attack-rate.json, tasks/T675-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `orcs/gobshooter`: views, 3D, rig, animation, Unreal, voice, picture and VFX, each
result approved by a new `art-reviewer`.

## Decisions

- The machine is one Blender solid written by script, as the Ballista (T311): Tripo closes the open inside of a machine. The solid is the
  high detail model and its renders are the four views, so the sides agree by construction. No Tripo credits.
- `views/body` v001 (approved by the owner) has no right side, and its pictures disagree: the machine is 4.3 wheels long from the side and
  6.7 from above. Ours: wheel 0.94 m, bow 2.8 m (3 wheels, as its front and top say), 4.0 m long (as its side says).
- WBC2 shot (`ASGSf.RLE`): the goblin waves his club over his head (the approved concept has no club: he waves his fist), the bow closes, the seat runs down the groove to the bow, the whole machine tips over
  its wheels, the goblin is gone, it falls back, the empty seat is pulled back and a goblin sits there again. Death is a cloud of dust.

## Reuse check

| Part of the approved concept | Proposal | From |
|---|---|---|
| Goblin with cap, jerkin, shoulder flaps, back patch, belt, breeches | reuse, seated by his bones, fewer triangles | `orcs/goblin model/body@v003` (detail), `model/light@v003`, `rig/body@v001` |
| Two wheels | adapt in Blender | shape of `dwarves/ballista model/wheel@v001`: narrower, tread of iron, wood, iron, radial planks, big iron hub with the end of the axle |
| Bow of horn with rope rings, knobs and string | new, in Blender, no credits | code for limb, binding and string of `dwarves/ballista model/bow@v001`; horn, balls at the tips and size are its own |
| Winch: two gear wheels, drum with rope, crank | adapt | `common/ore-mine model/body@v001`, group `roller` of `hoist()` (drum and two wheels of 20 teeth), scaled .66, pitted iron, hemp on the drum; crank of `dwarves/ballista model/winch@v001` |
| Beam with rails, lozenge plates and nails, nose with bow clamp, axle, tail foot | new, in Blender, no credits | nothing like it exists |
| Seat of orange leather with the blue cloth | new, in Blender, no credits | no seat exists |
| Bones and clips of the machine | adapt | `dwarves/ballista rig/body` (`root`, `body`, `wheel_*`, `winch`, `bow_*`, `string`), clips in `animation/` |
| Goblin in flight | adapt | the same light goblin in a flying pose |

Reviewer: every part agreed but the winch, proposed as `new`; it became `adapt`, as they asked (that row was not reviewed again). The string is tied to the sides of the seat, as in
the approved views.

## State

- [x] views  - [x] 3D  - [x] rig v003  - [x] animation v003 (attack and death: see below)  - [x] Unreal  - [x] voice  - [x] picture  - [x] VFX
- Found in the game: the crowds of Unreal know one size of a bone, not three (`AnimSequenceTransformProvider.usf`), so the string, which grew only
  along itself, stuck out behind the knobs. Now it grows evenly: attack and death become v004.
- Unreal: `model/assembled` v002 passed, v003 shows the final attack and the death of a machine; the step `audit` is the owner's.
- VFX: `vfx/attack` v001 refused (the earth burst before he was down and beside him; a pale ring with flat discs; a doll in the seat for a frame).
  v002 refused (a flat cloud that hid him), v003 passed: jets of earth round him, clods that lie about. The clip `animation/attack` v006 hides him between the frames too. Damage, speed, range and area are untouched; the
  shot leaves one frame earlier (21 of 51), on the last frame he is seen in the seat.
- Primary checkout (2026-12-30): imported, audited without a change, 265 tests of `Warlords.Game` passed; `Hud.Screen.Upgrade` was not run (over 20 GB).
- Frame time: not measured on its own (the PC was full). One pool of at most 64 goblins, written twice for each shot, as the arrows.
- Remarks on the effect that stay: the jets do not darken in the shadow of a soldier; the last jet fades as a wedge; the head of the dead goblin
  merges into his shadow; the soldiers bleed about 10 frames before the earth flies (the damage follows the rules).
- Remarks of the reviewer that stay: small bake stains on the goblin (elbow, calf) that show only close up; the next goblin grows at frames 35-37 in
  the open; the raised hand is half open; no bounce when the thrown goblin lands in Death.
