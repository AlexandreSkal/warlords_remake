# Body, wing and their sides (T521)

Codex ImageGen was at its limit, so the views are renders of one Blender solid that wears the approved
drawings of VA02. Sides match by construction, and the solid can be the high detail model of the next step.

```
python3 paint_parts.py <sheet.png> <character-front.png> side.png <painted>   # of concept/character v001
blender -b -P build_firebat.py -- <painted> <out> both                        # about half a minute; also saves the .blend
python3 check_views.py <out>
```

- Body: width from the view from above, height and belly from the side; the fur, face and ears are the drawings.
  The back is repainted: blue spindle, red, one black stripe on each side.
- Wing: the right one (right half of the view from above); the left is its mirror. Heights from the strict front.
- Where the drawings of VA02 disagree: the black stripe follows the view from above (the side draws it lower);
  the ears are between the long ones of the front and the short ones of the side, 28 above the back of 267.
- Guesses: underside of the wing and belly (never drawn), the low bulge at the shoulder.
