# High Elf units, high detail and light (T694)

Files are in the Hub (`model/*` v001, `/production/art?race=high-elves`); nothing heavy is in git. Editable light files, raw runs and review sheets:
`~/Projects/warlords-media/high-elves/t694/`. Axes: front +X, up +Z, each piece with its longest side 1; wings are the left one.
Every Tripo piece is one run of HD v3.5 (multiview, 2K, PBR, delight; saddle and bow of the Moonguard from one view): 28 runs, 1,260 credits.

| Unit | Piece | High: Tripo task or script, triangles | Light |
|---|---|---|---|
| longbow | body | `bb96eb19-10b3-427b-a2b1-daeca37b6a6e`, 1,468,616 | 4,900 |
|  | bow | `70d8d39e-adc5-4d59-bd5e-867e016529d2`, 32,440 | 380 |
|  | quiver | `e2cc5d25-ec36-4b7b-a81b-af685ebf6555`, 104,740 | 430 |
| high-elf-hero | body | `1702cc59-6414-4172-91ed-773999941652`, 213,116 | 4,700 |
|  | cloak | `7375b43d-9634-4b66-b044-7d47b27cffba`, 157,902 | 700 |
|  | sword | `5e6918ce-98d8-4d4c-b7be-5d31961ae97e`, 50,720 | 300 |
|  | standard | `make_gear.py`, 1,084 | 188 |
| moonguard | body | `64bc3d9b-2668-4fc4-a0a2-d5c9f794e89c`, 267,286 | 4,200 |
|  | helmet | `b407967d-c774-4709-8c9b-d65ee8519d88`, 121,716 | 900 |
|  | bow | `8c89bd52-6e30-4bfc-bf0a-fb60f1966440`, 85,896 | 378 |
|  | quiver | that of the Longbow, 104,740 | 430 |
| iceguard | body | `a95ffbb3-0580-451d-a6c3-4c6e0bd825e5`, 188,674 | 5,700 |
|  | spear | `make_spear.py`, 17,348 | 140 |
| mystic | body | `6c071984-3706-439d-8a64-093e5ca3d35f`, 192,514 | 5,000 |
|  | satchel | `33e916c1-3e8b-4001-96eb-135d82187d1a`, 72,190 | 450 |
|  | bag | `ad8135af-458f-4104-ab8b-ffdf8b816b24`, 166,208 | 250 |
| dragon-knight | body | `dfcd54c4-458c-4d16-beed-f8889c5e7c43`, 263,642 | 1,750 |
|  | helmet | `bc1040b8-c62c-4b45-b39a-866f13dd9993`, 1,156,756 | 539 |
|  | shield | `make_gear.py`, 1,036 | 156 |
|  | sword | `make_gear.py`, 324 | 124 |
|  | horse | `horse_coat.py`, 997,230 | 2,349 |
|  | horse-cloth | `6533ee80-44d3-4e58-abaf-25652e9a5265`, 181,810 | 229 |
|  | horse-mail | `3701044b-ce63-4506-b536-bb208c64493d`, 930,504 | 219 |
|  | horse-mask | `0b7ef388-0c4f-4e2e-b575-bfbc2ad52400`, 207,000 | 300 |
|  | saddle | `60d73c83-2f6a-44d1-9ddc-4704b4395bfb`, 132,514 | 190 |
| unicorn | body | `horse_coat.py`, 997,230 | 2,349 |
|  | horn | `make_unicorn_gear.py`, 16,608 | 54 |
|  | beard | `make_unicorn_gear.py`, 1,920 | 72 |
|  | collar | `make_unicorn_gear.py`, 3,488 | 248 |
| titan-high-elf | body | `11321c50-a2ff-479b-a24e-ec05f290a696`, 279,290 | 1,750 |
|  | helmet | `51cd675b-00fd-4e04-8590-7c742c8c7aa3`, 847,146 | 600 |
|  | sword | `fd3b480f-f1c0-4f5d-aab9-8a30444d277f`, 43,064 | 180 |
|  | dragon | `860e6064-27ff-4625-88fd-ff9e8abc40b8`, 162,074 | 2,300 |
|  | wing | `gold_wing.py`, 927,472 | 520 each |
| wyvern | body | `db2cf61d-7fe8-495c-85ca-c4ffdad90e9c`, 92,022 | 3,700 |
|  | wing | `7dbec9d2-13d4-42ff-b09d-eac864fe5091`, 111,000 | 1,100 each |
| phoenix | body | `8e63e07e-ce73-4d82-8b04-b27d8cace991`, 340,938 | 3,700 |
|  | wing | `a2b3ed35-20a7-4735-9d1e-6200e280d9c4`, 742,502 | 1,100 each |
| scorpion | body | `c5ee89c3-b702-442a-b186-1d5c00a1e966`, 467,288 | 5,900 |
| wisp | body | `make_wisp.py`, 20,264 | 2,184 |
| ancient-wisp | body | `make_wisp.py`, 20,264 | 2,184 |

