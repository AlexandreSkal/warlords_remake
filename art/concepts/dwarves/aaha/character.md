# How VA02 was made (T520)

The image limit of Codex came after the first drawing, so the rest was composed from what was drawn.

| Picture | How |
|---|---|
| `character-wip/front-1.png` | Codex, `character-front-prompt.txt` + `character-common.txt`, with `../aari/draw_character.sh` |
| `character-front.png` | `build_front.py character-wip/front-1.png <out>`: body of that drawing; wings laid anew at a span of 1.6 heights, each feather cut from the drawing; two more fingers a hand, darker claws, no denim seams; left hand and leg mirrored |
| `in-game.png` | `resize_battle.py <VA01 in-game.png> <out>`: the same battle, harpies and shadow at 0.79 of their size, darker claws |

`character-wip/front-guide.png` (`set_proportions.py`) is the outline the wings follow. `character-front-fix-prompt.txt` and
`character-plate-prompt.txt` were never run with success; they serve if the owner wants the front drawn in one go.
Side and back are those of the sheet of VA01, with wings that are too narrow: the views must use the span of VA02.
