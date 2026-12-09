---
id: T028
title: Unit and building sounds in the WBC2 reference
status: todo
implementer: codex
reviewer: claude
branch: codex/T028-reference-sounds
depends_on: [T014]   # same hub/public/app.js and reference pages
area: [hub, data]
scope: [reverse-engineering/scripts/build_sounds.py, reverse-engineering/scripts/test_sounds.py, reverse-engineering/scripts/fixtures/**, reverse-engineering/README.md, hub/server/files.js, hub/server/index.js, hub/public/**, hub/test/**, hub/e2e/**, hub/README.md]
validation: [unit, e2e]
critics: [critic-data, critic-ui, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

In WBC2, clicking a unit or a building plays a sound. The owner wants
those sounds in the Hub reference, next to each unit and building, to
rework them later (SFX work).

## Context

Findings (Claude, 2026-12-09, on pc-gamer):

- `xcr_tool.py extract <archive> <out>` already extracts `.xcr` archives.
- Unit speech: `game-files/wbc2/English/GameSpeech.xcr`, 1207 files named
  `<unit code 4 chars><Kind><n>.wav`, for example `AAARSelect1.wav`,
  `AAAROrder3.wav`, `AABAReady.wav`, `AAARDeathblow.wav`. Kinds seen:
  Select (422), Order (419), Ready (119), Deathblow (82), plus Spell,
  Conversion, CantBuild, Mana, Build. Files starting with `S`
  (`System0.wav` ...) are system voice lines, not units.
- Building sounds: `game-files/wbc2/SoundFX.xcr`, named by building
  code, for example `BPHG.wav`, `BRCX.wav`, `BKHX.wav`. Building records
  have codes like `BKB0..BKB4`; match the exact code first, then the
  code with the level digit replaced by `X`, then the first 4 chars.
  176 of 188 buildings match this way.
- All files are RIFF WAV PCM (8 or 16 bit, 11-44 kHz), so browsers play
  them as is. About 140 MB in total.
- Generic combat sounds (`Attack01.wav`, `Death*.wav`, `Missile*.wav`)
  are not linked to units by name. Out of scope.
- The game files are only on pc-gamer. On Windows, use fixtures: build a
  tiny `.xcr` fixture with the existing format (see `xcr_tool.py`
  docstring) holding two short WAVs.

## Requirements

1. `build_sounds.py <game_dir> <extracted_dir>` extracts both archives
   into `<extracted_dir>/sounds/{speech,sfx}/` and writes
   `<extracted_dir>/sounds.json`:
   `{"units": {"<code>": {"select": [...], "order": [...], "ready": [...],
   "deathblow": [...], "other": [...]}}, "buildings": {"<code>": "<file>"},
   "unmatched": {...}}`. Safe to run twice. Extracted files stay out of
   git (`reverse-engineering/extracted/` is ignored).
2. Server: `GET /reference-sounds/<speech|sfx>/<file>` serves only files
   listed in `sounds.json`, as `audio/wav`; anything else is 404 (no path
   traversal). Without `sounds.json` the Hub works and shows no sounds.
3. Reference unit and building pages: a "Sounds" block with one labelled
   play button per file (for example "Select 1", "Order 2"), using
   `<audio>` without autoplay. Matched manual rows show the sounds of
   their unit. Records without sounds show "No sound found".
4. `reverse-engineering/README.md`: add the `build_sounds.py` step after
   the parsers.

## Acceptance checks (tests first)

- Python: the fixture archive gives the expected `sounds.json`
  (grouping by kind, building fallback to `X` and to 4 chars, `System*`
  ignored); a second run changes nothing.
- Node: a listed file is served with `audio/wav`; `../`, an unlisted
  name and a missing `sounds.json` give 404 without crashing.
- e2e: a fixture unit shows "Select 1" and its `<audio>` src loads (200);
  a record without sounds shows "No sound found".
- `npm test`, `npm run test:e2e`, Python tests green. Files stay UTF-8.

## Reviewer check on pc-gamer

Run `build_sounds.py` on the real files, report unit and building
coverage, and play a few in the Hub.
