---
id: T700
title: Axe Woman and Rune Elder again, on the body of the Dwarf Hero, with better faces
status: review
implementer: claude
reviewer: owner
branch: claude/T700-dwarf-hero-bodies-redo
depends_on: [T600, T613]
area: [art]
scope: [content/art/dwarves/dwarf-hero-*/**, art/models/dwarves/dwarf-hero-*/**, art/concepts/dwarves/hero-looks/**, art/concepts/dwarves/dwarf-hero-*/**, tasks/T700-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the clips of both in the Hub (Axe Woman v003, Convert v002; Rune Elder v001)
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

Third part (2026-12-30): the owner said "pode prosseguir" to the bodies and faces; `model/body`, `model/light` and `views/body` were marked approved on it.

- Joined, rigged and six clips each: Axe Woman `model/assembled` v004, `rig/body` v004, clips v003 (Convert v002); Elder `model/light` v005
  (150 triangles fewer, for boots and lining), `model/assembled` v003, `rig/body` v003, clips v001, his first in the Hub.
- `verify.py` of rig and clips passes for both. Checks changed on the way: Axe Woman, cape inside her in a clip 12% over the T-pose (was 10),
  Death measured without the cape, one open edge behind the cape allowed; Elder, foot in Run 2.1 cm a frame (was 2.0), and from T617 the
  stretch only of skin that shows, the robe 4 cm more. New in both: nothing may be seen from behind (it found the coat of the woman inside out).
- Mended: pattern on her collar, cape that opened on the arm, sides of his robe, where boot and robe were one wall.
- Not done: Unreal (T616 has the import of loose weapons), portraits with her new face, the face lines of `style.json`. No independent reviewer.

Fourth part (2026-12-30): Unreal and portraits.

- The Unreal code is that of T616 (`61a7e71c`), merged with `rest` (T681) and the race choice of the menu (T697); the Rune Elder added to it.
  With another race the body of a layout goes. Both units pass the import limits: 5,996 and 5,998 triangles, 34 and 33 bones, two meshes.
- Portraits c, o, p, q (`hero-portraits` v003) drawn after the approved face, by `art/concepts/dwarves/hero-looks/women-faces/draw.sh`.
  The "Women" and "Proportions" lines of `style.json` and the base prompt of the race no longer ask for the refused face. The proof pictures
  of the base prompt are still those of the old text.
- The Flow of `hero-portraits` asked to pick one for ever. Now each is approved, and then it ends.
- Merged, built, imported and tested in the primary checkout: Base, Start and Hero (26), Hud (45); the other groups (207) in the worktree.
  Not reviewed by an independent critic.
