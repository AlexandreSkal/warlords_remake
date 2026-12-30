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

## Done and next

- [ ] Views 1 to 3, stages 1 and 2
- [ ] Models, five levels
- [ ] Animation, five levels
- [ ] Unreal, five levels
- [ ] Effects, if any
