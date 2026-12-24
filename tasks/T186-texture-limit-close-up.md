---
id: T186
title: Texture limit for units, and a test of a richer model up close
status: done
implementer: claude
reviewer: claude
branch: claude/T186-texture-limit-close-up
depends_on: [T180]
area: [art, hub]
scope: [content/art/**, hub/**, art/pipeline/tools/**, unreal/**, tasks/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-23): add the texture limit. Then look at the Runner with the
camera close; if it looks bad, find out if the game could switch to the high
resolution model at the closest zoom. Only a question and a test, not to be
put in the game.

## Result

- Limits `colorTexture` 2048 and `otherTexture` 1024 in the unit standard,
  checked by the audit, the Hub and `import_light_unit.py`.
- The test and its numbers: `unreal/NOTES.md`, "A richer model up close".

## Validation

- Hub: the new cases failed before the change; 238 tests pass.
- Audit: Dwarf Infantry and Dwarf Runner both 2048 / 1024, no warnings.
- The importer refuses the Runner with a 4096 colour texture.
- Checked by the implementer only; no independent reviewer ran.
