---
id: T704
title: High Elves, buildings and walls in 3D by script
status: in-progress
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
waiting_on: owner
owner_action: Approve the models and films of the nine buildings and the walls at /production/art?race=high-elves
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

- [ ] Every design, stage and film looked at beside its drawing.
- [ ] `verify_move.py` and `check_backs.py` pass.
- [ ] Hub tests and `art-cli.js validate` have no problems.
