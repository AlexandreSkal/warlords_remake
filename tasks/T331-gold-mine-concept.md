---
id: T331
title: Final concept of the Gold Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T331-gold-mine-concept
depends_on: [T328]
area: [art]
scope: [content/art/common/gold-mine/**, art/concepts/common/gold-mine/**, tasks/T328-gold-mine-options.md, tasks/T331-gold-mine-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the final concept of the Gold Mine (VC02) in the Hub.
---

## Goal

The owner picked option C, Moderna (VC01), and asked to go on (2026-12-25): refine it
into `concept/character`, the finished building.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-c@v001`.
- [x] Every part of VC01 and every identifying detail of `wbc2-details.md` is there.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- Drawn with `draw_character.sh`, corrected once with `fix_option.sh character`.
- Changed from VC01: the square hole of the platform is clearly open, the drums have
  eight holes in every view, the blue shoes are taller with the V of WBC2, the wood and
  iron look more used, the front railing opens at the cart in both pictures.
- Left: mine and dwarves are both about 8% larger on the screen than in the guide, so
  their proportion is right; `scale/blockout.py` rules the size.
- `scale/blockout.py` still has the plain shape of WBC2. Before the views, give it the
  parts of option C: struts, prop, stone feet, bucket, leaning frame posts.
- The frame is open. As with the Ballista (T305, T311), Tripo may close it: take the
  views and the high detail from a Blender solid.
- Moving parts for later: drums with coil and axle, rope, bucket.
- After the approval, write `content/art/common/style.json` from it (look proposed in T328;
  the owner has not answered that question by itself).

## Review

Self-review by Claude, part by part; no independent reviewer ran.
