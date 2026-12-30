# Troll of the Orcs (T679)

A thrower as in WBC2 (`AOMX`): the boulder is in his LEFT hand, and the one he holds is the one that flies. Files in the Hub, editable ones in
`~/Projects/warlords-media/orcs/t679/`. Light pieces: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| body | Tripo HD v3.5, one run, `01a2c76a-958f-77f6-8eeb-b552a2988295`, 316,548 triangles, then `long_arms.py` | 5,690 |
| boulder | `make_boulder.py` from the ball of the Catapult and the two approved views, no credits | 256 |

```
blender -b --factory-startup -P light/long_arms.py -- <tripo raw>.glb body-high.glb          # arms 1.66 times as long: the T-pose drawing shortens them
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- body-high.glb <out> body 5690 from=.79 head=1.0 hands=.390:1.5 more=0,.215,.12,1.7 blue=32426E
blender -b --factory-startup -P light/mend_paint.py -- body-high.glb <out>/body-light.glb <light>/body-light.glb
```

- The bake throws ivory on the face behind the tusks and blue on the thighs. `mend_paint.py` paints those texels again from the nearest point of the high
  model, and then the margin round every patch of the picture: the margin alone still showed as a pale line at the seams.

## Rig and clips

The kit of the Humans with `KIT_UNITS=art/models/orcs`: `join.py`, `rig.py`, `make_clips.py`, `export.py`, `verify.py`; measures in `rig/unit.py`, keys in
`animation/`. Built 1.90 m, drawn at `size` 1.53 (2.9 m).

- Neck and head are found by depth: his head hangs before the chest, lower than his back. `throat` and `crest` melt the weights there.
- `swing` moves band and loose sheets by place alone; `under` gives the skin at the hem the same weights and goes over to the thigh 16 cm lower, or skin and cloth tear apart in a lunge.
- `turn` turns the boulder so that the pinch of its texture lies in the palm; `round` tells `verify.py` that it points nowhere.
- Attack: the boulder leaves on frame 23 of 56, 2.04 m before him and 1.94 m over the ground in the game (`leaves` in `content/mechanics/missile-flight.json`);
  the hand is empty from 24 to 35, then he picks up the next one. Death: it leaves his fingers from frame 4 and lies still from 29.
- Clips with another motion: `contact` in `content/mechanics/attack-rate.json` and `leaves` must follow, `Troll.Blow` checks them.

## Effect

`vfx/moments.py`, `vfx/scene.py` and `vfx/sheet.py` make the two concept pictures. In the game `Game/Effects/WarBoulders.*` flies it, for those named in
`boulders.shooters` of `content/effects/settings.json` (cm across); `unreal/scripts/blender/make_boulder.py` writes its mesh and picture into `content/effects/`.
