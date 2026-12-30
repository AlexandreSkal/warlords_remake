# Hero of the Orcs (WBC2 `AOHX`, T702)

Body from one Tripo run (HD v3.5, multiview from `views/body@v001`, task `01a2c8f5-07c6-70f9-8a44-e6a5059ddbc2`); standard and sword are solids made by script.
Rig, clips and checks: `art/models/humans/kit` with `KIT_UNITS=art/models/orcs`. The heavy sources are in `~/Projects/warlords-media/art/orcs/orc-hero/work/`.

```
python3 -I art/models/barbarians/units/tune.py decoded.glb body-high.glb metal=128 skin=155
blender -b --factory-startup -P art/models/orcs/orc-hero/light/mend_body.py -- body-high.glb mended.glb
blender -b --factory-startup -P art/models/orcs/orc-hero/light/make_standard.py -- content/art/orcs/orc-hero/views/standard/v001 <out>
blender -b --factory-startup -P art/models/orcs/orc/light/make_sword.py -- <views/sword mirrored left to right> <out> axis=1093 guard=.196,.236
blender -b --factory-startup -P art/models/dwarves/hero-bodies/make_light.py -- mended.glb <out> body 4940 from=.79 blue=keep near=.8 more=0,.36,.08,1.7 hands=1.6
```

- Tripo gave each hand a sixth finger: `mend_body.py` draws it in and closes the skin over it. Count fingers before anything else.
- His sword is drawn looking the other way than that of the Orc: mirror both views before `make_sword.py`.
- 5,989 triangles in all, limit 6,000. A new piece needs triangles from the body.
- Attack: the wrist that bends too far may be the left one, with the standard; the check does not say which.
- `bed` in Death: metres of stiff armour between his trunk and the ground.
