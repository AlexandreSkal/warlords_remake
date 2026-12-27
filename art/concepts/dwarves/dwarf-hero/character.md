# How VA02 was made (T567)

`concept/character@v001` (VA02), from option A (VA01). Each picture: `draw_character.sh <prompt> <work> <out> <references>`
(Codex), then `finish_character.py` for white, team blue and 2048 px. The battle is as drawn.

| Picture | Prompt | References, in order |
|---|---|---|
| `character-front.png` | `character-front-prompt.txt` | front of VA01's sheet, enlarged; `original.png`; `character-front.png` of the Dwarf Lord v002 |
| `character-back.png` | `character-back-prompt.txt` | the new front; back of VA01's sheet; `original-back.png`; finished with the gold of the front |
| `standard.png` | `character-standard-prompt.txt` | standard of VA01's sheet; `emblem.svg` as PNG; `original.png` |
| `war-hammer.png` | `character-hammer-prompt.txt` | hammer of VA01's sheet and of its battle; `original-weapon.png` |
| `in-game.png` | `character-battle-prompt.txt` | battle of VA01; the new front, standard and hammer |

The front has empty hands (step 2 of the standard), so what he carries has pictures of its own.

For the next steps:
- He is 1.50 m, the standard 2.3 m, its banner 1.0 m wide, the hammer 1.1 m long.
- Hammer: drawn, face to tip of the spike is 0.43 m (0.32 in the list), easier to read from the game camera. A second stone
  is on the other cheek.
- The emblem and the stars are on both faces of the banner; behind, the pole runs in front of the cloth and the
  yoke comes down onto it: see the back views of VA01's sheet.
- The front and back of the man are at one scale; standard and hammer each fill their own picture.
