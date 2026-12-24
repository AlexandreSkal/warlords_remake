# Dwarf Crossbow, light model (T203)

Art step 6, made from the high detail models (`model/body`, `helmet`, `quiver`,
`crossbow` v001). Files are in the Hub as `model/light`; nothing heavy is in
git. Axes: front +X, up +Z. `bake.py` and `verify.py` of the Dwarf Infantry
(`../../dwarf-infantry/light/`) are reused.

| Piece | Triangles | How |
|---|---|---|
| Body | 4,699 | `make_light_body.py`: high model closed with voxels and reduced, baked at 2048 px |
| Hat | 462 | `make_light_gear.py`: rays along 21 directions, open inside, tear cut into the brim |
| Quiver | 370 | same: ten-sided, twelve bolts, feathers drawn from `views/quiver` |
| Crossbow | 324 | same: stock, bow, string, stirrup, nut and trigger from slices |
| **Total** | **5,855** | limit 6,000 |

```
blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]
blender -b -P make_light_gear.py -- <helmet|quiver|crossbow> <high.glb> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../dwarf-infantry/light/verify.py -- <out dir> body helmet quiver crossbow
```

- The body does not come from Tripo Smart Low Poly: that one had 307 open edges,
  5,492 triangles and slipped textures. Reducing the high model costs no credits,
  leaves no holes and keeps more triangles on the head (`HEAD`, `HANDS`, `LEGS`).
- The mesh is mostly triangles, not quads. Look at elbows and knees when it is
  first bent in step 7.
- Colours are pulled to the approved pictures: hat less blue, wool lighter.
- In the set the crossbow stands beside him and the quiver and hat are only
  placed. Sizes of the body height: hat 0.36 wide, quiver 0.44, crossbow 0.46.
  Step 7 settles them, cuts the head inside the hat, joins and rigs.
