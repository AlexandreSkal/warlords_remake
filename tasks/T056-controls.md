---
id: T056
title: Start Phase 2 with camera, selection and movement
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T056-controls
depends_on: []
area: [simulation, gameplay]
scope: [simulation/**, bridge/**, game/**, AGENTS.md]
validation: [manual]
critics: [critic-architecture, critic-ui, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Make the static demo controllable on the desktop.

## Context

T055 provides a fixed-tick core and three actors. This is the first Phase 2 slice.

## Scope

Simulation, bridge, Godot and project instructions.

## Requirements

1. Use TDD. Keep movement in C++ and camera and selection in Godot.
2. Support individual and group orders, visual feedback and reset. Defer obstacle routing and combat.

## Acceptance checks

- [x] Units move over multiple ticks, stop and can redirect. Buildings stay fixed.
- [x] Mouse selection and right-click orders work. Camera pans and zooms within bounds.
- [x] Reset clears orders and selection. Existing verification passes.

## Implementer report

make -C simulation test first failed on missing move_to. Godot tests failed on missing native order, single and group destinations, zoom and edge spacing before each fix. game/verify.sh and desktop controls_test.gd passed on Radeon. Removed accidentally tracked core test binary. Straight-line movement only.

## Review

Independent Codex review approved. Headless and desktop input tests passed.
