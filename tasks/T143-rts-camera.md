---
id: T143
title: Fix the RTS camera in Unreal with a test scene
status: review
implementer: claude
reviewer: claude
branch: claude/T143-rts-camera
depends_on: []
area: [gameplay, art]
scope: [unreal/**, tasks/T143-rts-camera.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Try the camera list in L_DarkPlains and approve the merge.
---

## Goal

Owner request (2026-12-23): the 3D models follow the concepts but do not
read well in an RTS, and the camera itself looks wrong. Settle the camera
first, in a scene with buildings and characters. Proportions, team colour
and terrain come next and become a rule for every model.

Reference: Game of Thrones: War for Westeros (look only: camera,
proportions, terrain mood; no assets are taken from it).

## Decisions (owner, 2026-12-23)

- Unreal, not Godot. Godot is not continued (T144).
- Perspective camera, 38 degrees by default (chosen 2026-12-23). A list in
  the game switches between 32 and 38 so the owner can keep comparing; the
  46 degree and orthographic views are removed.
- Rotation: yes if the modern RTS games have it. Age of Empires IV and
  Company of Heroes 3 do, so the camera turns; keys follow AoE IV.
- Test scene from ready-made models, nothing generated in Tripo.
- New 3D models are paused until the camera and proportions are settled.

## Findings

- Godot camera: orthographic, 33 degrees. Unreal sample: orthographic, 50
  degrees. The reference is perspective; its selection rings give roughly
  29 degrees near the top of the screen and 38 below the middle, so a pitch
  of about 37 and a vertical FOV near 32 (estimates from compressed video).
- Reference soldiers are nearly realistic in proportion. They read by big
  shields, capes, wide stances, spacing and strong colour on a dark, dull
  ground. The Dwarf Infantry has almost no team colour, against its own
  style guide.

## Requirements

1. The camera is perspective, turns around the ground point it looks at,
   and pans, drags and zooms correctly at any angle.
2. A list on screen and keys 1 and 2 pick 32 or 38 degrees; it starts at 38.
3. A scene with a castle, houses, 20 dwarves and 20 skeletons.

## Acceptance checks

- [x] `unreal/scripts/build_and_test.sh` fails with stubs, then passes.
- [x] `unreal/scripts/check_camera_keys.py` passes in Play.
- [x] `unreal/scripts/capture_camera.py` passes and writes the pictures.
- [x] `unreal/scripts/check_camera_list.py` passes: real clicks on the list
      change the camera, and the keys still work after a click.
- [x] Owner picks the camera: 38 degrees.

## Next, after the choice

Proportions, team colour and terrain through the chosen camera, then the
rule in `art/pipeline/README.md`: no model is approved before it is seen
in the game camera.
