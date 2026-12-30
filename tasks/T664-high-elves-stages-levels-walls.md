---
id: T664
title: High Elves, building sites, levels 2 to 5 of the White Tower, walls, corrected pictures
status: done
implementer: claude
reviewer: owner
branch: claude/T664-high-elves-stages-levels-walls
depends_on: [T632, T570, T592]
area: [art]
scope: [content/art/high-elves/**, content/art/shared-parts.json, art/concepts/high-elves/**, tasks/T664-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

The owner (2026-12-30), after the report of T632: "Pode fazer as correções e dar sequência no restante. Mas as muralhas devem
seguir a lógica das dos anões. Ter possibilidade de subir nos muros."

## Requirements

1. Corrections of T632: the Scorpion's views show four rows of six bolts; the battle scenes that came out too dark are brighter.
2. Construction stages 1 and 2 of the nine buildings: concept, four sides, picture in the game.
3. White Tower levels 2 to 5, after `BKE1` to `BKE4` of WBC2: concept, four sides, picture in the game.
4. Walls of the High Elves with the pieces, sizes and rules of the stone wall the Dwarves use (`common/walls`, T570): a walkway,
   steps, doors in the blocks, archers on top (one for every two sections), a gate of 4 cells. Only the look is theirs.

## Notes

- The builders on the sites are Wisps: they are the builders of this race.
- 3D costs Tripo credits: it starts only after the owner's word on the price.
- Free pictures of the Tripo Studio page; its model "GPT Image 2.5" is called "GPT 2.5 Sunburst" there since 2026-12-30.

## Acceptance checks

- [x] Every new slot is in the Hub as review and was looked at against its design.
- [x] `art-cli.js validate` and the art tests of the Hub pass.

## Implementer report

Drawn with the free pictures of the Tripo Studio page, no credits. Every picture was looked at against its design; what was wrong was drawn again.

- **Corrections of T632**: nine battle scenes brighter (`concept/character` v002; same drawing, midtones up; the views are linked to it).
  The four units the owner had approved stay as they were. Scorpion: `views/body` v002 has four rows of six bolts. No prompt changed the
  seven columns, so the middle one was cut out of the front view (`scorpion/six-columns.py`).
- **Walls**: `high-elves/walls`, the pieces, sizes and rules of `common/walls` v003 in the look of the race: walkway, steps to every block,
  doors at the foot, archers on top (`in-game.png`), one place for every two sections (`slots.png`), gate of 4 cells, stages 1 and 2.
  `shared-parts.json` says so. The section cut across is left out of the views: it came without its walkway; `common/walls` has it.
- **White Tower levels 2 to 5** after `BKE1` to `BKE4`: second storey, roof, two turrets, a third one higher than the roof.
- **Building sites**, stages 1 and 2 of the nine buildings. Wisps do the work. The Tree of Gold is grown, not built: no masonry.
- `write_stages.py` writes the prompts and the queue, `publish_stages.py` cuts and publishes, as review.

Known: the side views of White Tower stage 2 and level 5 have no steps, of level 3 hardly (stage 1 and the finished building show them).
Not done: 3D, building sites of the levels (made in Blender from the light models). No independent reviewer ran.

Approved by the owner on 2026-12-30 (chat): "todos aprovados pode dar sequencia". Only the Wisp and the Ancient Wisp are drawn again,
without the metal bands round them, in the task of the 3D models.
