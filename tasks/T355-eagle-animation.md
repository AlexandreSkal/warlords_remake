---
id: T355
title: Animate the Eagle
status: review
implementer: claude
reviewer: claude
branch: claude/T355-eagle-animation
depends_on: [T351]
area: [art]
scope: [art/models/dwarves/aaeg/animation/**, content/art/dwarves/aaeg/**, tasks/T351-eagle-rig.md, tasks/T355-eagle-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the five clips of the Eagle in the Hub (all VA01); accept, or ask for a new version. Decide if the fall stays as its death
---

## Goal

Owner request from the Hub Flow (2026-12-25): art step 8. Idle, two ways to move, attack and
death, with the character of the WBC2 original.

## Acceptance checks

- [x] Idle, Walk, Run, Attack and Death in the Hub as review, with film, sheet, GLB and FBX.
- [x] One way to move fits the balance speed (Run at 0.99).
- [x] `animation/verify.py` passes for the five clips and their FBX.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- What each clip does and what comes from WBC2: `art/models/dwarves/aaeg/animation/README.md`.
- Ours, not WBC2: the drop to the enemy in the attack, and the fall as death.
- Looked at as sheets and enlarged stills, not as playing film. Not in Unreal yet (step 9).

## Review

Self-review by Claude; no independent reviewer ran.
