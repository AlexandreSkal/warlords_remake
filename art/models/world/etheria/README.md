# The larger Etheria (T618)

The campaign map of WBC2 rebuilt as real terrain and larger. Its mountains stay the frame; the land inside them doubles in
length, with new shores and isles in the inner sea, more rivers and a climate for each civilization round its castle. 117 provinces,
50 new. Everything is made by script; nothing heavy is in git.
Hub: `/game/ui`, "Map of Etheria", option C. Files: `~/Projects/warlords-media/world/etheria/inside/`.
The first proposal (options A and B, new land outside the mountains) is in git at `8509e572`; the owner turned it down.

- `plan.py`: the plan, to edit: realms and their climate, coasts, isles that are moved, chains, rivers, woods, lakes, volcanoes, and the name, realm and idea
  of each new province. It writes `world.json`. All points are pixels of the flat WBC2 map, from 0 to 1536.
- `stretch.py`: where a point of the old map lies on the world, and back.
- `climates.py`: colours, rock, snow and trees of each climate.

The map was approved by the owner on 2026-12-29. The provinces are data now (T628): `content/world/etheria.json`, edited there; the names and
ideas in `plan.py` were only its beginning. Approved picture: `tripo/tripo-inside-v3.png`. None is in the game yet.

```
W=~/.cache/warlords-T618; X=reverse-engineering/extracted          # any folder; X only in the primary checkout
uv run extract.py $X $W          # the WBC2 picture laid flat: coast, rivers, woods, ridges, colours    20 s
python3 plan.py                  # world.json
uv run world.py $W $X/campaign.json    # old map stretched, new lands, provinces, climates               40 s
uv run terrain.py $W             # erosion by rivers (erode.c), volcanoes, height.png                    60 s
uv run paint.py $W               # colours by climate, water, trees                                      20 s
uv run verify.py $W $X/campaign.json
uv run provinces.py $W <picture> [--far]    # the map fields of content/world/etheria.json, its map.jpg, borders.json and regions.png    10 s
uv run test_borders.py           # the tracing of borders (borders.py)
blender -b --python build.py -- $W --views old,top,undead --samples 48 --save     # Cycles on the processor, up to 1 min a view
uv run chart.py $W $W/top.png $X/campaign.json $W/provinces.jpg
```

- `paint.py --far` and then `build.py --far` (T631): the same land as big as a continent, without single trees. It writes over `ground.png`, `water.png`, `foam.png` and
  the views: use another folder to keep both. The picture that goes to Tripo must have no trees: it copies them, and the map looks like a toy.
- `plane.py`: the WBC2 screen is a square map seen by a 45 degree lens; view `old` is that same camera over the whole world.
- Traced by eye: woods and mountain chains of the old map (`extract.py`). Guessed: its two southern corners, hidden by the frame.
- The world is 200 units wide. Heights are about ten times too large, as on a relief map.
- `height.png`: 3072x3072, 16 bits, 0 is -2 and 65535 is +8 units, the sea is at 0. Unreal was not tried.
- It is the campaign map. The battlefields of the provinces are other maps and do not exist yet.
- Options B (first round) and D: the finish of Tripo Studio (GPT Image 2.5, image page, free pictures): our render goes in as image 1, "exact geography"; prompts in
  `tripo/` of the media folder. It keeps the land and adds dunes, surf and clouds, but it is a picture: small details differ from the 3D.
  The same account is used by other sessions: find your picture by its prompt.

## War map (T644)

`war.py ~/Projects/warlords-media/world/etheria` prints the satellite picture of T631 on an old sheet and cuts out castles, banners and
sword, into `content/world/etheria/war/`. The pairs of points in `drawn_true` fit one drawn map, of which only sheet and table are seen.
