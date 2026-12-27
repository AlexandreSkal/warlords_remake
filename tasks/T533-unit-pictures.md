---
id: T533
title: Units and buildings show a picture of their 3D model on the cards of the game
status: review
implementer: claude
reviewer: claude
branch: claude/T533-unit-pictures
depends_on: []
area: [art, gameplay]
scope: [art/pipeline/tools/**, art/pipeline/README.md, content/ui/pictures/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, tasks/**, AGENTS.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Start a match, open the cards of the Citadel, Armory and Eyrie, and say which pictures need another angle
---

## Goal

The cards that make units and buildings show only the initials of the name. Each gets a picture, as in WBC2, that says at a
glance what the click makes.

## Decisions (owner, 2026-12-27)

- The picture is our 3D model, whole, in a pose close to the WBC2 one. Not our concept.
- Black background and a thin golden border, both drawn by the game: the file itself is transparent.
- For everything that has a model. What has none keeps the initials.
- Researches have no model: a later task.

## Requirements

1. A script makes the picture of one unit or building from its model and a pose of its clips, again at any time.
2. The pictures are in git, so a checkout shows them.
3. Cards, queue, group tiles and the selection panel show them.

## Acceptance checks

- [x] Test of the screen (`Warlords.Game.Hud.Screen.Faces`): a unit with a picture shows it, one without shows its initials
- [x] Buttons and keys of the cards work as before
- [x] Seen in the game: `unreal/captures/t533-pictures-armory.jpg`, `t533-pictures-build.jpg`

## Implementer report

26 pictures: 16 units and 10 buildings, made by `art/pipeline/tools/unit_picture.py` from the poses in
`content/ui/pictures/pictures.json`. The cards and their dialog are wider, so names stand whole beside the pictures.

- `Warlords.Game`: all passed. `unreal/scripts/check_hud.sh`: all steps passed, after three of its clicks were moved: the
  Trade button (wider dialog) and two in the pause menu, which had grown before this task.
- Without a picture, so with initials: Firebat, Harpy and Titan (no clips yet), heroes and researches.
- The light model of the clay Citadel (`dwarves/citadel-wbc2`) is not in `~/Projects/warlords-media/art/`, only in its
  `.trash/`. Its picture was made from there; nothing was moved.

## Review

Not reviewed by an independent critic.
