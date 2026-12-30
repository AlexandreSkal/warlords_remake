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
| Attack | adapt | `dwarves/runelord animation/attack@v002`: both hands push the staff ahead; ours with a crouch and a step, after WBC2 sheet `AONXf` |
| Walk, run, idle, death | adapt | clips of the Goblin and captured motion of `art/pipeline/mocap/` |

The reviewer passed this list. No Tripo run.

## State

- [ ] 3D: `model/staff` v002 approved. `model/body` and `model/light` **refused three times (v001, v002, v003), so the run stopped trying**
      (two failed new versions). Open findings below; nothing of his models is approved.
- [ ] rig: `rig/unit.py` and the changes of the kit are in git and pass `verify.py` on the refused v003. Not published, not reviewed: waits for 3D.
- [ ] animation: keys of the five clips in `animation/keys.py`, `verify.py` passed on v003. Not published, not reviewed: waits for 3D.
      The attack adapts `dwarves/runelord animation/attack@v002` (WBC2 sheet `AONXf`).
- [ ] Unreal: waits for 3D, rig and animation.
- [x] voice: `voice/lines` v001 approved by the reviewer. No person has heard it; listen to select-4 and order-4 first.
- [ ] picture: waits for the image tool, which has been at its limit.
- [ ] VFX: code of Lightning, Berserker, Light/Darkness and the shot from the staff written; see below.

The changed kit (`hang.py`, `rig.py`, `make_clips.py`, `verify.py`) was run again on the approved Goblin: `RESULT passed`, so other units keep theirs.

## What the reviewer refused in v003

1. **blocking**, body: the hair is a thick collar of leaf-shaped plates, over both shoulder flaps and the upper half of the blue back patch. The views show a
   few thin grey strands from under the cap, between the ears, ending at the top edge of the patch, and wisps beside the jaw. Keep it to the width of
   the cap, narrow uneven locks on the neck, two or three tips over the patch, nothing on the shoulder flaps, front wisps from under the cap.
2. **blocking**, body: the straight top edge of the apron cuts the lower corners of the buckle, whose lower bar is a ragged sliver with a brown
   lump under it. Apron behind the buckle; clean bar and lump.
3. **blocking**, light: the hair is one flat sheet with large triangular points, strips with straight ends over the shoulders, black undersides from
   behind, a stray diamond patch under the cap, strands that bend at the edges. Follow the mended high model.
4. remarks: a dark band as high as a bone between buckle and first bone; straight lower edge of the light apron; stair-stepped feather
   outlines with small holes in the high model; the skull is a hollow shell cut straight above the brow (seen in profile only).

Hair is `drape`, `lock` and `hair` in `art/models/orcs/goblin-shaman/light/adorn.py`; refused before for flat sheets with blue tips (v002).

## Next

New `model/body` and `model/light` that answer 1-3, a new reviewer, then rig, clips, Unreal, picture and effect in the order of the "Do everything" run.
