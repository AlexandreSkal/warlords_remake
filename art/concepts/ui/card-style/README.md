# One style for all pictures on the cards (T580)

Test asked for by the owner (2026-12-27): units are pictures of 3D models, upgrades are paintings after WBC2, and side by side
they do not match. Four options, each on the pages of the Citadel and the Armory in a real match; the Hub shows them at
`/production/art/ui/card-pictures`. Nothing of it is in the game.

- `draw.sh <a|b|c|d> <name> <folder>` draws one card: `prompt.txt`, `style-<option>.txt` and the line of `cards.tsv`. Style b was
  begun with a first drawing of the Lord, `b-anchor.png`: any finished card of b does the same.
- `try.sh <now|a|b|c|d> <folder>` puts a set on the cards of a worktree, takes the pictures of the match and puts the old ones back.
- The drawings at full size are in `~/Projects/warlords-media/ui/card-style/`. The Titan of c is a render by `unit_picture.py`,
  turn 240, up 10.
- Option d (owner, 2026-12-27): units painted as the upgrades are, each in a place, and the place belongs to the class:
  `classes.tsv` has the place and main colour of all eight classes, `scenes.tsv` the spot of each unit. The second unit of a
  class is drawn after the first, whose card it gets as a reference.
