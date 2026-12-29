# The larger Etheria (T618)

A proposal: the campaign map of WBC2 rebuilt as real terrain, with its 67 provinces untouched in the middle, and 51 new ones in nine
new lands around it. Everything is made by script from the WBC2 picture and `world.json`; nothing heavy is in git.
Hub: `/game/ui`, "Map of Etheria". Files: `~/Projects/warlords-media/world/etheria/`.

`world.json` is the plan: coasts, chains, woods, lakes, volcanoes, and the name, first race and idea of each new province.
Change it and run the steps again. Names and ideas are ours and wait for the owner; none is in the game.

```
W=~/.cache/warlords-T618; X=reverse-engineering/extracted          # any folder; X only in the primary checkout
uv run extract.py $X $W          # the WBC2 picture laid flat: coast, rivers, woods, ridges, colours    20 s
uv run world.py $W               # new lands round it, provinces                                         30 s
uv run terrain.py $W             # erosion by rivers (erode.c), volcanoes, height.png                    60 s
uv run paint.py $W               # colours by climate, water, trees                                      20 s
uv run verify.py $W $X/campaign.json
blender -b --python build.py -- $W --views hero,top,old --samples 40 --save       # Cycles on the processor, about 30 s a view
uv run chart.py $W $W/top.png $X/campaign.json $W/provinces.jpg
```

- `plane.py`: the WBC2 screen is a square map seen by a 45 degree lens; view `old` is that same camera on our terrain.
- Traced by eye: woods and mountain chains of the old map (`extract.py`). Guessed: its two southern corners, hidden by the frame.
- One unit is 1/100 of the width of the old map; the world is 200 wide. Heights are about ten times too large, as on a relief map.
- `height.png`: 3072x3072, 16 bits, 0 is -2 and 65535 is +8 units, the sea is at 0. Unreal was not tried.
- It is the campaign map. The battlefields of the provinces are other maps and do not exist yet.
- The finish of Tripo Studio (GPT Image 2.5, image page, free pictures): our render goes in as image 1, "exact geography"; prompts in
  `tripo/` of the media folder. It keeps the land and adds dunes, surf and clouds, but it is a picture: small details differ from the 3D.
  The same account is used by other sessions: find your picture by its prompt.
