---
id: T041
title: "Game: race catalog with buildings, units and tech tree from WBC2 (Minotaurs pilot)"
status: done
implementer: codex
reviewer: codex
branch: codex/T041-game-race-catalog
depends_on: [T040]
area: [hub, data, game]
scope: [hub/public/pages/races.js, hub/public/pages/race.js, hub/public/pages/race-buildings.js, hub/public/pages/race-units.js, hub/public/pages/building.js, hub/public/pages/unit.js, hub/public/pages/tech-tree.js, hub/public/components/entity.js, hub/public/style.css, hub/server/**, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 3
attempts: 3
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Priority 2. Under Game › 3D Models › Races, every race from Warlords
Battlecry 2 (our default roster) has three good-looking pages: Buildings,
Units and Tech tree. Each item shows the WBC2 icon and links to its WBC2
reference record. Units say which building trains them (the base's look
may drive the unit's look, so the link matters). Use **Minotaurs** as the
pilot race in tests and in the report screenshots.

## Context

- `reverse-engineering/extracted/buildings.json` (served through the
  reference dir): each building has `races`, `produces` (unit names),
  `upgrade_chain`, `level`, `icon` (`icons/buildings/<code>.png`).
- `tech-tree.json`: per race, buildings with `code`, `name`, `tier`.
- `units-merged.json` / `units.json`: unit records with icons
  (`icons/units/...`). Reference record URLs: `/reference/<dataset>/<key>`.
- Design records in `content/races/<race>/` override names and add notes;
  WBC2 data is the fallback (rule: WBC2 is the working reference).

## Requirements

1. `/races`: a card grid of all WBC2 races with an emblem (race icon if
   one exists, else the level-1 palace/keep building icon), building and
   unit counts, and links to Buildings / Units / Tech tree.
2. `/races/<race>/buildings`: cards grouped by tier (0, 1, 2, 3, towers,
   walls). Upgrade chains (Eyrie 1-3, Palace 1-3) are one card with
   levels. Each card: icon, name, tier, cost, "Trains" (unit icons that
   link to the unit pages), "WBC2 reference →" link.
3. `/races/<race>/units`: cards with icon, name, key stats, "Trained at"
   (building icon + link; several if more than one), "WBC2 reference →".
4. Unit page shows "Trained at"; building page shows "Trains". The
   relation is computed once on the server from `produces`, matching unit
   names per race; unmatched names are listed as a validator warning, not
   dropped silently.
5. Tech tree page works for every WBC2 race (not only races with design
   content).
6. Missing icon → neutral placeholder, never a broken image. The pages
   stay usable when the reference dir is absent (empty state that names
   the regenerate command from `reverse-engineering/README.md`).

## Acceptance checks

- [x] Unit test on fixture data: the trained-at relation for a Minotaurs
      fixture (e.g. Eyrie → Firebat, Harpy, Dragon) fails first, then
      passes; unmatched names become warnings.
- [x] e2e on fixtures: `/races` shows 12 races; `/races/minotaurs/units`
      shows "Trained at" links that open the building page; building
      cards link to `/reference/buildings/<code>`.
- [x] Report includes a screenshot path of `/races/minotaurs/buildings`
      and `/races/minotaurs/units` against real data on pc-gamer.
- [x] `npm test`, `npm run test:e2e`, `npm run validate-content` green.

## Implementer report

- server/catalog.js, index.js and schema/read-content.js, test/catalog.test.js. Missing module failed first, then 1 passed. Prefer race matches, then unique names for shared producers whose units omit the race.
- public/pages/{races,race,unit,building,tech-tree}.js, style.css, e2e/catalog.spec.js and fixtures/catalog. Expected 12 cards, received 0, then passed. The tech tree renderer handles the full roster so navigation no longer sends the temporary designRaceIds flag.
- Windows unit 103 passed (3 skipped), browser 108 passed (2 skipped), content clean.
- Real data previews on pc-gamer: /tmp/T041-minotaurs-buildings.png and /tmp/T041-minotaurs-units.png.

### Revision 1

server/catalog.js uses the manual loader and original indices. public/pages/races.js lists the rebuild sequence and links to manual records. tech-tree.js keeps the page heading first. e2e/catalog.spec.js and its units.json fixture failed waiting for /reference/manual/0, then passed. Windows unit 103 passed (3 skipped), browser 108 passed (2 skipped), validation clean.

### Revision 2

server/navigation.js retains known names if extraction is unavailable. public/pages/race.js and tech-tree.js show regeneration steps. e2e/catalog-missing.spec.js received Page not found before the fix and passed after. Windows unit 103 passed (3 skipped), browser 109 passed (2 skipped), validation clean.

## Review

#### Revision 1

server/catalog.js uses the manual loader and original indices. public/pages/races.js lists the rebuild sequence and links to manual records. tech-tree.js keeps the page heading first. e2e/catalog.spec.js and its units.json fixture failed waiting for /reference/manual/0, then passed. Windows unit 103 passed (3 skipped), browser 108 passed (2 skipped), validation clean.

### Revision 2

server/navigation.js retains known names if extraction is unavailable. public/pages/race.js and tech-tree.js show regeneration steps. e2e/catalog-missing.spec.js received Page not found before the fix and passed after. Windows unit 103 passed (3 skipped), browser 109 passed (2 skipped), validation clean.

## Reviewer (Codex) 1

1. public/pages/races.js:9 needs the full rebuild sequence when extracted data is absent.
2. server/catalog.js:75 and public/pages/races.js:34 must link fallback units to their source. Cover it in e2e.

#### Revision 2

server/navigation.js retains known names if extraction is unavailable. public/pages/race.js and tech-tree.js show regeneration steps. e2e/catalog-missing.spec.js received Page not found before the fix and passed after. Windows unit 103 passed (3 skipped), browser 109 passed (2 skipped), validation clean.

## Reviewer (Codex) 2

1. public/pages/race.js:16 and tech-tree.js:113 should distinguish unavailable reference data from unknown races on direct visits.

### Reviewer (Codex) 3

1. public/pages/tech-tree.js:132 needs regenerate() for design-backed races such as Humans without extracted data, plus Playwright coverage. Blocked after exceeding max_attempts. Linux 106 unit and 111 e2e twice passed. Implementation retained on codex/T041-game-race-catalog.

### Resumption

The design-backed Rangers browser fixture reproduced the missing rebuild
commands while the design tech tree remained visible. The reference
panel now renders the shared rebuild instructions when data is absent.

### Resumption review (Codex)

Approved after the design-backed recovery regression passed. pc-gamer:
112 unit tests, 114 browser tests and content validation passed.
