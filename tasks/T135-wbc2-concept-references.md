---
id: T135
title: WBC2 reference sheets, Dwarf style guide and first three concepts
status: in-progress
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
needs_owner_approval: true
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

- [ ] Tests for the portrait crop and frame split fail first, then pass.
- [ ] Sheets exist for all 144 units; missing art is reported.
- [ ] Three concepts in the Hub, waiting for the owner.

## Implementer report

## Review
