---
id: T676
title: Titan of the Orcs, from the approved views to the Unreal game
status: in-progress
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
waiting_on:
owner_action:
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

- [ ] 3D  - [ ] rig  - [ ] animation  - [ ] Unreal  - [x] voice  - [x] picture  - [ ] VFX (concept approved)

Tripo, one run each: rider `01a2c754-95ce-7433-90d2-e7056e1cfdcc`, skull `01a2c757-a236-769c-a2d4-caabb80c14a5`.

## Refused by the reviewer

- `model/body`, `model/standard`, `model/harness` v001; `model/body` and `model/harness` v002: open shoulders, torn sleeves, rear iron sheets that stood off.

## Remarks of the reviewer that stay

- Card: belly leather darker than in the concept, small teeth missing, banner wider, rider a little dark.
- Standard: sides of the skulls plainer than their middle, red eyes a little large, the cloth hangs only from its top edge.
- Concept of the gaze: the front of the streak must be seen travelling, bright up to the hit, the heap no wider than the victim.

## Only a person can judge

- The voice: nobody has heard it. The line with "Gornak" may be less crisp.
- Whether the calm crocodile is massive enough for a Titan, and whether the wide skirt may hide so much of the saddle.
