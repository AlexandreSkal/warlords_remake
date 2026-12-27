---
id: T540
title: Titan (Dwarf) joined in one mesh and rigged
status: review
implementer: claude
reviewer: claude
branch: claude/T540-titan-rig
depends_on: [T539]
area: [art]
scope: [content/art/dwarves/atdx/**, art/models/dwarves/atdx/rig/**, art/pipeline/tools/join_unit.py, art/pipeline/README.md, tasks/T539-titan-pauldrons.md, tasks/T540-titan-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept model/assembled VA01 and rig/body VA01 of the Titan in the Hub, and choose its size (5.6 m, or 4.3 m with bearers of 1.40 m).
---

## Goal

Owner request from the Hub Flow (2026-12-27): bake, join and rig the light model VA04, art step 7.

## Acceptance checks

- [x] One mesh, one material, one texture set, at most 6,000 triangles and 35 bones, `root` on top.
- [x] Every piece where the accepted light model has it.
- [x] The bearers can step, the king can raise and lower the hammer; `verify.py` passes on the blend and the FBX.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `blender`.

## Implementer report

- 5,938 triangles, 34 bones. The shared humanoid skeleton does not fit five men and a throne; each pair of bearers shares its leg bones.
- The king's arms had grown together with his lap in the light model; they are cut free. A plain dark patch stays on his left thigh.
- `join_unit.one_texture`: `face` may also return how much more picture a piece gets; other units are not affected.
- Not seen in Unreal. Notes for the clips in `art/models/dwarves/atdx/rig/README.md`.

## Review

Self-review by Claude, by eye in seven poses and with `verify.py`; no independent reviewer ran.
