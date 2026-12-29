---
id: T610
title: The percentage of a conversion over the head, and Ctrl+C in a group
status: review
implementer: claude
reviewer: codex
branch: claude/T610-conversion-percent-and-key
depends_on: [T576]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/README.md, content/mechanics-map/economy.json]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Convert a mine with Ctrl+C, alone and in a group; if the key still fails, say what was selected and what the message says.
---

## Goal

Owner, 2026-12-28: a conversion does not show its percentage over the head of the hero, to know how much is missing; and
the key Ctrl+C does not work.

## Context

- The key itself arrives: tried with true events and, in a private gamescope, with a key press of X. With the hero alone
  and a mine in reach (20 m at level 1) it converts.
- It failed in a group: the button asked only the first who can convert. A Dwarf Lord (8 m) with nothing around him refused
  it for the hero beside a mine.
- Pressed again during a conversion, it began anew at 0, and nothing on the hero told so.
- With nothing in reach it only says "There is nothing here to convert": the decision of the mechanic is "same" as WBC2.
- With the page of the Citadel open, Ctrl+C repeats the unit on the letter C. Not changed.

## Acceptance checks

- [x] `Hud.Screen.Converting`, by key and by button; it failed before the change.
- [x] A picture of a running game with the bar and the number.

## Implementer report

`AWarScreen::ConvertingText`, `PaintConverting`; `Press("convert")` orders only those who have something to take;
`WarHud::Grid` describes one of them. Works for the hero, the generals and the Citadel, and for a rival that is seen (red).
T608 has the same source folder in its scope (the clip of converting): merge with care.

## Review

(Not reviewed by an independent critic.)
