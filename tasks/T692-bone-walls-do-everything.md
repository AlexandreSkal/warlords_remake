---
id: T692
title: Bone Walls of the Orcs, from the four sides to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T692-bone-walls-do-everything
depends_on: [T592, T633, T665, T666]
area: [art, gameplay]
scope: [content/art/orcs/bone-walls/**, art/models/common/walls/**, content/balance/buildings/orcs.json, content/ui/pictures/**, content/art/shared-parts.json, unreal/scripts/**, unreal/NOTES.md, unreal/WarlordsSpike/Source/**, hub/server/schema/**, tasks/T692-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Bone Walls, all that is left: stages, 3D, construction film, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/bone-walls`.

## Decisions

- The wall of all evil races (`BWE0`), so its kit stands beside the stone and wooden ones: `art/models/common/walls/bone.py`. Same grid, same
  pieces, bake, export and import as T592. Made by script, no Tripo: pieces have to lock to the centimetre.
- Block 4 x 4 x 5.6 m of the art, section 4 x 2 x 4.8 m; the match shows half. Shooters stand on the bed of skulls, at the walkway of the rules (2.1 m).
- WBC2 and the concept have no gate, the game has one (T570). It is made of the same pieces; only a person can say if it pleases.

## Reuse list (before the pieces are drawn, and in the place of Tripo)

| Part | Proposal | From |
|---|---|---|
| Big skull with fangs, one on each panel | adapt | the ogre skull of the Totem (T691, Tripo, `warlords-media/art/orcs/totem/work/skull/skull-tripo.glb`): embers out, blunt chin, open mouth, fangs |
| Small skulls of the bed on top and in the cornice | adapt | the same skull, small, with few faces |
| Curved horns with a rope at the foot | adapt | `horn()` of `art/models/orcs/buildings/kit/kit.py`: its shape, made as a detailed solid; its picture `horn` |
| Leg bones as pillars | new by script | nothing made with bone, femur; a shaft with four knobs, after `knob()` in `kit/round.py` |
| Core of earth and pressed bone chips, foot of stones and bones | adapt | pictures `clay`, `earth` of the Orc kit; chips and stones by script (`solid.lumps`) |
| Cornice with flat ledge | new by script | plain box with chips and small skulls of above |
| Blue band | adapt | `band()` of the stone wall (`common/walls model/body@v002`) without rivets, worn paint |
| Rope round the horns | reuse | `solid.rope`, `solid.tube` as in the wooden wall |
| Gate: opening, leaves, frame | adapt | measures and hinges of the gate of `common/walls`; planks of its leaf, bones across; lintel of the cornice, skull in the middle |
| Building site: core blocks, scaffold, hours of the parts | reuse | `core()`, `scaffold()`, `shell()` of `common/walls/kit.py`; raw poles |
| Bake, high model, export, import, putting together in the match | reuse | `make_light.py`, `make_high.py`, `export_walls.py`, `import_walls.py`, `WarWallLook.cpp` |
| Rubble | new by script | `make_rubble.py` tried first: thin bones became shards; so the ruin is laid from the pieces above |
| Whole wall from Tripo | no | loose pieces of one run would not lock, and all shapes exist or are simple |

The first list started the skulls from the Titan's standard; the reviewer refused that (horn scars, filled eyes, no lower teeth) and passed the rest.
The core of the site gets earth and bone in place of cut stone, as it asked.

## Done and next

| Part | State |
|---|---|
| Stages | v001 refused (open corners, light through the joints, a scaffold through the wall); foundation v002 approved; half-built v002 refused (bones through each other at a free end), v003 approved |
| 3D | block 4,542 triangles, section 3,396, aslant 4,894, gate 5,092, a leaf 944, at most 5,706 on a site; limit 15,000. Detailed model and both stages v001 approved; light model v001 refused (bones and ropes of the gate leaves split in the bake), v002 with solid bones approved |
| Film | `animation/construction` v001, 4 s in the camera of the match, approved |
| Cards | wall: two drawings refused (carved stone; view too low), the third approved; gate: one refused (leaves unlike the model), the second approved |
| Ruins | own ones, `PostRubble` and `GateRubble` in `bone.py`: `make_rubble.py` turned bones and skulls into creased shards |
| VFX | none: a wall has no attack and no spells |
| In the match | `model/assembled` v001 approved: line, corner, gate in a wall, aslant, ruin, red side, film; orders by true clicks and keys (`HUD_STEPS`) |
| Tests | in the primary checkout, after the import there: 297 of `Warlords.Game` pass, run in three parts; `Hud.Screen.Upgrade` did not run (22 GB). The Hud part needs 18 GB. Hub: 414 pass |
| Only a person | does the gate please (WBC2 has none); is the pale bed of skulls too busy in a long wall |
| Small things left | a speck in one eye socket and ragged fangs close up; tan patches on the broken band of the ruin; no picture with a shooter on the wall, nor of a gate going up in the match |
| Next | the owner looks at it and marks the step `game` |
