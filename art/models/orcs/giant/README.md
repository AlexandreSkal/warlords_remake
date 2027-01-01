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
  bake=m/body-high.glb add=m/horns-light.glb head=3.2 hands=1.7 band=.331:.397 flat=.060:.108:.195:.243 skin=.085:.215:.330
blender -b --factory-startup -P ../../minotaurs/units/make_solids.py -- mace <views/mace> <out>
```

Rig and clips, with the kit of the Humans (`KIT_UNITS=<repository>/art/models/orcs`): `join.py`, `rig.py`, `make_clips.py`, `export.py`,
`verify.py -- giant ...`, from `art/models/humans/kit`. His measures are in `rig/unit.py`, his keys in `animation/keys.py`; he holds the mace
in the left hand, so the captured blow is mirrored (`Mocap(..., mirror=True)`). In the game he is 2.05 times as large (`unreal/units/giant.json`).

## Mended after the last review

`mend_body.py` draws the sixth finger of each hand into the edge of the palm (Tripo put it beside the little finger) and presses the thorn and the
lump on the back edge of each shoulder plate down to the clean profile beside them. `hands=1.7` keeps the closed palm smooth in the light model.
After any change of the body run the whole recipe again: join, rig and clips need no other change.

Small things left: torn gold at the foot of the front horn of the left plate, a dark triangle under each side of the jaw, skin-coloured patches in
the hair beside the straps, pointed fingertips.

## Movements made again (T727)

Owner, 2027-01-01: fluid and heavy, not after WBC2. Walk and Attack are new, the others follow once these are approved. To see them:
`/production/art/orcs/giant/motion` in the Hub.

- Attack: a captured swing of a bat. `trace` takes the left hand along the captured way, `left` puts the right one on the shaft, and the new words
  `easy`, `slip` and `clear` of `kit/make_clips.py` keep the wrists straight, the shaft long and the arms off his belly. 52 frames that play in 1.1 s.
- Walk: captured big steps, with the sway of trunk and hips added by `over`. It fits his speed in the match by itself (462 of 465 cm/s).
- Known: the end of the shaft touches his belly between his hands (`cross` in `LIMITS`), and the left plate creases when he winds up.
- Blend of the clips and the joined model: `~/Projects/warlords-media/orcs/t727/`.
