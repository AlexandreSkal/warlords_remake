---
id: T583
title: Join and rig the Dwarf Hero
status: review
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
waiting_on: owner
owner_action: Look at model/assembled and rig/body VA01 of the Dwarf Hero in the Hub and accept them or ask for changes.
---

## Goal

Owner request in the chat (2026-12-27): join the pieces of the light Dwarf Hero and give him bones (art step 7).

## Acceptance checks

- [x] One mesh, one material, within 6,000 triangles, 35 bones and the texture limits (`verify.py` passes: 5,978 and 25).
- [x] Shared skeleton unchanged; hammer and standard on bones of their own.
- [x] Four test poses: both hands reach, no piece goes through the trunk, the standard stands on the ground.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepted it; `blender` marked.

## Implementer report

How, and notes for step 8: `art/models/dwarves/dwarf-hero/rig/README.md`. Not seen in Unreal; the clips are step 8.

## Review

Self-review by Claude, by eye and `verify.py`; no independent reviewer ran.
