# HUD proposals (T532)

Mock-ups at 1920x1080 over a real capture of the match, not the game itself.

- The pictures are in the Hub (`content/art/ui/match-hud/`, T538): options A to C are round 1, D to F round 2, and the design is round 3.
- Round 3 is E as the owner chose it: smaller saved armies, a building shows only its own page (no training from
  anywhere), and the hero sheet changes items at any time, also in battle.
- Round 4 is round 3 with the panel backgrounds of a civilization: see below.
- `mock.html?p=b&s=build` (round 1), `mock-v002.html?p=e&s=armory` (round 2) and the same with `&r=3` (round 3) draw one; `render.mjs <round> <folder>` draws all and prints the part of the
  screen each covers and any text that does not fit (set `HUB` to a `hub/` with node_modules).
- `make_assets.py`, then `make_assets_v002.py`, cut `assets/` out of approved art; run from the repository root.

Stand-ins: the hero wears the Dwarf Lord's picture; spell signs, minimap and match numbers are made up.
Costs, stats, mana and command keys are ours. F1-F4 and the Q-Y spell keys are proposals.

Round 2: the hero's level 7, attributes and items are an example; skills follow `hero-skills.json`.
Weapon, shield, armor, helm, boots, necklace and banner are WBC2's kinds of item; gloves, belt and
rings are new, from the layout of Path of Exile 2. No picture comes from that game. In round 1 the
Citadel trains infantry, which is wrong: the Armory does (later rounds are right).

## Panel backgrounds (T548, T551)

What is behind the panels, one set for each civilization, in the Hub as `content/art/<race>/hud-panels/`.
`mock-v002.html?p=e&s=build&r=4&race=dwarves` draws one, `render.mjs 4 <folder> <race>` all seven states. Then rename
`sheet.jpg` to `hero-sheet.jpg` for the Hub.

- A civilization has `panels-<race>.css` and its pictures in `assets/panels/<race>/`. Start from `panels-dwarves.css`:
  it lists every place, and only the pictures, colours and shades change.
- Pictures, twice the size on screen, without frame or words: `sheet` 1208x772, `slab` 558x640 (any plain panel),
  `frieze` 558x74 (behind the title of a pop-up), `well` 534x150 (behind its description), `hero` 430x224,
  `army` 370x200; `frame` (160x160, corners of 40) and `plaque` 300x46 with transparency.
- The motif sits at the right, where there are no words. A shade in the CSS keeps the picture darker than any text:
  names and numbers come first (owner, 2026-12-27). No rows of small figures.
- Dwarves: `relief.py` renders them in Blender, the two kings from our Dwarf Lord; its first lines say how. Stone textures:
  `large_sandstone_blocks_01` and `cracked_concrete_wall` of Poly Haven (CC0), 2k, saved as `<name>-<map>.jpg`
  (Diffuse and Displacement).

- Humans (T607): the same script with a look in front of the scene, `humans-lion/sheet` (chosen), `humans-rose/...`, `humans-cloth/...`; the folder of
  textures also needs `lion.png` of `art/models/humans/buildings/`. The cards of the mock-up stay those of the Dwarves, as stand-ins.
- Orcs (T693): `relief_orcs.py`, called by `relief.py` for `orcs-sun/sheet` (chosen: the black sun on laced hides), `orcs-skull/...`, `orcs-palisade/...`.
  It takes the pictures of the Orc building kit from `warlords-media` and needs no folder of textures (`-`). The sign never has blue behind it, for a panel does
  not know the colour of its player. Its small sign in `well` and `army` stands in the corner that the words leave free.

In the game (T554): copy the shades of `panels-<race>.css` to `content/ui/make_panel_art.py` (its metal colours go to `METAL`, its hero to `HERO`, a pale stone is darkened in `LIGHT`,
its shades to `SHADES`; a hero who holds something beside him needs `STANDS`, `GAPS` and `PAINT`, and his name in `Wear`, `WarScreenArt.cpp`), render `game-sheet` 860x772, for the hero sheet of the match has no bag, and run
`python3 content/ui/make_panel_art.py <race>`. The match then shows them to a player of that race, with no change in the
code: each file of `content/ui/art/panels/<race>/` replaces the plain picture of its name, and what is missing stays plain.
The dialogs (pause, victory, F10) have words right on the wall, so they use the darker `menu`.
