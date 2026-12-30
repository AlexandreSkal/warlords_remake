---
id: T700
title: Axe Woman and Rune Elder again, on the body of the Dwarf Hero, with better faces
status: review
implementer: claude
reviewer: owner
branch: claude/T700-dwarf-hero-bodies-redo
depends_on: [T600, T613]
area: [art]
scope: [content/art/dwarves/dwarf-hero-*/**, art/concepts/dwarves/hero-looks/**, art/concepts/dwarves/dwarf-hero-*/**, tasks/T700-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the new 3D of both (model/body and model/light: Axe Woman v003, Rune Elder v004)
---

## Goal

Owner (chat, 2026-12-30): the two new heroes have proportions very different from the present hero and are ugly; do them again with the
right proportions, and the face of the woman is very ugly too.

## Requirements

1. Proportions of `dwarves/dwarf-hero`: head, shoulders, belt, knees, height against arm span.
2. A good-looking face for the woman, still a dwarf. Clothes and weapons as in `concept/character` v001.
3. After the choice: four sides, high and light model, joining, rig and clips again. The weapons stay.

## Implementer report

- Cause: the T-pose of T600 followed "five heads tall" and a FACE text that asked for a head as wide as high, a low brow and a broken nose.
- `views/draw_hero.sh` draws the front from the T-pose of the Dwarf Hero and the approved concept; faces in `views/faces-hero.tsv`.
- Height against arm span: hero 0.896; new ones 0.894 to 0.902.
- To mend in the four sides: the collar of the woman has a small woven pattern, which the style forbids.
- `FACE` in both `parts.txt` and the "Women" line of `style.json` still describe the refused face: change them to the chosen one.
- The clips of T616 and T617 were made on the old bodies; the code of T616 for Unreal can be used again. No independent reviewer ran.

Second part (2026-12-30): the owner asked for the 3D with the new concepts ("pode usar os novos concepts mas corrige os 3d"). The agent took
`concept/body` v003 of both, its own suggestion, and marked them approved on that sentence.

- Four sides, front and back agree 94.7 % (Axe Woman) and 94.5 % (Elder); the right side of the Elder is his left one mirrored.
- One Tripo HD v3.5 run each through the MCP, about 90 credits by the table: `01a2c8f7-c643-7abb-92aa-60788fb59205` (Axe Woman),
  `01a2c8f7-d17e-719f-917b-927ca69641de` (Elder).
- Light bodies with the commands of `hero-bodies/README.md`: 4,700 triangles, and 4,690 with `.65 .60:.77`. Weapons and standard are the old ones.
- `model/assembled`, `rig/body` and the clips in the Hub are still of the old bodies. Next: `join.py` and `rig.py` of both measured again
  (`small_head()` and `hero_shape.py` are not needed any more), clips, Unreal. T616 has the import of loose weapons, T617 the bones of the robe.
- Known: the small pattern on her collar is still there; a small notch at the mouth of his sleeves in the light model.
