# Giant of the Orcs (T674)

Files are in the Hub (`model/*`, `rig/body`, `animation/*`); nothing heavy is in git. The model of Tripo, the mended body and the blend of the clips: `~/Projects/warlords-media/orcs/t674/`. Axes of the models: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| body | Tripo HD v3.5 (multiview, 2K, PBR, delight), one run, task `01a2c71d-b2f4-7ad6-ba65-86922ab50ba9`; mended by `light/mend_body.py` | 5,365 |
| mace | solid in Blender, no credits | 440 |

```
npx @gltf-transform/cli copy <tripo raw>.glb dec.glb
blender -b --factory-startup --python-exit-code 1 -P light/mend_body.py -- dec.glb m
python3 -I ../../barbarians/units/tune.py m/body-mended.glb m/body-high.glb metal=128 skin=155 bronze=150,106,38 tint=.93,.95,.92
blender -b --factory-startup --python-exit-code 1 -P ../../dwarves/hero-bodies/make_light.py -- m/body-shape.glb <out> body 5130 from=.79 blue=1F3260 \
  bake=m/body-high.glb add=m/horns-light.glb head=3.2 band=.331:.397 flat=.060:.108:.195:.243 skin=.085:.215:.330
blender -b --factory-startup -P ../../minotaurs/units/make_solids.py -- mace <views/mace> <out>
```

Rig and clips, with the kit of the Humans (`KIT_UNITS=<repository>/art/models/orcs`): `join.py`, `rig.py`, `make_clips.py`, `export.py`,
`verify.py -- giant ...`, from `art/models/humans/kit`. His measures are in `rig/unit.py`, his keys in `animation/keys.py`; he holds the mace
in the left hand, so the captured blow is mirrored (`Mocap(..., mirror=True)`). In the game he is 2.05 times as large (`unreal/units/giant.json`).

## Open: the hands and the back of the shoulder plates

The reviewer refused `model/body` v003 and `model/light` v003:

- Each hand has six digits. Tripo put a splayed one on the side of the little finger; the thumb is on the other side. Take it off and close
  the palm in `mend_body.py`, about y 0.44 off the middle.
- The back edge of each shoulder plate still has a thin hooked thorn and a lump by the buckle of the strap.
- Small: torn gold at the foot of the front horn of the left plate, a dark triangle under each side of the jaw, skin-coloured patches in the hair beside
  the straps, pointed fingertips.

After the repair run the whole recipe again: join, rig and clips need no other change.