```
python3 -I turn.py <tripo raw>.glb <piece>-high.glb [front|left|right|back]   # exports of the page face another axis
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- <high>.glb <out dir> body|weapon <triangles> from=.79 blue=keep   # animals: from=.99
blender -b --factory-startup -P make_shell.py -- <high>.glb <out dir> <piece> <triangles> voxel=.011 inner=.62    # helmets of Titan and Dragon Knight; cloth voxel=.007, mail voxel=.016
blender -b --factory-startup -P sheet.py -- <out>.jpg <high>.glb <light>.glb                                      # review sheet
python3 publish.py <media folder> <runs.jsonl> [unit ...]
```

- Hollow pieces that are worn go through `make_shell.py`: `make_light.py` keeps their inside, half of the triangles, and tore at 420.
- `horse_coat.py`: the bare horse of the Barbarian Titan (T645) in the coat of the Unicorn and of the Dragon Knight; the mesh is the same.
- `make_unicorn_gear.py`: horn, beard and collar are made on that horse; `places.json` in `gear/unicorn/` says where each one sits.
- `gold_wing.py`: the wing of the Dragon of the Dwarves for the Titan's dragon, whose body is its own (another build, straps, crest).
- `make_wisp.py`: no Tripo, glass does not come out of a picture. Two materials on purpose, `solid` and `glass` (alpha of the picture): in Unreal
  the glass needs a translucent material. The far wall is a dark sphere seen from inside; without it the ball had no body. Back faces must stay hidden.
- `wyvern_tail.py` hides a second tail tip that Tripo made on the Wyvern.
- Wyvern, Phoenix and the Titan's dragon were made from drawings without wings (`drawn-*.jpg` in their `model/body`, `wing`, `dragon`).
- `dwarf-infantry/light/verify.py` passes for all but the two Wisps, which fail only for their two materials and no relief picture.
- For the rig: about 100 triangles are left in each unit to join pieces and close the hands.

## Skeleton and clips (T703)

Kit of the Humans (`art/models/humans/kit`) with `KIT_UNITS=<repo>/art/models/high-elves`; working files in `<media>/high-elves/t703/<unit>/`.
Measures: `../<unit>/rig/unit.py`; what it does its own way: `../<unit>/animation/keys.py`; what each clip is: `notes.txt` beside it.

```
K=art/models/humans/kit; b="blender -b --factory-startup --python-exit-code 1"          # each through agents/with-ram.py 1.6 --
$b -P $K/join.py -- <unit> <dir>/light <dir>; $b -P $K/rig.py -- <unit> <dir> <dir>
$b -P $K/make_clips.py -- <unit> <dir> <dir>/clips; $b -P $K/export.py -- <unit> <Name> <dir>/clips
$b -P $K/verify.py -- <unit> <dir> <dir>/clips <dir>/clips/A_*.fbx                      # RESULT passed
$b ... render.py, film.py as in ../../barbarians/units/RIDERS.md; units/publish_rig.sh <unit> <Name> <dir>
```

- Before the join: `make_bow.py` gives a bow a loose string and its arrow; `make_sling.py` lays the strap of the Mystic round her.
- `worn` in `unit.py` (new in the kit): helmet, quiver, cloak and bags are pieces with a bone of their own and keep their own pictures;
  `cut` takes away what they hide or what would come through them.
- `elf.py`: how every elf on foot stands, walks, runs and falls. `archer.py`: all clips of an archer; the Moonguard kneels as she shoots.

### Riders, beasts and what has no limbs

| What | Scripts |
|---|---|
| Dragon Knight, Unicorn (no rider: `kit/mount.py`) | `dress_horse.py` puts coat, mask, horn and harness on the bare horse; `fit_helmet.py` sets a helmet on its head |
| Titan on his dragon | `dress_dragon.py`: saddle on the dragon, its wing turned to the convention of `kit/horse.py`; a level tail, paws and hocks are in `RIDE` |
| Wyvern, Phoenix | `kit/fly.py`, `fly_clips.py`, `fly_verify.py`: any beast that flies, from `FLY` in its `rig/unit.py` and its keys |
| Scorpion | `../scorpion/rig/rig.py` cuts wheels, lever and bolts loose along their edges; six bones, one for each column of bolts, size 0 hides them |
| Wisp, Ancient Wisp | `rig_wisp.py`, `wisp_clips.py` (both alike; the Ancient one is 1.5 times as large) |
| Clips of machine and Wisps | `stiff_clips.py` keys each frame from `../<unit>/animation/clips.py`; `stiff_verify.py` checks them |

All are published with `publish_rider.sh` (`KIT=` names the folder of the scripts). `hit` of the Phoenix and Wisps and `release` of the Scorpion are
the frames the shot leaves. The Wisps have two materials, one more than the standard: the importer to Unreal has to allow it.
