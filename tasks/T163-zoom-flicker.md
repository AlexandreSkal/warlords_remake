---
id: T163
title: No flicker while the camera zooms
status: review
implementer: claude
reviewer: claude
branch: claude/T163-zoom-flicker
depends_on: [T143, T151]
area: [gameplay, art]
scope: [unreal/**, tasks/T163-zoom-flicker.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Zoom in and out in L_TerrainLook and say if it still flickers.
---

## Goal

Owner request (2026-12-23): zooming in and out gives flickers; fix them.

## Causes and fixes

- Every wheel step showed one frame of sky. The sample pawn's own zoom moves
  the camera about five times farther away, and `RTSCameraComponent` put it
  back only after the engine had taken the camera's place for the frame. It
  now ticks in `TG_PostPhysics`, before that.
- Every wheel step blurred the whole view, which then sharpened again. Motion
  blur is now off in the project settings.

## Validation

- Test `Warlords.RTSCamera.SameFrame`: fails with the old tick group (the view
  jumps 109 m for a frame), passes now, with the five older tests.
- `film_zoom.py`, 110 frames of wheel steps from 5 to 54 m of camera height:
  no sky frame. Edge strength within one wheel step went 14.2 to 8.8 with
  motion blur; without it, it changes by about 0.1.
- `zoom_flicker.py`: 0.05 % of pixels blink on average. The worst frames
  (1.2 %) are at the closest zoom, where the pictures looked at show no pop.
- `check_selection.py`: 40, 9, 40 and 0 selected as expected.
