---
id: T261
title: Attributes on the Mechanics map, without the old Mechanics page
status: done
implementer: claude
reviewer: claude
branch: claude/T261-attributes-in-map
depends_on: [T251]
area: [hub, data]
scope: [hub/**, content/mechanics-map/**, tasks/**, PROGRESS.md, AGENTS.md]
validation: [unit, e2e, manual]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-24: the attributes (Health, Combat, Magery, Speed, Training...)
belong on the Mechanics map, each with its card saying whether it will be in
the game and is in Unreal. The Mechanics page looks out of date beside the map
and may go. The two boxes of a card must say plainly which is the WBC2
reference and which is our new game, and whether we have it.

## Requirements

1. A segment `attributes` with a card for each file of `content/attributes/`.
   Cards on Heroes about the same attributes move there; no mechanic has two.
2. Mechanics and Attributes leave the menu and their lists go; old addresses
   lead to the map. The pages of one mechanic and one attribute stay: they
   hold the values and the edit form.
3. The boxes are "WBC2 reference" and "Warlords (new)"; the second says "In our
   game" and "In Unreal" in words.
4. No file of `content/mechanics/` is lost with the list.

## Implementer report

- `/mechanics`, `/attributes`, `/systems` and the three overviews lead to the
  map, on their segment (`?in=`). The overviews showed `content/systems/`,
  which does not exist; their API went too.
- 34 cards: 33 attributes and "How the ten skills are made". Eight cards left
  Heroes. States were read from the C++ code: the skills of the hero are fixed
  numbers of a level 1 Dwarf, so most are partial.
- No decision is new: each repeats that of the card it came from or links to.
- Seven cards that lacked their values got them, and Health bars got a card.
  `mechanics/movement-speed` has none: only the Godot prototype reads it.
- Failed before the change: router test and three map tests of Playwright.

## Review

Self-reviewed on a wide screen and a phone, with the real content. No
independent reviewer ran.
