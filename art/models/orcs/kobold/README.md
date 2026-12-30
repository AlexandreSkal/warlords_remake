# Kobold (T673)

The hunched body of the Orcs, base of `green-hunched` in `content/art/shared-parts.json`. Nothing heavy is in git; the files are in the Hub.

## Models

- High: one Tripo run, HD v3.5, multiview from `views/body@v001`, 2K, PBR, delight, automatic size: task `01a2c718-4fee-7a5b-b315-d86bac5168ea`,
  186,926 triangles. `../../barbarians/units/tune.py` lowers the gloss of the skin.
- Light: 5,849 triangles. `make_light.py` got the option `face=`: the head of a hunched body is in front, not at the top, and gets its share of triangles there.

```
npx @gltf-transform/cli copy raw.glb decoded.glb
python3 -I art/models/barbarians/units/tune.py decoded.glb body-high.glb
blender -b --factory-startup -P art/models/dwarves/hero-bodies/make_light.py -- body-high.glb <out> body 5850 from=.79 face=.11 blue=2C4070
```
