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

# Joined model and skeleton (T168)

Art step 7, tier 1: one mesh, one material, one 2048 px texture set, 5,784
triangles, 23 bones. In the Hub as `model/assembled` and `rig/body`.

```
blender -b -P repair_body.py -- <body-light.blend> <high body.glb> <out dir>
blender -b -P assemble.py -- <dir with body-closed.blend and *-light.glb> <out dir>
blender -b dwarf-infantry-t1.blend -P export_assembled.py -- <out.glb>
blender -b dwarf-infantry-t1.blend --python-exit-code 1 -P verify_rig.py
```

- Metres, facing -Y, T-pose. The skeleton is `art/pipeline/skeletons/humanoid.json`,
  built by `art/pipeline/tools/humanoid_rig.py`; change it only together with
  every unit that uses it.
- `repair_body.py` closes the holes Tripo leaves in a light mesh. Look for them
  (`verify_rig.py` counts open rims) before showing a light model.
- The hat sits 12 degrees back; the head is cut just inside its brim and nothing
  below moves, so the eyes keep their shape.
- `assemble.py ... bare` leaves the hat out and keeps the whole head with its hair
  (T192, a test the owner asked for): 5,444 triangles, all clips pass.
- No finger bones: `assemble.py` closes both hands in the mesh.
- Gear is rigid: hat on `head`, axe on `hand_r`, shield on `lowerarm_l`.
- The shield lies across the left forearm: it is upright only while that
  forearm is horizontal. Old clips need new left arm keys.
- `poses.py` has the ready stance and the poses the check bends the model into.
