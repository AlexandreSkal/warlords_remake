# Giant of the Orcs (T674)

Files are in the Hub (`model/*`, `rig/body`, `animation/*`); nothing heavy is in git. Axes of the models: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| body | Tripo HD v3.5 (multiview, 2K, PBR, delight), one run, task `01a2c71d-b2f4-7ad6-ba65-86922ab50ba9` | 5,380 |
| mace | solid in Blender, no credits | 440 |

```
npx @gltf-transform/cli copy <tripo raw>.glb dec.glb
python3 -I ../../barbarians/units/tune.py dec.glb tuned.glb metal=128 skin=155 bronze=150,106,38 tint=.93,.95,.92
blender -b --factory-startup -P light/mend_spikes.py -- tuned.glb body-high.glb
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- body-high.glb <out> body 5380 from=.79 blue=1F3260
blender -b --factory-startup -P ../../minotaurs/units/make_solids.py -- mace <views/mace> <out>
```
