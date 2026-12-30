---
id: T677
title: Wolfrider of the Orcs, from 3D to the Unreal game ("Do everything")
status: in-progress
implementer: claude
reviewer: art-reviewer
branch: claude/T677-wolfrider-do-everything
depends_on: [T633, T665]
area: [art, gameplay]
scope: [content/art/orcs/wolfrider/**, art/models/orcs/wolfrider/**, content/art/shared-parts.json, content/art/unit-standard.json, content/art/unreal-units.json, unreal/units/wolfrider.json, content/ui/pictures/**, content/voice/**, content/effects/**, tasks/T677-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

# T677: Wolfrider, do everything up to Unreal

Owner request of 2026-12-30 (Hub, "Do everything", part of "Do the whole race"): 3D, rig, animation, Unreal, voice, picture and
effects of `orcs/wolfrider`, approved by the agent `art-reviewer` in the place of the owner.

## Reuse check

| Part of the concept | Proposal | Starts from |
|---|---|---|
| Rider: body with cap, mantle, mail, chest strap, belt, boots | `adapt` in Blender, no credits | `orcs/orc model/body@v003` (approved): same face, cap, mantle, mail, strap, belt and boots. A little leaner; hem of the mail cut to an even ragged edge; the cloth on the right wrist becomes the brown leather band of the sheet |
| Wolf | `new`, one Tripo run from `views/wolf` | the only furred beast on paws is `barbarians/war-dog model/body@v001`, a hyena: short spotted red coat, blue spines on the back, small head, thin neck, closed-in jaw. The wolf is what identifies this unit: massive head, mane, shaggy coat, bushy tail. `shared-parts.json` too gives him a mesh of his own; bones and clips are what they share |
| Hide with fur as pad, girth, neck strap | `new`, Blender, no credits | made on the wolf's own back; other saddles have wood, stirrups and cloth |
| Curved broad sword, round guard | `adapt`, Blender, no credits | `orcs/orc model/sword@v002` and its `make_sword.py`: same steel, guard and grip; the blade narrower, without the notch, to the outline of the sheet |
| Round shield of planks with pale hide | `new`, Blender solid with the approved views as texture, no credits | the other round shields have bone points, metal or signs of their race |
| Skeleton of the rider, seat, clips | `adapt` | riding kit `art/models/humans/kit` (`ride.py`, `ride_clips.py`), skeleton `humanoid.json` |
| Skeleton of the wolf | `adapt` | the four legged bones of the riding kit; own gaits of a wolf, because a wolf is no horse |

## Progress

- [x] Reuse check (reviewer: pass)
- [ ] High detail
- [ ] Light model
- [ ] Rig
- [ ] Animation
- [ ] Unreal
- [x] Voice: `voice/lines` v001 (reviewer: pass; no person heard it. "Good dog!" may be another text)
- [ ] Picture
- [ ] Effects
