# Orc, high detail and light (T668)

Files are in the Hub (`model/body` v003 and `model/sword` v002 approved by the reviewer; `model/light` refused three times, see below); nothing heavy is in git. Axes: front +X, up +Z, each piece with its longest side 1.

| Piece | High | Light |
|---|---|---|
| Body | Tripo HD v3.5 multiview, PBR 2K, delight, task `01a2c712-d93b-7090-b181-01451328408b`, 447,418 triangles; spike behind the cap taken away by `smooth_cap.py`, eyes, tips and stains by `touch_up.py` | 5,438 with the tusks, 2048 px |
| Sword | `make_sword.py`, 7,464, from the outline of `views/sword`; no Tripo | 388, 1024 px |

- The approved T-pose has cloth on both wrists, the concept only on the right one. The pictures sent to Tripo had the left one painted
  over with the skin beside it, so the model is right; `views/body` in the Hub is unchanged.
- The Wolfrider starts from this high body, the Orc Hero can start from this sword (`make_sword.py` with his views).

```
npx @gltf-transform/cli copy raw.glb plain.glb
python3 -I ../../../barbarians/units/tune.py plain.glb tuned.glb
blender -b --factory-startup -P smooth_cap.py -- tuned.glb body-high.glb
blender -b --factory-startup -P touch_up.py -- body-high.glb body-high2.glb                 # model/body
blender -b --factory-startup -P tusks.py -- out body-high2.glb bare.glb tusks.json
blender -b --factory-startup -P ../../../dwarves/hero-bodies/make_light.py -- bare.glb <out> body 5370 from=.79 blue=3F6396 near=.8 more=0,.405,.085,1.75 more=.024,.419,.020,1.35 more=.088,.355,.045,1.35
blender -b --factory-startup -P touch_up.py -- <out>/body-light.glb eyes.glb eyes bare.glb
blender -b --factory-startup -P tusks.py -- in eyes.glb body-light.glb tusks.json              # model/light
blender -b --factory-startup -P make_sword.py -- <views/sword> <out>
```

- Another number than 5370 folds the head another way: look at the hem of the hood and the ears again.
- The tusks are taken off before the head is reduced and come back as cones: reduced with it they broke into splinters.

## The light model is not approved

v001 failed for eyes, nose and guard, v002 for the hem of the hood, v003 for two places on the right side:

- A grey-brown band on the skin beside the right wrist cloth. The cause is known: v003 was baked from a high model whose first
  repair of the cloth had greyed the skin; `model/body` v003 was mended after that bake. Run the commands above again from `model/body`.
- Green shards on the cap behind the right ear and a grey sliver on its edge; `touch_up.py ... eyes` paints this area from outside.

Remarks: a dark crease over the wrist cloth, a pale shine in his left eye, yellow threads in the folds of the cloth of the high model.
Look at both wrists all round, both ears from behind and the hem of the hood before the next review.
