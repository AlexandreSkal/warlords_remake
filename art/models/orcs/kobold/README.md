# Kobold (T673)

The hunched body of the Orcs, base of `green-hunched` in `content/art/shared-parts.json`. Nothing heavy is in git; the files are in the Hub.

## Models

- High: one Tripo run, HD v3.5, multiview from `views/body@v001`, 2K, PBR, delight, automatic size: task `01a2c718-4fee-7a5b-b315-d86bac5168ea`,
  186,926 triangles. `../../barbarians/units/tune.py` lowers the gloss of the skin.
- Light: 5,849 triangles. `make_light.py` got the option `face=`: the head of a hunched body is in front, not at the top, and gets its share of triangles there.

```
npx @gltf-transform/cli copy raw.glb decoded.glb
python3 -I art/models/barbarians/units/tune.py decoded.glb body-high.glb
blender -b --factory-startup -P art/models/orcs/kobold/light/mend_hands.py -- body-high.glb mended.glb
python3 -I art/models/orcs/kobold/light/long_arms.py mended.glb long-high.glb
blender -b --factory-startup -P art/models/dwarves/hero-bodies/make_light.py -- long-high.glb <out> body 5850 from=.79 face=.11 hands=.455:2 blue=283A62
blender -b --factory-startup --python-exit-code 1 -P art/models/orcs/kobold/light/gaps.py -- <out>/body-light.glb body-light.glb
```

- Tripo made five fingers and a thumb: `mend_hands.py` takes the finger beside the thumb off, v001 has it still. Count fingers before anything else.
- `long_arms.py`: in the T-pose drawing the arms are .70 m long, in the approved concept about 1.1 m (hands at the shins). Now .93 m, with his stoop enough.

- `gaps.py`: the skin between two knobs of the spine takes the colour of the skin beside them; it is what stretches when he stoops.
