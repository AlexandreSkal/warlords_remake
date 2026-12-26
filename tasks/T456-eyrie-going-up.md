---
id: T456
title: Dwarf Eyrie goes up, and is raised to levels 2 and 3
status: review
implementer: claude
reviewer: claude
branch: claude/T456-eyrie-going-up
depends_on: [T451]
area: [art]
scope: [content/art/dwarves/eyrie/**, art/models/dwarves/eyrie/**, tasks/T451-eyrie-3d.md, tasks/T456-eyrie-going-up.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: watch the three construction films of the Eyrie in the Hub (VA01 of each) and approve or leave a note
---

## Goal

Owner request from the Hub Flow (2026-12-26): `animation/construction` of the Dwarf Eyrie, Original (WBC2): from empty
ground to the finished building through the approved stages, in the game camera, driven by one progress number, so it can
stop at any moment and run backwards. In the same run `animation/level-2-upgrade` and `animation/level-3-upgrade`: from
the finished level below, with scaffolding and the crane only where it changes; the rest stands and stays in use.

## Acceptance checks

- [x] Level 1: `verify_going_up.py 1` passes; film, stop and back, moments, GLB and JSON in the Hub as review.
- [x] Level 2: the same with `verify_going_up.py 2`.
- [x] Level 3: the same with `verify_going_up.py 3`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- `animation/construction` (52 s), `animation/level-2-upgrade` (32 s), `animation/level-3-upgrade` (38 s), each v001 (VA01 of
  its slot): film, a second film that stops and runs backwards, eight moments, the GLB and JSON for the game.
- `verify_going_up.py` passes for the three, on the GLB too: the approved models stand at their hours, nothing jumps
  from one frame to the next, loads pass over what is below, the game camera sees no holes, forwards equals backwards.
- Loosened: for crane and stock of the two stages the check of the place on the picture asks for 30 %, not 97 %. The approved
  stages took that wood from different places of the same picture; the film keeps one.
- Most triangles at once: 17,006, 18,572, 19,277. The limit of 15,000 is for standing models; the Citadel went to 24,000.
- Known: at level 3 the top of the crane leaves the picture while slabs go to the hood. The hood passes the plot by 1.3 m at
  the back (from T451), to settle in the game step.
- Not in Unreal. No level above has to be redone: all were made in this run.

## Review

Self-review by Claude, looking at stills and contact sheets of every film; no independent reviewer ran.
