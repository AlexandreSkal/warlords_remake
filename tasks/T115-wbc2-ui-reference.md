---
id: T115
title: WBC2 user interface reference in the Hub
status: done
implementer: claude
reviewer: claude
branch: claude/T115-wbc2-ui-reference
depends_on: []
area: [hub, data]
scope: [hub/**, reverse-engineering/scripts/**, reverse-engineering/notes/**]
validation: [unit, e2e]
critics: [critic-ui, critic-data]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). Before redesigning the game UI, collect how WBC2 lays out its interface.

## Requirements

1. Screenshots of WBC2 screens (in-game HUD with hero, unit group, building
   selected, production dialog, spellbook, minimap, message log, menus) using
   the scripted sessions (`reverse-engineering/scripts/play_wbc2.py`) and the
   interface sprites already extracted.
2. A Hub page under Reference: WBC2 > UI with each screen, labelled regions
   (what sits where, size on a 1024x768 screen), and the hotkeys
   (`Hot_Keys.txt`).
3. Extracted images stay out of git; the Hub serves them from the extracted folder.

## Acceptance checks

- [x] Test: the UI reference page lists the screens and regions.
- [x] e2e: the page shows images when the extracted data exists and an empty
      state when it does not.

## Implementer report

Claude, 2026-12-18. Branch `claude/T115-wbc2-ui-reference`.

Changed files:
- `reverse-engineering/scripts/capture_ui.py` (+ `test_capture_ui.py`,
  `fixtures/ui/Hot_Keys.htm`): `play menu|hud` replays sequences through
  `play_wbc2.py`; `collect <extracted>` copies screenshots from
  `play/shots/` to `extracted/ui/`, crops the minimap and message bar, keys
  nine `GlobalPict` bitmaps and parses `Hot_Keys.htm` into `hotkeys.json`
  (6 sections, 101 rows).
- `reverse-engineering/notes/wbc2-ui.json` (regions, hand-written) and
  `wbc2-ui.md` (capture steps, findings, gaps).
- Hub: `server/wbc2-ui.js` (`GET /api/reference/ui`,
  `/reference-assets/ui/...`), `public/pages/reference-ui.js`, route
  `/reference/ui`, card **User interface** on `/reference`, CSS, README.
- Tests: `test/wbc2-ui.test.js` (screens listed, every region box inside
  its image, images and hot keys null when missing), e2e
  `reference-ui.spec.js` and `reference-ui-missing.spec.js`, fixture
  `e2e/fixtures/reference/ui/` (32x24 PNG, one hot key);
  `hub-fixture.js` copies the notes file into the e2e root.

Screens (play_wbc2 session, Dwarf start, hidden random map): main menu,
skirmish setup, HUD with hero / hero attributes / group / building /
production queue, build dialog, production dialog, game menu, minimap and
message bar (crops), control panel bitmap. Menu hovers and the hero, build
and game-menu shots replay with `capture_ui.py play`; building, production
and group shots were taken by hand with `play_wbc2.py do` because they
depend on the random map (steps in `notes/wbc2-ui.md`).

Not captured: spellbook (the level 1 hero had no profession or spells; S
did nothing), shown with its likely bitmaps instead. No separate message
log exists (messages share the top bar; Space cycles them). The minimap is
mostly black (hidden map).

Red then green: `python3 -m unittest test_capture_ui` failed with
`ModuleNotFoundError: capture_ui`, then 3 passed; `node --test
test/wbc2-ui.test.js` failed on the missing `server/wbc2-ui.js`, then 2
passed. Final: `npm test` 153 pass, `npm run test:e2e` 132 pass,
`python3 -m unittest` in `reverse-engineering/scripts/` 50 OK (12 skipped).
Checked visually at 1280 and 360 px with the real `extracted/ui/`.

Critic checklists (critic-ui, critic-data) applied by the implementer:
images have alt text, region boxes are `aria-hidden` and repeated in a
table, tables scroll at 360 px, empty states for missing images and hot
keys; generated images stay in `extracted/`, fixtures are small, findings
in `notes/`. Open: `reverse-engineering/README.md` (outside the task scope)
does not list `capture_ui.py collect` among the rebuild commands; the gems,
portrait badge and most command icons are not identified.

## Review

Claude coordinator review: hub unit and e2e rerun on pc-gamer, green. Images copied to the primary checkout extracted/ui. Merged. No independent reviewer ran.
