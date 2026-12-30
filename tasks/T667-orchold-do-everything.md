---
id: T667
title: Orchold of the Orcs, from the four sides to the Unreal game, five levels
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T667-orchold-do-everything
depends_on: [T633, T665]
area: [art, gameplay]
scope: [content/art/orcs/orchold/**, art/models/orcs/buildings/**, art/concepts/orcs/buildings/orchold/**, unreal/scripts/**, unreal/NOTES.md, content/balance/buildings/orcs.json, tasks/T667-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Orchold with its five levels, all that is left: views, 3D, animation, Unreal, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/orchold`.

## Decisions

- One solid written by script, as for the Humans (T607), gives the sides, the stages, the light models and the work, so sides and levels
  cannot disagree. Its pieces and materials are a kit for all buildings of the Orcs: `art/models/orcs/buildings/kit/`.
- Sizes: the table in `art/pipeline/styles/orcs.md` (20 x 16 m, 12 to 20 m high in the model, half of it in the match).

## Reuse list (before Tripo)

`art-cli.js step` gives no `REUSE` line for the Orchold. `parts skull horn log rope shield crane wheel boulder` looked through.

| Part | Proposal | From |
|---|---|---|
| Work: hours of every piece, treadwheel crane, scaffold, stock, shader code, export, film | adapt | `art/models/humans/buildings/` (T607), same scripts; squared timber becomes raw poles |
| Logs, posts, rails, ladders, ramp, pergola, stair | new in Blender by script, no credits | `asba model/log` is one smooth trunk of a ram, 12 kinds of length are needed here |
| Rope windings | new by script | `dwarf-runner model/rope` is a coil on a belt |
| Hide roofs, straw cones, mound, brick walls, boulders, horns | new by script | tusks (Trading Post), `lumps()` and straw (Eyrie) exist but do not look like these; no credits |
| Fireplace, doors, windows, turrets | new by script | drawings of the kit; no credits |
| What a destroyed Orchold leaves | reuse | `unreal/scripts/blender/make_rubble.py` |
| Shield with the sign of the horde | new by script, flat round board with a drawing | the shields made so far carry signs of other races |
| Beast skull | adapt (`kit/make_skull.py`) | `minotaurs/horned-skull model/staff@v001`; the reviewer refused a new one from Tripo. No credit spent |
| Whole building, five levels, high detail | the solid of the script, no Tripo | as the Humans and the clay Citadel: five loose Tripo models cannot share walls from level to level |

## Done and next

- [ ] Views 1 to 3, stages 1 and 2
- [ ] Models, five levels
- [ ] Animation, five levels
- [ ] Unreal, five levels
- [ ] Effects, if any
