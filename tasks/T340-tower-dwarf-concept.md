---
id: T340
title: Final concept of the Dwarf Tower
status: review
implementer: claude
reviewer: claude
branch: claude/T340-tower-dwarf-concept
depends_on: [T339]
area: [art]
scope: [content/art/dwarves/tower-dwarf/**, art/concepts/dwarves/tower-dwarf/**, tasks/T339-tower-dwarf-redo.md, tasks/T340-tower-dwarf-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the final concept of the Dwarf Tower (VA03) in the Hub.
---

## Goal

The owner picked option A, "Fiel: Barro da Citadel" (VA02), on 2026-12-25: refine it into
`concept/character`, the finished building, with its wall detail and its size.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v002`.
- [x] All 13 parts of `wbc2-details.md` and every detail of VA02 are there.
- [x] Size and cameras of `scale/blockout.py`.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- **Rendered, not drawn.** Codex refused with "usage limit reached" (until 2026-12-25
  19:05) and Antigravity is out until 2026-12-31. `character/tower.py` builds the tower in
  Blender with real materials; `character/compose.py` joins the sheet and puts the game
  view, with its shadow, on the battlefield drawn for VB01.
- If the owner prefers a drawn picture: `character/draw.sh <empty folder>` (prompt ready).
- Corrected from VA02: the blue bands have the height of WBC2 (0.55 and 0.50 m; they were a
  fifth too thin); the back has its own stains and patches instead of a copy of the front.
- Left: the clay is a little darker and less orange than in VA02.
- Kept from VA02: riveted blue iron bands, clay with rain streaks and worn patches, small
  blocks on the posts, rust at the upper left of the dome.
- The next stages can start from this solid: views, stages and high detail.

## Review

Self-review by Claude, part by part; no independent reviewer ran.
