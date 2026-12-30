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
| Rider: body, cap with bone yoke, shoulder plates, jerkin, belts, skirt, boots, one figure in the approved T-pose | new | one Tripo run. No Orc body fits: `orcs/orc` is a lean fighter in mail with a hood, `orcs/giant` has other armour and a mace |
| Two horned skulls with red eyes, four horns and a lower jaw each | new | one Tripo run of one skull, used twice, mirrored. Nearest: `minotaurs/titan-minotaur model/body@v001`, a cauldron: its crown cuts the cranium off, no lower jaw, four other horns |
| Two poles with lashings, cords | new, Blender, no credits | plain bent cylinders; `dwarves/atdx model/pole` is squared and shod with iron |
| Blue banner with the black sun | new, Blender, no credits | cloth cut on the outline of `views/standard`, painted from it; other banners carry signs of other races |
| Bone grip | new, Blender, no credits | nothing made with grip; bone texture of the skull |
| Girth, saddle cloth, head straps, six iron sheets | new, Blender, no credits | laid on the skin of this lizard; no saddle or barding for a lizard exists |
| Skeleton | adapt | `minotaurs/basilisk/rig/lizard.py`, with bones for rider and standard |
| Clips | adapt | `minotaurs/basilisk/animation/make_clips.py`, slower for the weight; the rider is new |

## State

- [ ] 3D  - [ ] rig  - [ ] animation  - [ ] Unreal  - [ ] voice  - [ ] picture  - [ ] VFX
