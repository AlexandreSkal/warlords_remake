# How VA02 was made (T517)

Pictures drawn with `../aari/draw_character.sh <prompt> "landscape 16:9" <out> <references>`; `original*.png` from `make_original.py`.

| Picture | Prompts (`character-*-prompt.txt`) and scripts, in order |
|---|---|
| `character-front.png` | `front`; `set_proportions.py front`; `front-fix`; `flatten_body.py front`; `../aari/finish_character.py front` |
| `sheet.png` | `top`, `set_proportions.py top`, `top-fix`; `side`, `side-fix`, `flatten_body.py side`; `make_sheet.py` |
| `in-game.png` | `plate` (the battle of VA01 without bats); `place_bats.py guide`; `battle-fly`, `battle-strike` and their `-fix`; `place_bats.py paste` |
