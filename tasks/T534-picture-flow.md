---
id: T534
title: The picture of a unit has a track of its own in the Hub, beside Voice and VFX
status: review
implementer: claude
reviewer: claude
branch: claude/T534-picture-flow
depends_on: [T531, T533]
area: [hub]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Open a unit in the Hub, Picture in the Flow, and make another picture with the sliders
---

## Goal

The owner (2026-12-27) wants to make the picture of any unit or building from the Hub, at any time, in parallel to the stages.

## Requirements

1. A third track, Image, in the row that T531 makes for Voice and VFX. It never holds back the stages.
2. A button makes the picture with the script of T533, with the WBC2 picture as the reference of angle and pose.
3. The owner sees it beside the original on black, approves it or asks for a change. The approved one goes to the game.
4. Without a model the track says what is missing.

## Acceptance checks

- [x] Hub unit and e2e tests
- [x] A picture made with the real Blender through the page, on a copy of the content
- [ ] The owner makes and approves one, and sees it on a card after the game starts again

## Implementer report

The track is called Picture and stands with Voice and VFX under the stages. "Make the picture" runs `unit_picture.py`
with the sliders Turn, Seen from above, Pose and Moment. The result is the art slot `picture/card`, beside the WBC2 one;
its approval copies it to `content/ui/pictures/`, which the game reads when it starts.

- `node --test` in `hub/`: 329 pass. Full e2e: 221 passed, 1 failed (`flow-levels.spec.js:29`, not about pictures), which
  passed 9 of 9 when repeated.
- Mines, heroes and researches have no track: no card, or no model.
- "Make it like this" for the Citadel fails until its light model is back in the media folder (see T533).

## Review

Not reviewed by an independent critic.
