---
id: T169
title: Join the Dwarf Runner and give it the shared skeleton
status: review
implementer: claude
reviewer: claude
branch: claude/T169-dwarf-runner-rig
depends_on: [T166, T168]
area: [art]
scope: [art/models/dwarves/dwarf-runner/rig/**, content/art/dwarves/dwarf-runner/**, tasks/T166-dwarf-runner-light-model.md, tasks/T169-dwarf-runner-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at rig/body and model/assembled v001 of the Dwarf Runner in the Hub.
---

## Goal

Owner (2026-12-23): both light models are approved, make the skeleton. This
task is the Runner; the Infantry and the skeleton definition are T168.

## Requirements

1. Art step 7: one mesh, one material, detail kept in one texture set.
2. The shared skeleton of T168, without fingers, `Armature` with root on top.
3. Satchel and rope hang from the belt and stay outside the body when running.

## Implementer report

- 5,477 triangles, 23 bones, 2048 px colour, normal and ORM. No Tripo credits.
- `verify.py` passes, blend and exported FBX. With a knee raised 65 degrees at
  most 9% of satchel and rope is more than 1.5 cm inside the trousers.
- Tested with Walk, Attack and AttackLeap of the old dwarf. Those are tests;
  the Runner's own clips are step 8.
- Not imported in Unreal yet (step 9). The 1.40 m height is provisional.

## Review

Checked by the implementer only; no independent reviewer ran.
