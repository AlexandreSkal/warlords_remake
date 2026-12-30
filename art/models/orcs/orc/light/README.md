# Orc, high detail and light (T668)

Files are in the Hub (`model/*` v001); nothing heavy is in git. Axes: front +X, up +Z, each piece with its longest side 1.

| Piece | High | Light |
|---|---|---|
| Body | Tripo HD v3.5 multiview, PBR 2K, delight, task `01a2c712-d93b-7090-b181-01451328408b`, 447,418 triangles; spike behind the cap taken away by `smooth_cap.py` | 5,440, 2048 px |
| Sword | `make_sword.py`, 7,464, from the outline of `views/sword`; no Tripo | 388, 1024 px |

- The approved T-pose has cloth on both wrists, the concept only on the right one. The pictures sent to Tripo had the left one painted
  over with the skin beside it, so the model is right; `views/body` in the Hub is unchanged.
- The Wolfrider starts from this high body, the Orc Hero can start from this sword (`make_sword.py` with his views).

```
npx @gltf-transform/cli copy raw.glb plain.glb
python3 -I ../../../barbarians/units/tune.py plain.glb tuned.glb
blender -b --factory-startup -P smooth_cap.py -- tuned.glb body-high.glb
blender -b --factory-startup -P ../../../dwarves/hero-bodies/make_light.py -- body-high.glb <out> body 5440 from=.79 blue=3F6396 tusks=.035,.378,.05,2.3
blender -b --factory-startup -P make_sword.py -- <views/sword> <out>
```

`tusks=` (new in `make_light.py`): more triangles in a ball round each tusk, and no paint of the tusk on the cheek behind it.
