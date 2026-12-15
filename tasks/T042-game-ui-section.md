---
id: T042
title: "Game: UI section (HUD layout: minimap, resources, selection, commands)"
status: done
implementer: codex
reviewer: codex
branch: codex/T042-game-ui-section
depends_on: [T040]
area: [hub, game, ux]
scope: [content/ui/**, hub/server/schema/**, hub/server/files.js, hub/public/pages/game-ui.js, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-ui, critic-gameplay]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Priority 3. Game › UI is where the in-game interface is designed (this is
the **game's** UI, not the Hub's). First version: a screen layout that
shows where each HUD element sits, and one record per element.

## Requirements

1. Content folder `content/ui/` with one JSON per HUD element (schema in
   the validator): `id`, `name`, `area` (top, bottom, left, right,
   corner-*), `purpose`, `notes`, optional `wbc2` (what WBC2 does there).
   Seed: minimap, resource bar, selection panel, command card, hero
   panel, message log. Mark them `draft: true`; text is a neutral
   description of WBC2's layout, not invented design decisions.
2. `/game/ui`: an inline SVG wireframe of a 16:9 screen with each element
   drawn in its area and labelled; clicking an element scrolls to its
   record below. Comment buttons on each record (feedback targets
   `ui/<id>`).
3. If WBC2 interface sprites exist in the extracted data, show them as
   reference next to the element; otherwise no placeholder image.

## Acceptance checks

- [x] Validator test for `content/ui` fails first, then passes.
- [x] e2e: `/game/ui` shows the wireframe and six records; clicking
      "Minimap" focuses its record; Comment opens the dialog with target
      `ui/minimap`.
- [x] `npm test`, `npm run test:e2e`, `npm run validate-content` green.

## Implementer report

- server/schema/{index,read-content}.js and test/ui.test.js. Red AssertionError id, green 1 passed.
- content/ui/*.json, server/files.js, public/pages/game-ui.js and e2e/game-ui.spec.js. Red waiting for main svg, green 1 passed including saved ui/minimap target. Areas are schematic drafts. No extracted HUD images found in the PNG or icon inventory.
- Windows unit 103 passed (3 skipped), browser 108 passed (2 skipped), 16 files valid.

## Review

### Reviewer (Codex) 1

Approved. Linux unit 106 passed, Playwright 110 passed twice, content and encoding clean.
