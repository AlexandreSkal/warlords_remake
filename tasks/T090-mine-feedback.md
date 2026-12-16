---
id: T090
title: Show the remaining rebuild time on conversion attempts
status: done
implementer: codex
reviewer: codex
branch: codex/T090-mine-feedback
depends_on: [T086]
area: [simulation, gameplay]
scope: [game/**]
validation: [unit, manual]
critics: [critic-gameplay, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Explain why a mine is unavailable when the player tries to convert it.

## Context

T086 review 3, game/economy.gd:196. A rebuilding mine reports no route.

## Acceptance checks

- Show Rebuilding and seconds left, using only the last observed state.
- Test the message in the viewport, including under fog. Run game/verify.sh.

## Implementer report

- game/fog_test.gd: viewport clicks on visible ruins and remembered ruins after hidden recovery.
- Red: godot --headless --path game --script fog_test.gd reported Assertion failed at fog_test.gd:202.
- game/economy.gd: reuse the observed stock message for rebuilding mines before issuing conversion orders.
- Green: fog_test.gd passed. game/verify.sh printed "Simulation and desktop checks passed".

## Review

Reviewer (Codex): Approved. Clean checkout game/verify.sh, encoding and conflict checks passed. No blocking findings.
