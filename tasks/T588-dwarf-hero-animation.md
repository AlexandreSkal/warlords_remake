---
id: T588
title: Animate the Dwarf Hero, with a waving banner
status: review
implementer: claude
reviewer: claude
branch: claude/T588-dwarf-hero-animation
depends_on: [T583]
area: [art]
scope: [art/pipeline/mocap/**, content/art/dwarves/dwarf-hero/**, art/models/dwarves/dwarf-hero/animation/**, art/models/dwarves/dwarf-hero/rig/**, tasks/T588-dwarf-hero-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 3
attempts: 3
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five films of the Dwarf Hero in the Hub (Animation) and accept them or say what to change.
---

## Goal

Owner request in the chat (2026-12-27): animate the Dwarf Hero with the cloth of his standard waving (art step 8), as a base to talk about.

## Acceptance checks

- [x] Idle, walk, run, attack and death, in place, 24 fps; one way to move fits the balance speed (Run at 0.93).
- [x] The banner and its loose end wave in every clip; loops close; no jump.
- [x] Bones within 35 (31); shared skeleton unchanged.
- [x] Feet move with the ground; hammer, standard and body do not cut each other (`verify.py` passes, FBX files included).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [x] Changes asked by the owner (2026-12-27, on v001): the hammer held in a natural way, the attack less like a robot, from ready-made motion if it fits. Done in v002.
- [x] Changes asked by the owner on v002 of the attack: the hand stays in the middle of the haft. Done in v003 (`verify.py` checks it).
- [ ] Owner accepted it.

## Implementer report

How, and what was left out: `art/models/dwarves/dwarf-hero/animation/README.md`. Not seen in Unreal (step 9).

## Review

Self-review by Claude, by eye and `verify.py`; no independent reviewer ran.
