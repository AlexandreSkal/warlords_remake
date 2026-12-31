---
id: T704
title: High Elves, buildings and walls in 3D by script
status: done
implementer: claude       # session the owner opened
reviewer: codex
branch: claude/T704-high-elf-buildings-3d
depends_on: [T664, T703]
area: [art]
scope: [art/models/high-elves/buildings/**, art/models/common/walls/**, art/models/humans/buildings/work.py, art/concepts/high-elves/**, content/art/high-elves/**, content/art/shared-parts.json]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

The nine buildings, White Tower levels 2 to 5 and the walls of the High Elves as Blender solids by script, without Tripo credits, with their light
models, two stages and the film of the work (owner, 2026-12-30: "ta otimo pode seguir"). The walls follow the logic of those of the Dwarves,
with a way up to the top.

## Requirements

1. After the approved drawings; at most 15,000 triangles and one picture set.
2. The scripts of the Humans' buildings and of the common walls are used, not copied.
3. Published as `review`; only the owner approves.

## Acceptance checks

- [x] Every design, stage and film looked at beside its drawing.
- [x] `verify_move.py` and `check_backs.py` pass.
- [x] Hub tests and `art-cli.js validate` have no problems.

## Result

In the Hub as `review`, the owner approves there: `model/body`, `model/light`, `model/stage-1`, `model/stage-2` and `animation/construction` of the nine
buildings and of the walls, and levels 2 to 5 of the White Tower with the film of each climb. No Tripo credits.

- Light models: 3,646 to 14,081 triangles (the Tree of Gold), one picture set of 4096 for all buildings. Wall: block 1,242, section 162, gate 284.
- `verify_move.py` is ok for all 13 works. `check_backs.py`: no openings; what is left are the leaves of the Tree of Gold, blades with one face that are seen from
  below or behind (6% of the rays). In Unreal its material needs two sides, or they are not drawn from there.
- The scaffold checker of the Orcs was not run; the scaffolds were looked at in the pictures of the stages and films.
- The walls of the Dwarves, the logs and the bone wall keep their triangle counts after the change of `kit.py`; their pictures were not baked again.
- Wisps at work, as in the stage drawings, are units and not part of the models. The stock in front is stone, beams and shingles, without golden pieces.
- Not reviewed by an independent critic. Not done here: Unreal, which also needs `content/balance/buildings/high-elves.json`.
