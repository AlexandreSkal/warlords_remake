# Barbarian, high detail and light (T634)

Files are in the Hub (`model/*` v001); nothing heavy is in git. Axes: front +X, up +Z, each piece with its longest side 1.

| Piece | High | Light |
|---|---|---|
| Body | Tripo HD v3.5 multiview, PBR 2K, delight, `01a2c452-15f8-7e34-9891-cb5c1cc1fcac`, 993,572 triangles | 4,650, 2048 px |
| Shield | the same, `01a2c452-2f4d-7ed5-8339-28aabedac179`, 882,548; bone put right by `ivory.py` | 1,130, 1024 px |
| Spear | `make_spear.py`, 17,348. Tripo (`01a2c452-41c5-7de0-bb47-23b4f22b8ea8`) grew roots along the shaft: not used | 140, 1024 px |

Together 5,920 of 6,000 triangles. Three Tripo runs, about 45 credits each by the reference table (30 + 10 for 2K + 5 for PBR).

```
npx @gltf-transform/cli copy <tripo raw>.glb <high dir>/<piece>-high.glb
blender -b --factory-startup -P ivory.py -- <raw shield-high.glb> <high dir>/shield-high.glb 0.840,0.699,0.570
blender -b --factory-startup -P make_spear.py -- content/art/barbarians/barbarian/views/spear/v001 <out dir>
blender -b --factory-startup -P ../../../dwarves/hero-bodies/make_light.py -- <high dir>/body-high.glb <out dir> body 4650 blue=3F6396
blender -b --factory-startup -P ../../../dwarves/hero-bodies/make_light.py -- <high dir>/shield-high.glb <out dir> shield 1130
blender -b -P ../../../dwarves/dwarf-infantry/light/verify.py -- <out dir> body shield spear
```

- For the rig: 80 triangles are left to close the hands. The loincloth hangs free in front and behind and needs weights of both
  thighs; the hair lies on the shoulders; the fur of the boots starts just under the knee.
