# The other bodies of the Dwarf hero (T599, bodies again in T600)

Axe Woman (`dwarves/dwarf-hero-axe-woman`) and Rune Elder (`dwarves/dwarf-hero-rune-elder`). Files are in the Hub; nothing heavy is in git.

| Piece | High, Tripo HD v3.5 task | Light |
|---|---|---|
| Axe Woman, body | `01a2be6b-46e8-7def-823b-a572d73099e5`, multiview | 5,049 triangles, 2048 px |
| Her axe | `01a2be4c-2261-764e-a213-0d5cf7bf16fb`, one picture | 440, 1024 px |
| Rune Elder, body | `01a2be6b-51f3-754b-8fdc-dc74106b2645`, multiview | 5,050, 2048 px |
| His rod | `01a2be4c-283f-7964-83a9-525bf068b096`, one picture | 438, 1024 px |
| Standard | that of the Dwarf Hero, `model/standard` and `model/light` | 492 |

```
npx @gltf-transform/cli copy <tripo raw>.glb <high dir>/<piece>-high.glb
blender -b --factory-startup -P make_light.py -- <high dir>/body-high.glb <out dir> body 5050 [.65 .60:.77 for the Elder]
blender -b --factory-startup -P make_light.py -- <high dir>/weapon-high.glb <out dir> weapon 440
blender -b --factory-startup -P ../dwarf-infantry/light/verify.py -- <out dir> body weapon standard
blender -b --factory-startup -P ../dwarf-hero/high/show.py -- <glb> <out prefix> +X [name:side:up:zoom ...]
```

- Axes: front +X, longest side 1. To game size: 1.50 m high; weapon 0.80 m long, lying along Y with its head at -Y.
- **The weapon is never joined with the body** (owner, 2026-12-28): a mesh of its own on `weapon_r`, so that it can change.
- For the rig: her half cape and the skirt of his robe need bones or careful weights when they walk; braids lie on the chest;
  his wide sleeves hang under the forearms. The circlet is part of his head.
- Bodies are `v002` in the Hub, five heads tall. `v001` was refused: it looked human. The weapons are still `v001`.
- The Rune Elder is joined and rigged (T604): `../dwarf-hero-rune-elder/rig/`. Since T613 his body is `v003`, with the proportions of
  the Dwarf Hero: run `../dwarf-hero-rune-elder/high/hero_shape.py` on the high `v002` first, then 4,690 triangles.
- Known: a faint worn patch low on the blue panel of the Elder; gone in the joined model.
- **New bodies since T700** (owner: the old ones were squat and ugly): Axe Woman `v003`, task `01a2c8f7-c643-7abb-92aa-60788fb59205`, 4,700 triangles; Elder
  `v004`, `01a2c8f7-d17e-719f-917b-927ca69641de`, 4,690 with `.65 .60:.77`, without `hero_shape.py`. The table above is of the old ones; the rigs too.
