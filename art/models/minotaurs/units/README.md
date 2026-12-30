# Minotaur units, high detail and light (T655)

Files are in the Hub (`model/*`); nothing heavy is in git. Editable light files: `~/Projects/warlords-media/minotaurs/t655/light/`.
Axes: front +X, up +Z, each piece with its longest side 1. Tripo pieces are one run each of HD v3.5 (multiview, 2K, PBR, delight).

| Unit | Piece | High: Tripo task | Light |
|---|---|---|---|
| Minotaur | body | `01a2c4bd-5b39-7058-b58a-4d6f69b05f38` | 5,219 |
| | flail | `make_solids.py` | 636 |
| King | body | `01a2c4bd-774c-746e-adea-23f99a5a73b5` | 5,149 |
| | axe | `01a2c4c3-28db-7290-9712-67b4c59a5954` | 700 |
| Hero | body | `01a2c4bd-826b-7bdd-90ce-9fdff2c4cc3d` | 4,649 |
| | axe | `01a2c4c4-d5b1-798f-9919-7afdbc4d814d` | 480 |
| | standard | `01a2c4c4-e8ff-7012-a36d-87d29be37609`, then `mend.py pole` | 740 |
| Shaman | body | `01a2c4bd-8e1a-75a8-9c85-938a68e6c0d9` | 5,048 |
| | staff | `01a2c4c4-df47-7b20-99ac-16154bb903fc` | 800 |
| Basilisk | body | `01a2c4c3-085a-74a1-9348-d239f9d98d87` | 5,848 |
| Titan | body (skull, crown, wagon) | `01a2c4c3-13ed-7b10-b9d9-a25f3753ede2`, then `mend.py horn` | 2,680 |
| | bearer, used twice | `01a2c4c3-1f99-75e0-9831-1d0230672cb5` | 1,120 each |
| | wheel, used four times | `make_solids.py` | 192 each |

```
npx @gltf-transform/cli copy <tripo raw>.glb <dec>.glb
blender -b --factory-startup -P mend.py -- <horn|pole> <dec>.glb <mended>.glb                    # Titan, standard
python3 -I ../../barbarians/units/tune.py <dec>.glb <piece>-high.glb [options below]
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- <high>.glb <out dir> body <triangles> from=.79 [blue=<colour>]
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- <high>.glb <out dir> weapon <triangles>   # gear; Titan body with size=2048
blender -b --factory-startup -P make_solids.py -- <flail|wheel> <views of the piece> <out dir>   # high and light
blender -b -P show.py -- <out.png> 700 0,40,90,180 1 <glb>...                                   # sheets of the Hub
```

- `tune.py`: Minotaur `tint=1.04,1.07,1.08`, King `tint=1.08,1.18,1.24`, Hero `tint=1.07,1.13,1.15`, Shaman `tint=1.15,1.14,1.10`, bearer
  `tint=.86,.88,.92`, standard `metal=150 skin=170 bronze=150,98,58 orange=.68 tint=1.12,1.10,1.12`; the others none.
- `blue`: Minotaur 26365E, King 26406A, Hero 3E5578, Shaman 2A3D6C, Basilisk 2E4A80. The script paints lighter than the number says.
- A thin pole comes out badly at full length: only the head of the standard went to Tripo, cropped from its views at 1.8 times the scale.
- The Titan of the Orcs takes the lizard from here without the stripe; it is painted into the colour picture, so he needs that paint taken out.
- For the rig: 130 to 150 triangles are left in each unit; in the Titan 312, for the ropes.
