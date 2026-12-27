# Body, wing and their sides (T526)

Codex ImageGen was at its limit until 19:49 of 2026-12-27, so nothing was drawn anew. She has no gear: the pieces are the
body in T-pose without wings, and one wing (the right one; the left is its mirror).

```
P="uv run --with numpy,pillow,scipy python3"
$P compose_front.py ../character-wip/front-1.png front.png          # front of VA02: wings off, arms unrolled to horizontal
$P finish_body.py front.png <sheet.png of concept/option-a v001> <out>/body
$P make_wing.py ../character-wip/front-1.png <out>/wing
$P check_views.py <out> <character-front.png of concept/character v001>
$P together.py <out> with-wings.png
```

- Front: every pixel is of the drawing of VA02.
- Side and back: Tripo multiview pictures (no credits) of that front, kept in `wip/`: `tripo-back.jpg` (task
  01a2b803-f746-75b7-9cf5-3da8e1689489, T-pose), `tripo-left.jpg` (task 01a2b806-64a4-7bb5-8d62-3687b3b0b760,
  `compose_front.py ... no-arms`; with arms the hand hid the face).
- Corrected by `finish_body.py`: long dark hair back to the round mop; back bare between the straps, skin of the sheet of VA01;
  hind toe on each foot; far leg off the side view; the hand from its tip computed; heights drawn to those of the front.
- Wing: laid from the feathers of VA02 as in `build_front.py`. Thickness, curve and both edges are ours.
- `body-front-prompt.txt` + `body-common.txt`: to have the front drawn in one go when ImageGen is back. Not run with success.
