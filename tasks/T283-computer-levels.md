---
id: T283
title: The six levels of the computer
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T283-computer-levels
depends_on: [T275]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/**, content/mechanics/**, content/mechanics-map/**]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 1
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: "implementa agora os seis níveis de dificuldade do computador".
The player chooses how strong the computer is.

## Context

`mechanics-map/match.json`, card `ai-levels`; more places that read the level
were found for this task (notes of `content/mechanics/computer-levels.json`).

## Requirements

1. Squire, Knight, Lord, Prince, Warlord, Emperor, all values in
   `content/mechanics/computer-levels.json`.
2. Before a match the player chooses one, by click or key; the last is offered first.
3. `L_Match?Level=lord` skips the question; `?Level2=` is for one side.
4. A computer without a level plays as before, so that measurements stay comparable.

Out: levels for each of several computers on the screen; personalities.

## Acceptance checks

- [ ] Tests that failed before the change and pass after it.
- [ ] True clicks choose a level in the game.
- [ ] Emperor against Squire, computers only: the Emperor wins.

## Implementer report

## Review
