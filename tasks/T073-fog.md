---
id: T073
title: Add visibility and explored terrain
status: done
implementer: claude      # owner asked for Claude directly, 2026-12-15
reviewer: claude
branch: claude/T073-fog
depends_on: []
area: [simulation, gameplay]
scope: [game/**, simulation/**, content/prototype/**]
validation: [unit, manual]
critics: [critic-architecture, critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal
Add visibility and explored terrain.

## Acceptance checks
- Verify player interaction and reset behavior with Godot integration tests.
- Unseen, explored and visible ground differ on the battlefield and the minimap.
- Hidden enemies cannot be drawn, selected, attacked or pursued by either team.
- Enemy buildings stay as last seen. Deposits and trees appear once explored.

## Implementer report
Each behaviour had a failing test first: simulation/vision_test.cpp, the fog
field in fixture_test.cpp, game/fog_test.gd and minimap_test.gd. The stale
stock and frozen badge rules were confirmed by removing them and watching
their tests fail. Desktop capture caught a white minimap that the headless
run had passed, so minimap_test.gd -- --capture now checks pixels.
Three older tests assumed full sight and were changed on purpose:
fixture_test.cpp (no building on unseen ground), scenario_test.gd and
controls_test.gd (approach before attacking). match_test.gd reads hidden red
units from snapshot().

Known limits: routes avoid unseen obstacles, sight ignores trees and sight
radii are prototype values.

## Review
Self-review by the implementing session against the architecture, gameplay and UI
checklists. No independent reviewer ran.
