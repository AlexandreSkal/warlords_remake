---
id: T644
title: Etheria as a war map, with castles, troops to move, attacks and distance
status: review
implementer: claude      # session opened by the owner, 2026-12-29
reviewer: claude
branch: claude/T644-etheria-war-map
depends_on: [T636]
area: [hub, art]
scope: [hub/**, art/models/world/etheria/**, content/world/etheria/**, tasks/T644-*, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Open /world/provinces, drag a few troops and say if the war map, the attack animation and the grey stay
---

## Goal

Owner, 2026-12-29: castles in place of the mark of each capital, and the map as a war map on which somebody places marks and moves troops.
Then: names of the regions hidden at first, with a small menu to show them; an animation for maps that can be attacked, distant ones greyish.
Then: every province on the border of the lands taken can be attacked, and the troop moves freely between the lands it holds; the grey is good.

## Requirements

1. The map looks drawn on paper; its coasts are those of the 117 provinces.
2. Each of the 12 capitals has a miniature of the castle of its race.
3. Each civilization has lands and a troop, which goes anywhere inside them and attacks any province on their border, by land or sea.
4. Names of the regions are off at first; a menu on the map turns them on.
5. Seen from one civilization: provinces on the border of its lands are animated, those two steps from them a little grey, the rest greyer.

## Acceptance checks

- [x] `hub/test/war-table.test.js`: borders, free moves, distance, provinces that change hands, undo, memory.
- [x] `hub/e2e/provinces.spec.js`: castle at the capital; drag to a border and inside the lands, refused elsewhere, kept after a reload, sent home; two clicks,
  keyboard and list; the satellite picture; clean start and the menu; attack, near, reduced motion. Each failed first.
- [ ] The owner sees it.

## Implementer report

- Pictures: three free ones of Tripo Studio; originals and prompts in `~/Projects/warlords-media/world/etheria/war/`.
- `art/models/world/etheria/war.py` bends the drawn map onto the provinces (the picture had its north and west coasts up to 60 pixels off), draws the
  outer sea there again, and cuts out the castles and troops. Output: `content/world/etheria/war/`.
- `hub/public/components/war-table.js`: the rules, without a screen; `troops.js`: the list. The table is kept in the browser only, not in `content/`.
- Decided here, not by the owner: a troop that loses its province falls back to its capital or another province, and without lands it is out.
- This is a table to try the look: no battles, turns, owners that change or enemy moves. The troop is one figure for each race, not its real units.
- People who ask their system for less motion get a still glow.

- Second round (free moves): unit 403 pass; e2e in four parts at once 236 pass, 7 failed in `art-compare`, `entity-pages`, `flow-building`,
  `flow-levels`; by file they all pass. First round: unit 397 pass. e2e in four parts at once: 233 pass, five failed in `flow*` and `mechanics-map`, one did not run; run by file they all pass here, and
  `mechanics-map.spec.js:199` fails now and then on main too.

## Review

No independent critic ran.
