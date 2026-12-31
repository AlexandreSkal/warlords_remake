---
id: T715
title: The maps section of the Hub shows the maps of the game, the campaign and what is open
status: review
implementer: claude      # session opened by the owner, 2026-12-31
reviewer: claude
branch: claude/T715-hub-maps-section
depends_on: [T659, T663]
area: [hub, map]
scope: [hub/**, content/world/**, tasks/**, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /world and say which improvements of the map come first; may the placeholder world "Borderlands" go?
---

## Goal

Owner, 2026-12-31: the maps section of the Hub looks out of date; bring it up to what we have today, look for open map tasks, and go back
to work on the map. The owner wants some improvements to the map before all is lined up in the Hub.

## Requirements

1. `/world` shows the campaign of Etheria and every map the start menu offers, with a picture, instead of the placeholder world.
2. It lists the open map tasks by itself: those with `map` in their `area`.
3. A map in `content/test-layouts.json` without a page in `content/world/maps/` fails a test.
4. A province says on which battlefield it is fought today.

## Acceptance checks

- [x] `hub/test/world-maps.test.js` (4) failed first and pass. `hub/e2e/maps.spec.js` was written after the page.
- [x] Unit: 423 pass. e2e in three parts: 247 of 248 pass; `upgrades.spec.js:58` failed there and passes alone, four times: it and
  `flow-building.spec.js` make the same `minotaurs/eyrie`, and clash when one server gets both, whatever this task changed.
- [ ] The owner sees it.

## Implementer report

- Pictures of Green Valley, Westeros and Flat field: taken from the game on 2026-12-31 with `capture_look.sh`; All terrains: those of T663.
- Sizes, starts and mines come from the scripts that make the maps (`unreal/scripts/terrain/`); written by hand, no test compares them.
- The placeholder world "Borderlands" is still there, under "Placeholders" at the end of the page.
- Found: no province names a battlefield, so all 117 battles are on Green Valley, whatever the climate.

## Review

No independent critic ran.
