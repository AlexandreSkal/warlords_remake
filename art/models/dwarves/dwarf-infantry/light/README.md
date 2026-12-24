# Dwarf Infantry, light model (T165)

Art step 6: the game mesh of the new dwarf, made from the high detail models
(`model/body` v005, `helmet` v002, `axe` v002, `shield` v002). Files are in the
Hub as `model/light`; nothing heavy is in git. Axes: front +X, up +Z.

| Piece | Triangles | How |
|---|---|---|
| Body | 4,830 | Tripo Smart Low Poly P2, 2,000 quads asked, baked; `prepare_body.py` |
| Hat | 482 | `make_light_gear.py`: rings measured on the high model, open inside |
| Shield | 348 | same: curved slab, strap and grip hollow |
| Axe | 280 | same: eight-sided haft, blade patch between its outlines |
| **Total** | **5,940** | limit 6,000 |

```
blender -b -P make_light_gear.py -- <hat|axe|shield> <high.glb> <out dir>
blender -b -P prepare_body.py -- <body-light-p2.fbx> <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P verify.py -- <out dir>
```

- `bake.py` bakes colour, normal, roughness and metal from the high model.
  Tripo gives dark flat areas (the anvil) almost no roughness, which makes
  them mirrors: roughness is kept at 0.45 or more.
- The hat colour is corrected to the approved concept while baking.
- The high shield has no paint behind the strap; planks are copied there.
- Sizes in the set (axe 0.45 and shield 0.62 of the body height) are read from
  `concept/option-e1` v002. Step 7 settles them, joins the pieces and puts
  everything in one texture.
