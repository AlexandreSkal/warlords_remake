---
id: T680
title: Goblin Shaman of the Orcs, from the approved views to the Unreal game
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T680-goblin-shaman-do-everything
depends_on: [T669]
area: [art, gameplay]
scope: [content/art/orcs/goblin-shaman/**, content/art/unit-standard.json, content/art/unreal-units.json, content/art/shared-parts.json, content/voice/**, content/ui/pictures/**, art/models/orcs/goblin-shaman/**, art/concepts/orcs/goblin-shaman/**, art/concepts/ui/card-style/**, unreal/units/goblin-shaman.json, content/effects/**, tasks/T680-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `orcs/goblin-shaman`: 3D, rig, animation, Unreal, voice, picture and VFX, each
result approved by a new `art-reviewer`.

## Reuse check

| Part of the approved concept | Proposal | From |
|---|---|---|
| Body: skin, face, tusks, ears, leather cap, jerkin, shoulder flaps, back patch, belt with buckle, breeches | adapt | `orcs/goblin model/body@v003`: same body, cap and clothes; the fur collar goes, bare throat and the hem of the jerkin under it |
| Grey hair on the nape and beside the neck | adapt | the fur at the nape of the same model, turned grey and drawn out in locks, in Blender |
| Crown: nine blue feathers with dark tips | new, in Blender, no credits | no feather exists as a model; flat solids on the outlines of the approved views, painted by them |
| Crown: small beast skull with long front teeth | new, in Blender, no credits | the skulls that exist (`minotaurs/horned-skull model/staff`, `orcs/buildings/kit/skull.npz`) are of a horned ox, broad and with an open mouth; this is a small gnawing beast |
| Crown: thin bones tied with sinew | new, in Blender, no credits | no bone exists as a model of its own |
| Apron of eight bones on leather | new, in Blender, no credits | the same |
| Crystal on a cord | new, in Blender, no credits | no pendant exists; an eight-sided gem |
| Staff | adapt the script, no credits | `orcs/goblin/light/make_club.py`: a solid on the outline of its two views; the staffs of RuneLord and Minotaur have wings and a horned skull |
| Skeleton | reuse | `art/pipeline/skeletons/humanoid.json` with the measures of the Goblin |
| Walk, run, idle, death | adapt | clips of the Goblin and captured motion of `art/pipeline/mocap/` |

No Tripo run.

## State

- [ ] 3D
- [ ] rig
- [ ] animation
- [ ] Unreal
- [ ] voice
- [ ] picture
- [ ] VFX
