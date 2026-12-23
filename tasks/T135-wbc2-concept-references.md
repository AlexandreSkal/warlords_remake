---
id: T135
title: WBC2 reference sheets, Dwarf style guide and first three concepts
status: done
implementer: claude
reviewer: claude
branch: claude/T135-concept-references
depends_on: [T128, T129]
area: [art, data]
scope: [reverse-engineering/scripts/rle_sprite.py, reverse-engineering/notes/sprites.md, reverse-engineering/scripts/build_reference_sheets.py, reverse-engineering/scripts/test_reference_sheets.py, reverse-engineering/README.md, art/pipeline/**, art/concepts/dwarves/**, content/art/dwarves/dwarf-crossbow/**, content/art/dwarves/runelord/**, content/art/dwarves/dwarf-berserker/**, AGENTS.md, PROGRESS.md, tasks/T135-wbc2-concept-references.md]
validation: [unit, manual]
critics: [critic-data]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-22): produce concepts for every unit starting from
the WBC2 sprites, with **Warlords' own identity**: keep silhouette and
role, redesign the rest. This task builds the references for all units and
proves the method on three Dwarves.

## Context

- 144 balance units; 142 have a decoded interface portrait (~140 px). Some
  portraits come with the interface buttons attached or are busts.
- The owner approved sending the WBC2 portraits to Canva as references.
- The Dwarf Infantry (T128, T130) already exists and anchors the race style.

## Requirements

1. A script builds one reference sheet per balance unit: clean portrait,
   game frames from the walk or idle sheet, name, race, role, manual text.
   Units with no portrait are listed, not skipped silently. Output stays in
   `reverse-engineering/extracted/` (outside git).
2. `art/pipeline/styles/dwarves.md`: shape language, palette, materials,
   team colour, body classes and what each of the 11 units keeps or changes.
3. `character-front` concepts for Dwarf Crossbow, Runelord and Dwarf
   Berserker, following the image rules in `art/pipeline/README.md`, added to
   the Hub in review with prompt, provider and verdict.
4. The method is written in `art/pipeline/README.md`.

## Acceptance checks

- [x] Tests for the portrait crop and frame split fail first, then pass.
- [x] Sheets exist for all 144 units; missing art is reported.
- [x] Three concepts in the Hub, waiting for the owner.

## Implementer report

- `rle_sprite.py`: animation sheets were skewed because shadow runs
  (`FA n`, `RS` files) were drawn as colours, and `FF FF` ended rows that
  had a real 255-pixel gap. Tests failed before (2 failures, 4 errors) and
  pass now (8). The 142 existing unit icons decode to the same pixels.
- `build_reference_sheets.py`: 144 sheets in
  `reverse-engineering/extracted/reference-sheets/` (outside git), all with
  a portrait. Iceguard and Wisp were thought missing; their sprites are
  named `.bmp`. Four effect units (Air, Fire, Water Elemental, Soul) have
  sliced frames; use their portrait.
- `art/pipeline/styles/dwarves.md`: guide for the 11 units, proposed.
- Concepts from Canva, one generation each plus 4x upscale, fitted to 88 %
  of a 2048 white PNG. Kept only in the Hub until approved; prompts are
  stored as summaries in the manifests.
  - Dwarf Berserker v001: pass.
  - Dwarf Crossbow v001: soft_fail, faded team blue, bow over the knee.
  - Runelord v001: soft_fail, runes read as a letter S, thin staff.
- Hub tests: 183 pass. Extractor tests pass; those that need the game files
  are skipped in a worktree.
- The Codex image comparison was not run: this profile does not let Claude
  start Codex.

Round 2 (owner approved the style and asked for the redo, 2026-12-22):

- Rune set in `art/pipeline/styles/dwarves-runes.svg` (six runes).
- Dwarf Crossbow v002: pass. Strong team blue, crossbow clear of the leg.
- Runelord v002: pass. `stone` rune, thicker staff; narrow the grip when the
  staff becomes its own piece.

Next: the other Dwarves in batches of 3-4.

## Review

Self-reviewed by Claude (manual session). No independent reviewer ran.
The owner asked (2026-12-22) to merge concepts still in review, so that
they can be seen in the main Hub. Approval of each concept stays open there.
