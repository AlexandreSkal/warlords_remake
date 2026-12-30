---
id: T611
title: Arrows and bolts to look at, in place of a white line
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T611-arrow-look
depends_on: [T290]
area: [gameplay, art]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/WarMissiles.cpp, unreal/scripts/**, content/effects/**, unreal/NOTES.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-28: "primeiro que quero ajustar sao as flechas, veja como elas funcionam em outros jogos [...] a nossa parece um risco
branco meio generico. vamos tentar deixar mais moderno. igual fizemos com o fogo".

## Context

The arrow was a stretched cube with one brown colour, hidden by a pale line 13 m long. Nothing was left where it came down.
What players say of other games (forums.ageofempires.com, topics 123238, 65104 and 62570): Age of Empires IV is blamed for arrows that
are fat and bright and for trails like "a piece of rope"; Age of Empires II is praised for thin, real arrows, and its players asked for the arrows
that stay stuck in the ground when a version lost them.

## Requirements

1. An arrow and a bolt with head, shaft and feathers in the colour of the side, thin, pointing along their way.
2. The trail is air: short, faint, torn, and not a line from end to end.
3. What misses stays in the ground, or in the building it struck, quivers and is gone after a while. There is a limit.
4. No rule, damage, speed or range changes.

## Acceptance checks

- [ ] `Warlords.Game.Effects.Shafts` failed before and passes after.
- [ ] Films `arrows` and `bolts` in the Hub, for review.
