---
id: T583
title: Join and rig the Dwarf Hero
status: done
implementer: claude
reviewer: claude
branch: claude/T583-dwarf-hero-rig
depends_on: [T579]
area: [art]
scope: [content/art/dwarves/dwarf-hero/**, art/models/dwarves/dwarf-hero/rig/**, tasks/T583-dwarf-hero-rig.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request in the chat (2026-12-27): join the pieces of the light Dwarf Hero and give him bones (art step 7).

## Acceptance checks

- [x] One mesh, one material, within 6,000 triangles, 35 bones and the texture limits (`verify.py` passes: 5,978 and 25).
- [x] Shared skeleton unchanged; hammer and standard on bones of their own.
- [x] Four test poses: both hands reach, no piece goes through the trunk, the standard stands on the ground.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [x] Owner accepted it (2026-12-27); `blender` marked. The banner shall wave: step 8.

## Implementer report

How, and notes for step 8: `art/models/dwarves/dwarf-hero/rig/README.md`. Not seen in Unreal; the clips are step 8.

## Review

Self-review by Claude, by eye and `verify.py`; no independent reviewer ran.
