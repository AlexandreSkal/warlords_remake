---
id: T235
title: Trees and their shadows hold still while the camera moves, and a performance check
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T235-steady-trees
depends_on: [T178, T230]
area: [art, performance]
scope: [unreal/**, tasks/T235-steady-trees.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner (2026-12-24), after testing T230: the trees still blink a little, and
their shading looks wrong now and then while the camera moves. Fix both, and
say how performance stands: is it playable?

## Acceptance checks

- [ ] Both faults measured on frames filmed while the camera moves, on several
      parts of the map, before and after.
- [ ] Tree blinking and shading jumps clearly lower; nothing else gets worse.
- [ ] Frame time by view, zoom and army size, with the worst frames, and what costs most.
- [ ] Automation tests and `check_move.py` pass.
