---
id: T513
title: Final concept of the Titan (Dwarf) from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T513-titan-concept
depends_on: [T512]
area: [art]
scope: [content/art/dwarves/atdx/**, art/concepts/dwarves/atdx/**, art/pipeline/styles/dwarves.md, tasks/T513-titan-concept.md, tasks/T512-titan-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve VA02 (concept/character) of the Titan in the Hub, or ask for changes.
---

## Goal

The owner picked option A, Fiel: Trono de Chifres e Madeira Clara (VA01, Hub button, 2026-12-27):
refine it into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front, white) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] Checked against the 37 parts of `wbc2-details.md`; no detail of VA01 is lost from the design
      (in the battle one pair of thorns is hidden, see below).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.

## Implementer report

- Three pictures, VA02: strict front, battle, and `sheet.png` with front, side and back at one scale,
  because the front hides the great disc, the braids, the shields and the rear bearers.
- Codex ImageGen (`draw_character.sh`, prompts `character-*-prompt.txt`), `finish_character.py` for size and white.
- Changed against VA01, towards the original: large horns slim and steep; the shields and the hammer show
  one hammer crossed with one axe; gold knob on the shaft; long needle spikes.
- Battle: one redraw kept the side boards and lost a helmet wing, the next the opposite; `paste_wing.py` joins them.
- Left: in the battle only two of the three small thorns a side are seen; the group measures 3.35 m from
  spike to rear ball where the list says 2.9 m, and 2.7 m across the shields where it says 2.2 m.
  The views and the 3D set the final measures.
- Not a T-pose unit: king, four bearers (one body, four times) and the throne with its poles are separate pieces
  for the next steps. Open since T512: the group does not fit the limits of one unit (6,000 triangles, 35 bones);
  the owner decides before the light model.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
