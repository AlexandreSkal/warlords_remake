---
id: T090
title: Show the remaining rebuild time on conversion attempts
status: in-progress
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

## Review
