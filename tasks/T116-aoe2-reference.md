---
id: T116
title: Age of Empires II DE reference workspace and Hub section
status: done
implementer: claude
reviewer: claude
branch: claude/T116-aoe2-reference
depends_on: [T115]
area: [data, hub]
scope: [reverse-engineering/**, hub/**]
validation: [unit, e2e]
critics: [critic-data, critic-ui, critic-security]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-18 (Claude session). Age of Empires II DE is installed on pc-gamer (Steam app 813780,
`~/.local/share/Steam/steamapps/common/AoE2DE`). Study it like WBC2: units,
buildings, techs, and above all its user interface.

## Requirements

1. Extraction scripts for the game data (units with stats, buildings, techs,
   civilisations) and interface art, read-only on the install; output in a
   gitignored folder, documented in reverse-engineering/README.md.
2. Screenshots of the in-game UI (HUD, selection panel, command grid,
   production queue, minimap, resource bar, gates and walls), from a play
   session if it can be scripted; otherwise ask the owner for captures.
3. Hub: Reference gains "AoE2" beside "WBC2": units (as many as possible),
   buildings, techs, and a UI page with labelled regions like T115.
4. Never modify the install; extracted data and art stay out of git.

## Acceptance checks

- [x] Tests for the extractors.
- [x] e2e: AoE2 units list and UI page render with data and show an empty
      state without it.

## Implementer report

Claude, 2026-12-18. Branch `claude/T116-aoe2-reference`.

Extraction (`reverse-engineering/scripts/extract_aoe2.py`, tests
`test_aoe2.py` + `fixtures/aoe2/`): the `.dat` (`VER 8.9`) is parsed with
`genieutils-py==0.1.2` in a project venv (`reverse-engineering/.venv`,
ignored by `reverse-engineering/.gitignore`, `--system-site-packages` for
Pillow). Names from the English key-value strings, age/building/civs from
`CivTechTrees/*.json`, civs from `civilizations.json`. Output in
`reverse-engineering/extracted/aoe2/` (ignored): 446 units, 122 buildings,
473 techs, 62 civs, 96 px icons, `ui/hud.png`, `ui/layout.json`, panel
textures. Read-only on the install; `--out` inside the install is refused.
Stats are Gaia's base values (no civ bonuses); class names follow AGE.

UI: the game was not launched (Steam + login). Instead the HUD layout comes
from the game's own `widgetui/*.json` (3840x2160) and `materials.json`; the
extractor computes every widget box and rebuilds the HUD picture from the
panel textures (Britons Town Center selected, commands from the data file
button ids). `notes/aoe2-ui.json` holds 23 regions (19 from the layout,
2 marked approximate: stats, production queue), a WBC2 comparison (11
jobs) and 8 screenshots for the owner to capture. Findings in
`notes/aoe2.md`; rebuild steps in `reverse-engineering/README.md`.

Hub: menu **Reference: AoE2** → `/reference/aoe2` (overview), lists for
units (filters class, age, civilisation, search), buildings, techs, civs,
detail pages, `/reference/aoe2/ui` (regions, side-by-side WBC2 vs AoE2,
captures). `server/aoe2.js`, `pages/reference-aoe2*.js`, shared
`components/ui-shot.js`. Empty states when `extracted/aoe2` is missing.

Red then green: `python3 -m unittest test_aoe2` failed with
`ModuleNotFoundError`, then 14 OK; `node --test test/aoe2.test.js` failed on
the missing `server/aoe2.js`, then 3 pass; the 4 new e2e failed before the
pages existed. Final: `npm test` 156 pass, `npm run test:e2e` 136 pass,
`python3 -m unittest` in `reverse-engineering/scripts/` 64 OK (12 skipped).
Checked by eye at 1280 px with the real extraction.

Critic checklists (implementer): security — asset paths match a strict
regex and are realpath-contained in `<reference>/aoe2`, sections are a
whitelist, rows render as text; data — generated files stay out of git,
fixtures are small, assumptions documented; ui — captions on tables,
labelled filters, alt text, region boxes `aria-hidden` and repeated in a
table, empty states. Open: `dat/hotkeys.json` not parsed; civ bonuses not
applied; the extracted output is only in this worktree (copy
`reverse-engineering/extracted/aoe2` to the primary checkout or rerun the
extractor there after merge, venv included).

## Review

Claude coordinator review: hub unit 156 and e2e 136 rerun on pc-gamer, green. Extracted aoe2 copied to the primary checkout. Merged. No independent reviewer ran.
