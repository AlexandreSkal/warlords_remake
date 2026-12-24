---
id: T216
title: Animate the RuneLord after WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T216-runelord-animation
depends_on: [T214]
area: [art]
scope: [art/models/dwarves/runelord/animation/**, content/art/dwarves/runelord/**, tasks/T214-runelord-rig.md, tasks/T216-runelord-animation.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the six animations (VA01) of the RuneLord in the Hub; approve them or ask for new versions
---

## Goal

Owner request from the Hub Flow (2026-12-24): art step 8. The clips the art flow
asks for, with the character of the WBC2 unit ADOX, reusing motion of units with
the same skeleton when it fits.

## Requirements

1. Idle, two ways to move, attack and death; one gait fits balance speed 3 (150 cm/s).
2. Feet and staff do not slide on the ground; the staff stays in the hand and out of the body.
3. In the Hub as review, with films beside the WBC2 sprites where a sheet exists.

## Acceptance checks

- [x] `verify.py` passes on the clips and on the six exported FBX files.
- [x] Looked at frame by frame from the side and front right, and beside WBC2.
- [ ] Owner accepts them; then mark `animation`.

## Implementer report

- Six clips, table in `art/models/dwarves/runelord/animation/README.md`.
- Reused: walk of the Dwarf Runner, fall of the Dwarf Infantry; captured heavy run
  for the jog. Cast, idle and rune drawing are keyed after the WBC2 sheets.
- Differs from WBC2: standing and walking slowly, the staff is upright; dying, he keeps it in his hand.
- Not tested in Unreal (step 9). No spell effect yet.

## Review

Self-review by Claude; no independent reviewer ran.
