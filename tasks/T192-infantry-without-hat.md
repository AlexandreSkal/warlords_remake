---
id: T192
title: Dwarf Infantry without the hat, a test
status: review
implementer: claude
reviewer: claude
branch: claude/T192-infantry-without-hat
depends_on: [T168]
area: [art]
scope: [art/models/dwarves/dwarf-infantry/light/**, content/art/dwarves/dwarf-infantry/**, tasks/**, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Compare model/assembled v006 (no hat) with v005 in the Hub and choose.
---

## Goal

Owner (2026-12-23): the hat looks bad; show the Dwarf Infantry without it.

## Implementer report

- `assemble.py ... bare`: no hat, the whole head and its hair, strands that
  stood up laid down. 5,444 triangles, 1.39 m; `verify_rig.py` and all seven
  clips pass.
- Hub: `model/assembled` v006, with a picture in the game beside the hat.
- The game still has the hat. If the owner approves: new `rig/body`, clips
  exported again, import in Unreal, and `concept/character` without the hat,
  since the race page shows it as reference.

## Review

Checked by the implementer only; no independent reviewer ran.
