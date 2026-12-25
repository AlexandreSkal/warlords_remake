---
id: T343
title: Final concept of the Ore Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T343-ore-mine-concept
depends_on: [T335]
area: [art]
scope: [content/art/common/ore-mine/**, art/concepts/common/ore-mine/**, tasks/T335-ore-mine-options.md, tasks/T343-ore-mine-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the final concept of the Ore Mine (VA02) in the Hub.
---

## Goal

The owner picked option A, Fiel (VA01), in the Hub (2026-12-25): refine it into
`concept/character`, the finished building.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [x] Every part of VA01 and of `wbc2-details.md` is there; size of the scale guide.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- No image tool had quota (Codex until 2026-12-25 about 19:05, Antigravity until
  2026-12-31), so the pictures are rendered: `character.py` builds the mine in Blender,
  block by block, with the numbers of `scale/blockout.py`; `compose.sh` joins the views.
- `character-prompt.txt` and `draw_character.sh` draw the same concept with Codex, if the
  owner prefers a drawn picture.
- The battle is no longer a montage: real shadows, the Dwarf Infantry of the game
  (IdleShield v002) at 1.40 m, ground of Poly Haven (CC0).
- Changed from VA01: the crucible is light orange clay as in WBC2, tubes in four rows,
  three rocks at the rear of the right side, soot and ore dust where the work is.
- For the next stages: the four sides and the stages can come from the same solid, and it can be
  the high detail model, as with the Ballista (T311): Tripo tends to close the open hoist.
- `/tmp` (16 GB, in memory) was full during this task; work files went to the disk.

## Review

Self-review by Claude, part by part; no independent reviewer ran.
