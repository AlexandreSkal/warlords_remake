---
id: T371
title: Unreal stage in the Flow, and approvals that finish the last art steps
status: review
implementer: claude
reviewer: claude
branch: claude/T371-unreal-in-flow
depends_on: [T176, T229, T356]
area: [hub]
scope: [hub/**, art/pipeline/README.md, PROGRESS.md, tasks/T371-unreal-in-flow.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: On the Citadel in the Hub, press "Approve it in the game" and see 8 of 8; then try "Approve and add it to Unreal" on another one
---

## Goal

Owner (2026-12-25): after approving the animation, a step to put the unit or building in Unreal; and the last two art
steps (7 and 8 of a building) must finish with what we really do.

## Context

Steps were marked only by the agent of the next stage. The Flow ended at the animation, so nobody marked it, and
nothing marked the check in the game: 14 units and buildings stood at "ready to mark". Approving on a card marked nothing.

## Acceptance checks

- [x] Flow stage `game` ("Unreal") for units and buildings, with its own orders
- [x] Going on marks the steps before it; approving on a card marks what it completes
- [x] "Approve it in the game" approves the animation and `model/assembled`, and starts no chat
- [x] It shows only with a picture of the game (`in-game*`, `in-match*`), and for a unit with a clean audit
- [ ] The owner has used it

## Implementer report

Three tests failed before the change. After: 300 unit tests, and 42 e2e tests of the Flow, art, voice and phone; the
rest of the e2e suite was not run. No real run was started, so the orders of the new stage are untried.
`import_building.py` still serves only the Citadel: the first run for another building has to widen it.

## Review

Self-review by Claude; no independent reviewer ran.
