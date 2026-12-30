# Barbarian units, high detail and light (T635)

Files are in the Hub (`model/*` v001); nothing heavy is in git. Editable light files: `~/Projects/warlords-media/barbarians/t635/light/`.
Axes: front +X, up +Z, each piece with its longest side 1. Every Tripo piece is one run of HD v3.5 (multiview, 2K, PBR, delight), all used.

| Unit | Piece | High: Tripo task, triangles | Light |
|---|---|---|---|
| Reaver | body | `01a2c46c-a0eb-7e08-8ff3-b7a29eeed608`, 986,784 | 4,850 |
| | axe | `01a2c46e-5cf0-784d-a169-2130609c2971`, 337,688 | 1,050 |
| Thrall | body | `01a2c46c-ad19-76a2-9289-13b45db04cfc`, 984,888 | 5,850 |
| Rider | body | `01a2c46c-b928-7486-be9b-0d4e910f67fc`, 994,712 | 2,849 |
| | horse | `01a2c46c-c526-702a-aa15-9da77ca20b50`, 994,474 | 2,850 |
| | spear | `make_spear.py`, 17,348 | 140 |
| War Dog | body | `01a2c46e-50f7-7395-8fbe-53d737de266b`, 997,418 | 5,848 |
| Titan | body | `01a2c46e-2d96-707f-ab07-63e50739a61f`, 991,398 | 2,350 |
| | horse | `01a2c46e-31bc-7cd8-b516-4da89c234d6e`, 997,230 | 2,349 |
| | wing (left; the right one is its mirror) | `01a2c46e-36fc-7572-9d06-f83155cd6594`, 571,098 | 520 each |
| | spear | `make_spear.py`, 17,348 | 148 |

```
npx @gltf-transform/cli copy <tripo raw>.glb <piece>-high.glb
python3 -I tune.py <raw body>.glb <body-high>.glb [bronze=152,102,52]      # the four men; bronze for the Titan only
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- <high>.glb <out dir> body <triangles> from=.79 blue=<colour> [unwrap=40]
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- <high>.glb <out dir> weapon <triangles>    # axe, wing
blender -b --factory-startup -P ../barbarian/light/make_spear.py -- <views/spear> <out dir> .135,.148,.165,.222       # Rider
blender -b --factory-startup -P ../barbarian/light/make_spear.py -- <views/spear> <out dir> .198,.262,.272,.329 neck  # Titan
```

- `from=.79` turns off the smoothing of clothes: with it the thin cloths of these units sank and the skin came through.
- `blue`: Reaver 32507E, Thrall 30507C, War Dog 304F8A, horse of the Titan 34558B, the others 3F6396. The script paints them
  lighter than the number says.
- `unwrap`: 40 for the horse of the Rider, 45 for the body of the Titan. With the usual 60 the reins and the chest shared texels:
  gaps in the reins, brown dashes on the chest.
- The reins of the Rider's horse hang free and are part of its mesh; the rig has to move them with head and neck.
- For the rig: 100 to 150 triangles are left in each unit, except the Titan (all pieces with two wings: 5,887), to join and to close the hands.
