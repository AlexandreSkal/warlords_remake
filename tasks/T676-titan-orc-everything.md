---
id: T676
title: Titan of the Orcs, from the approved views to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T676-titan-orc-everything
depends_on: [T633, T646]
area: [art, gameplay]
scope: [content/art/orcs/titan-orc/**, art/models/orcs/titan-orc/**, art/concepts/orcs/titan-orc/**, content/art/unit-standard.json, content/art/unreal-units.json, content/art/shared-parts.json, content/voice/**, content/ui/pictures/**, art/concepts/ui/card-style/**, unreal/units/titan-orc.json, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, content/effects/**, content/mechanics/attack-rate.json, tasks/T676-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say if the high body and the harness may be tried again (three findings on the body, one on the grip), or accept v003 as it is.
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `orcs/titan-orc`: 3D, rig, animation, Unreal, voice, picture and VFX, each
result approved by a new `art-reviewer`.

## Reuse check

| Part of the approved concept | Proposal | From |
|---|---|---|
| Lizard with amber horns | adapt | `minotaurs/basilisk model/body@v003`: blue stripe painted out as stone, dull eyes, gigantic; the light one is reduced anew for a smaller share of the triangles |
| Rider: body, cap with bone yoke, shoulder plates, jerkin, belts, skirt, boots, one figure in the approved T-pose | new | one Tripo run. No Orc body fits: `orcs/orc` has hood and mail fused to his body, `orcs/giant` has other armour and a mace |
| Two horned skulls with red eyes, four horns and a lower jaw each | new | one Tripo run of one skull, used twice, mirrored. Nearest: `minotaurs/titan-minotaur model/body@v001`, a cauldron: its crown cuts the cranium off, no lower jaw, four other horns |
| Two poles with lashings, cords | new, Blender, no credits | plain bent cylinders; `dwarves/atdx model/pole` is squared and shod with iron |
| Blue banner with the black sun | new, Blender, no credits | cloth cut on the outline of `views/standard`, painted from it; other banners carry signs of other races |
| Bone grip | new, Blender, no credits | nothing made with grip; bone texture of the skull |
| Girth, saddle cloth, head straps, six iron sheets | new, Blender, no credits | laid on the skin of this lizard; no saddle or barding for a lizard exists |
| Skeleton | adapt | `minotaurs/basilisk/rig/lizard.py`, with bones for rider and standard |
| Clips | adapt | `minotaurs/basilisk/animation/make_clips.py`, slower for the weight; the rider is new |

## State

- [x] 3D  - [x] rig  - [x] animation  - [ ] Unreal  - [x] voice  - [x] picture  - [ ] VFX (concept approved)

Tripo, one run each: rider `01a2c754-95ce-7433-90d2-e7056e1cfdcc`, skull `01a2c757-a236-769c-a2d4-caabb80c14a5`.

## Refused by the reviewer

- `model/body`, `model/standard`, `model/harness` v001; `model/body` and `model/harness` v002: open shoulders, torn sleeves, rear iron sheets that stood off.
- `model/body` v003 (second new version, so no v004 without the owner):
  1. an open hole under both arms from behind, where the new shoulder skin (`skin_l`, `skin_r` of `seat.py`) ends in a free edge above the armpit;
  2. both thumbs are torn open, the nail a loose flake (the figure from Tripo);
  3. an open black crack round both arms above the elbow, where the new skin meets the arm of Tripo.
  Also: black slivers at the inner top of the shoulder plates, flat flank patches with a scalloped edge, a small hole in the front hem.
- `model/harness` v003 (second new version): both ends of the bone grip are open, 32 edges each; a cap in `harness.py` closes them. The rear sheets
  are solved. Also: nails beside the front edge of the rear sheets, the neck loop stands off, the girth sinks into the cloth in patches.

## Remarks of the reviewer that stay

- Card: belly leather darker than in the concept, small teeth missing, banner wider, rider a little dark.
- Standard: sides of the skulls plainer than their middle, red eyes a little large, the cloth hangs only from its top edge.
- Concept of the gaze: the front of the streak must be seen travelling, bright up to the hit, the heap no wider than the victim.

## Taken up again (owner, 2026-12-30: "revise todos os orcs que ainda estao parados")

- `model/body` and `model/harness` v004, no new Tripo run: skin runs on inside the arms and under the armpits, the thumbs turn smoothly instead of
  being torn by the bending script (they were whole in the Tripo figure), the grip is closed.
- Light 5,706 triangles, 34 bones, six clips; `rig/verify.py` and `animation/verify.py` pass. The stretch came from arm weight across the middle.
- The eyes of the lizard measured in the clip: `gaze` in `content/effects/settings.json`, `leaves` in `missile-flight.json`.
- Import, films in a match and `vfx/attack` are done in the shared branch of T674.

## Only a person can judge

- The voice: nobody has heard it. The line with "Gornak" may be less crisp.
- Whether the calm crocodile is massive enough for a Titan, and whether the wide skirt may hide so much of the saddle.
