---
id: T235
title: Trees and their shadows hold still while the camera moves, and a performance check
status: done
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

- [x] Both faults measured on frames filmed while the camera moves, on several
      parts of the map, before and after.
- [x] Tree blinking and shading jumps clearly lower; nothing else gets worse.
- [x] Frame time by view, zoom and army size, with the worst frames, and what costs most.
- [x] Automation tests and `check_move.py` pass.

## Result (2026-12-24)

Causes, numbers and frame times: `unreal/NOTES.md`, "Steady trees and frame
times (T235)". Picture: `unreal/captures/t235-crowns.jpg` (before, now). The
closed woods at full 4K run at about 50 frames a second, everything else at 60.
Waits for the owner's test. Not reviewed by an independent critic.

## Second round (2026-12-24)

The owner still saw shadows blink, also with the camera at rest. Reproduced
with `film_rest.py`; the first fix was luck. Switching features off one by one
left virtual shadow maps as the cause: off, no blink in 8 runs at rest. Trees
kept. Numbers in `unreal/NOTES.md`.

Owner (2026-12-24): ground good, trees still bad; merge, and T263 looks for other trees.
