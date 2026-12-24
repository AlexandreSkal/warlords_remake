---
id: T218
title: Make the RuneLord move as in the WBC2 original
status: review
implementer: claude
reviewer: claude
branch: claude/T218-runelord-wbc2-motion
depends_on: [T216]
area: [art]
scope: [art/models/dwarves/runelord/**, content/art/dwarves/runelord/**, tasks/T216-runelord-animation.md, tasks/T218-runelord-wbc2-motion.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the six animations and the rig (VA02) of the RuneLord in the Hub; approve them or ask for new versions
---

## Goal

Owner (2026-12-24), after seeing T216: "Anime conforme o original do wbc2".

## Requirements

1. Idle, walk, attack, idle-rune and death follow the ADOX sheets frame by frame.
2. The staff is held low at his side; it leaves his hand when he dies.
3. The checks of T216 still hold (feet, staff out of the body, wrists, speeds).

## Acceptance checks

- [x] `animation/verify.py` passes on the clips and on the six FBX files.
- [x] `rig/verify.py` passes on `rig/body` v002.
- [x] Compared side by side with the WBC2 frames.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- `rig/body` v002: one more bone, `weapon_r`, so that the staff can fly off. The
  owner did not ask for the bone; it is what the original death needs. The shared
  skeleton file does not change.
- Jog keeps the movement of v001: WBC2 has only the walk, the standard asks for two gaits.
- Differs from WBC2: timing is ours, the arms are shorter so the staff is steeper on the ground.
- Not tested in Unreal (step 9). No spell effect yet.

## Review

Self-review by Claude; no independent reviewer ran.
