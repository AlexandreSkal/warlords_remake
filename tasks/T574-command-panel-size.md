---
id: T574
title: The page of a building keeps its size from card to card
status: review
implementer: claude
reviewer: codex
branch: claude/T574-command-panel-size
depends_on: [T543]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, PROGRESS.md, tasks/**]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: owner
owner_action: Move the mouse over the cards of the Citadel in a match and say if the page is right.
---

## Goal

The owner (2026-12-27): the page of a building grows and shrinks with the lines of text about the card under the mouse. It
must have one size with room for the text, about 3 or 4 lines.

## Requirements

1. The page does not move or change its size when the mouse goes from card to card.
2. The longest text of any card fits.

## Acceptance checks

- [x] `Hud.Screen.About` fails with too little room (48) and passes with 114: every card of every building at every level,
  with and without what it needs, the pages of buildings and walls, attitudes and spells.
- [x] Seen in a match: Citadel, Armory and the page of buildings, two cards each.

## Implementer report

- `WarHud::AboutHigh`: the name and four lines, measured with the letters of the game. Four lines are needed by the Armory and
  the Foundry on the page of buildings; most cards have one to three. The row of the queue has a fixed height too.
- The page is about 50 px higher than it was for a card with one line. A longer text added later makes the test fail.

## Review

No independent critic ran.
