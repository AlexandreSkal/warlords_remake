---
id: T229
title: Start and follow the art flow of buildings from the Hub
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T229-building-flow
depends_on: [T173, T176]
area: [hub, art, docs]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md, tasks/T229-building-flow.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Owner (2026-12-24): the Flow works very well for units, but a building could
not be started from the Hub; the Dwarf Citadel was made by prompt. Buildings
need the same flow (start, choose, approve, redo), modelled on the Citadel.

## Context

- The server already follows the eight building steps (T173) and the Flow page
  could start a building, but the page of a building has no art panel, and the
  form of `/production/art` always creates a unit.
- The prompts of a run speak of T-poses, gear and skeletons.
- WBC2 names carry a level ("Citadel 1", "Orchold - Level 1").

## Requirements

1. The page of any building shows its art, or a button that creates it as a
   building and starts the three concepts.
2. The new art form asks for unit or building.
3. The runs of a building get goals of their own, following the Citadel.
4. The level is left out of the name of a building's art.

## Acceptance checks

- [ ] Tests failed before the change and pass after it.
- [ ] One e2e test goes from the page of a building to the approved concept.
