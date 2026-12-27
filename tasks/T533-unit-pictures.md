---
id: T533
title: Units and buildings show a picture of their 3D model on the cards of the game
status: in-progress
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
waiting_on:
owner_action:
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

- [ ] Test of the screen: a unit with a picture shows it, one without shows its initials
- [ ] Buttons and keys of the cards work as before
- [ ] Seen in the game, in a capture

## Implementer report

## Review
