# Clay Dwarf Citadel (Original, WBC2), high detail and light models of its five levels (T401)

Building steps 5 and 6, and the 3D of levels 2 to 5. Metres, front -Y, up +Z, ground 0. Heavy files are in the Hub
(`model/*` of `dwarves/citadel-wbc2`), not in git. Made as the Armory (`../armory/`), whose twins of timber and bricks
are used here; `baking.py` is the Tower's.

| File | What it does |
|---|---|
| `pieces.py` | Runs the solid of the approved views (`art/concepts/dwarves/citadel-wbc2/stages/stages.py`) at a level and makes a light twin of every shape |
| `make_light.py`, `run_light.sh` | The light model of a level, one picture set (4096 px); level 1 with its two building stages |
| `make_high.py`, `run_high.sh` | The same solid with its materials baked |
| `verify.py` | Checks, plain Python; from level 2 on also against the level below |
| `look.py`, `run_look.sh`, `compose.py` | Pictures with the light and angles of the approved ones, and the sheets of the Hub |

```
blender -b --factory-startup --python-exit-code 1 -P make_light.py -- <light> <level> shape     only counts triangles
./run_light.sh <light> <level> [pixels] [together]
./run_high.sh <high> <level> [pixels] [parts at a time]
python3 verify.py <light> <level>
./run_look.sh <light> <high> <pictures> ~/Projects/warlords-media <level> && python3 compose.py <pictures> <out> <level>
```

- The solid and its pieces are kept in `~/.cache/warlords-citadel-solid/`, by the content of the scripts; it can be deleted.
