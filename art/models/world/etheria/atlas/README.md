# The campaign map in tiles (T716)

The world of Etheria made heavy in Blender once, photographed from one fixed slope (48 degrees, no perspective) and cut into tiles
of 512 pixels at several levels. The game loads only the tiles on the screen, so the map can be as large and as detailed as we want
and weighs what a few pictures weigh. Figures (castles, small villages), clouds, glints, lines and names are drawn over the tiles by the game.

One unit is 1/200 of the world. On the picture a point (east, north, up) lies at x = east + 100, y = (100 - north) sin 48 - up cos 48.
`ppu` is pixels for a unit. The game counts in points, ten for a unit.

| Step | Script | Makes |
| --- | --- | --- |
| 1 | `../extract.py`, `../world.py`, `../terrain.py`, `../paint.py` | the world folder (see `../README.md`) |
| 2 | `region.py <world> <out> --at --side --fine --places places.json --details details.json` | finer relief, rivers, swamps, roads, woods and colours of a square |
| 3 | `places.py <world> <whole region>` | `places.json`: where each castle or landmark stands; `kind` may be changed by hand. Run 2 again after it |
| 3b | `details.py <world> <whole region>` | `details.json`: roads between the provinces, craters (by hand, at its top) and the small villages. Run 2 again after it, but not for villages |
| 4 | `figures.py` (Blender) | castles and small villages from the models of the game, with their shadow |
| 5 | `lines.py <world> <whole region> <figures>` | `content/world/etheria/atlas/`: borders, places, regions, figures |
| 6 | `sky.py` | clouds, glint and glow |
| 7 | `plates.sh <region> <plates> <ppu> <pixels> <window>` (Blender) | the photographs; can be stopped and started again |
| 8 | `tiles.py <out> <whole plates>:40 <stretch plates>[+<of the one south of it>]:160` | the tiles, in `~/Projects/warlords-media/world/etheria/atlas/` (not in git) |

- The whole world is one region with `--fine 1` at ppu 40; a stretch is a square of 1024 with `--fine 4` at ppu 160. Leave 2 units
  of a stretch out of the window at its edges and 5 at the south: mountains outside the square would be missing there.
- Squares fit together: noise and trees belong to the world, only the work of the water differs a little. Two stretches that overlap by some units
  are joined where they differ least (`joined` in `tiles.py`): Kor `--at 0.8333,0.5703`, window `35.2,60.8,100,105.6`; the swamps `--at 0.8333,0.83333`,
  window `35.2,101.2,100,148.63`.
- What the land is made of (roads, craters, swamps) needs a new render; villages do not: details.py or by hand, then 4 and 5.
- `render.py` without `--plates` takes one picture: use it to look at a change, for instance `--ppu 34 --samples 24 --window 36,62,99,104`.
- After a change of the relief run 2 to 8 again; after a change of a figure only 4 and 5.
