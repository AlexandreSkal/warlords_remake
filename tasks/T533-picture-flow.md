---
id: T533
title: The picture of a unit has a track of its own in the Hub, beside Voice and VFX
status: blocked
implementer: claude
reviewer: claude
branch: claude/T533-picture-flow
depends_on: [T531, T532]
area: [hub]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner (2026-12-27) wants to make the picture of any unit or building from the Hub, at any time, in parallel to the stages.

## Requirements

1. A third track, Image, in the row that T531 makes for Voice and VFX. It never holds back the stages.
2. A button makes the picture with the script of T532, with the WBC2 picture as the reference of angle and pose.
3. The owner sees it beside the original on black, approves it or asks for a change. The approved one goes to the game.
4. Without a model the track says what is missing.

## Acceptance checks

- [ ] Hub unit and e2e tests
- [ ] Ballista, Dragon and Dwarf Lord from the button to the card of the game
