# Progress

Handoff log for agents (Claude Code, Codex). Read this after `AGENTS.md` at
the start of every session; update it in the same commit as the change when
a task or milestone finishes. Newest entries first.

## Current state (2026-12-16)

- T380 in review (2026-12-25), waits for the owner: the Dwarven Tower (Original, WBC2) is in the Unreal game with its construction, three versions by distance and its bands in the colour of the side; pictures in `model/assembled` of `dwarves/tower-dwarf`. `import_building.py <Name>` now makes any building; a new one brings an export like `export_tower.py` and its own movement in `building.json` ("Another building" in `unreal/NOTES.md`). `play_match.sh --build` builds one by keys and a click and films it. Not reviewed by an independent critic.
- T369 complete (2026-12-25): building styles in the Hub. A Building style dropdown on Art pipeline, the art of a building, the Buildings page and the page of a building. Dwarves: Original (WBC2) (Tower, Armory) and Granite and Iron (the present Citadel). Next, when the owner asks: the clay Citadel, started from the Citadel's art page with Original chosen. The Unreal game does not choose styles. Not reviewed by an independent critic.
- T371 in review (2026-12-25), waits for the owner: the Hub Flow has a last stage, Unreal ("Approve and add it to Unreal", then "Approve it in the game"), and approvals mark the art steps; before, nobody marked the animation and the check in the game. The Citadel only waits for that approval. No run of the new stage was tried; `import_building.py` still serves only the Citadel, so the first other building has to widen it. Not reviewed by an independent critic.
- **Engine: Unreal** (owner, 2026-12-23). T144 complete (2026-12-25): at the owner's word the Godot prototype (`game/`, `bridge/`) is gone; the tag `godot-final` keeps it and `tasks/T144-retire-godot.md` lists what it had. Not in Unreal yet: day and night, garrisons in towers, gates that open, temples, the Humans and their mages. `simulation/` stays, but no game runs it: whether it goes too is the owner's choice. Not reviewed by an independent critic.
- T372 for review (2026-12-25): every level of a building can be worked on in the Hub. The Keeps (5), the Eyrie and the Summoning Tower (3) and the Lightning Spire (2) are upgraded: only level 1 is built, each other level has concept, sides, 3D, an **upgrade animation** and Unreal. The mines (3) never change level in WBC2, so each level gets its own ruin and return instead. A run takes several levels at once by default. Levels 2 to 5 of the Citadel, already drawn (T281), wait as concepts; the mines still need theirs. No run was started: the orders are untried. `WarBuildingLook` still shows one look per building; the first Unreal run of a level must widen it. Not reviewed by an independent critic.
- T269 and T285 complete (2026-12-24): `L_Westeros`, a second map after War for Westeros (north, snow, dry south, sand, coast; Poly Haven, CC0), is a real match against the computer: two starts, 17 mines, three ways. `MATCH_MAP=L_Westeros scripts/play_match.sh`; L_Match is unchanged. Computers played 12 matches on it: 5 to 6, one without an end. Units and the cloth of all sides are darker on every map, accepted by the owner (T278's lighter blue is gone). `Content/` is not in git: a checkout needs `import_light_unit.py units/dwarf-runner.json --look` and the steps in `unreal/NOTES.md`. Not measured: blinking of leaves. Not reviewed by an independent critic.
- **The game itself, in Unreal** (T248, owner 2026-12-24): first playable match of Dwarves against Dwarves. Rules in `tasks/T248-game-rules-grill.md`; every WBC2 mechanic with our decision and its state in Unreal in `content/mechanics-map/`, shown in the Hub at `/game/mechanics` (T250, T251). Code in `unreal/WarlordsSpike/Source/WarlordsSpike/Game/` (read its `README.md`). On `main`: base (T252), economy (T258), construction and production (T254), combat (T255), screen (T256). WBC2 walking speeds (T259), computer player, victory and the map `L_Match` (T257). **A whole match can be played**: `unreal/scripts/play_match.sh`; each checkout builds the C++ and `L_Match` first (`unreal/NOTES.md`, "The match map"). The primary checkout has both. The computer spends, researches and ends its matches since T274 (nine seeds, 14 to 56 minutes). most buildings and mines are plain shapes; no fog of war. The jog clips of the Dwarves play too fast at the new speeds: a faster clip waits for the owner. No independent critic has reviewed any of it.
- T325 complete (2026-12-25): in Unreal an idle unit steps aside for its own side and goes back (`URTSUnitMovement`, values in `content/mechanics/step-aside.json`). Units that fight, work or hold, and every enemy, are solid now; before, all squeezed through each other. Switches: `warlords.StepAside 0`, `warlords.SolidUnits 0`. Computer matches all end, but five of six measured ran longer than without it. Open: a unit whose lane is closed gives up after 5 s and looks for no other way (WBC2 does); two that meet head-on in a lane still squeeze past. Nobody watched it on a screen. Not reviewed by an independent critic.
- T327 complete (2026-12-25): fog of war in Unreal, view and minimap: unknown land black, known land dark with buildings as last seen, seen land clear. `UWarSight` in `Game/Vision/`, WBC2 sight in `content/mechanics/sight.json` (the same file as in T272). Enemies out of sight are not drawn, clickable or targets of orders. `?Fog=none|known|hidden`; `play_match.sh --fog <dir>` checks it. A checkout runs `scripts/headless.sh scripts/ue/make_fog.py` once in `unreal/`. The computer knows every mine and keeps its older sight table. Units still choose their own targets without it: T272 does that and waits for the owner. Open: cost on the graphics card. Not reviewed by an independent critic.
- T326 complete (2026-12-25): in Unreal resources can be traded at the Trading Post at half (owner, T248, 45): T opens the window, then keys or clicks. Dwarves need no research for it, as in WBC2, and are not offered the useless one. The computer trades too: with 12 seeds all matches ended, the middle one after 1418 s instead of 2157, spare crystal and stone halved. Values in `content/mechanics/trade.json`. Missing: the 66% of the hero's Trading ability (`UWarTrade::HasAbility`), trades on the Hub's match page. Not reviewed by an independent critic.
- T324 in review (2026-12-25), waits for the owner: Infantry, Crossbow, Smith, RuneLord and Lord run with the Runner's sprint (`animation/sprint` v001 in the Hub), so every clip fits the WBC2 speed (0.87 to 1.02x). The Hub, `verify.py` and the import read `content/mechanics/move-speed.json` through `art/pipeline/tools/pace.py`; `cmPerSpeed` is gone. The primary checkout has the clips; another one imports them again. Only still pictures were looked at. Not reviewed by an independent critic.
- T283 complete (2026-12-24): in Unreal the computer has six levels, Squire to Emperor, asked for before each match (keys 1 to 6, Enter for the last one). Values in `content/mechanics/computer-levels.json`; `L_Match?Level=lord` skips the question. A computer without a level plays as before: measure so. Open: side 2 beats side 1 in most matches of two computers, whatever the level, and also before this task; between Lord and Knight no difference showed in 8 matches. Not reviewed by an independent critic, no match played by hand.
- T356 in review (2026-12-25), waits for the owner: the fortress Citadel is in the Unreal game in place of the clay one, with its construction (crane, scaffolding, walls in blocks). `model/body` v008 (VA08) has fire in the forge, banners and an open window; `model/light` v005 (VA05) is made from it; pictures of the game in `model/assembled` v002 (VA02). Its gate now faces the front of the footprint. It is 16 m wide because the balance gives 8 x 8 cells; the art is 25 m: owner decides. The clay one is kept in `warlords-media/unreal-retired`.
- T330 in review (2026-12-25), waits for the owner: the game opened by hand (`unreal/scripts/play_match.sh`) begins with a start menu. Seven layouts in `content/test-layouts.json` (match, build freely, see the units, defend a free base, normal rules without an attack, two battles), and own ones saved from the menu. Four rules of the player's side can be off, each alone: free, instant, unlocked, no army limit; also in the pause menu of a test. Scripts and addresses with options work as before. Records of tests have the kind `test`. Not here: saving a base that was built. Not reviewed by an independent critic.
- T290 in review (2026-12-24), waits for the owner: arrow and bolt trails, blood none/some/much in the pause menu, the dead lie 30 s (at most 200; for the rules they still leave after 6 s), black blood for Daemons and green for spiders. The owner took all suggestions of T280. Units that died are no longer ticked (`URTSUnitMovement`). Checkouts run `make_effects.py` again. Next: buildings that burn and fall, then one spell of each school. Not reviewed by an independent critic.
- T280 complete (2026-12-24), accepted by the owner: first blood and special effects in Unreal (hits bleed, the dead leave a stain, fireball, thrown stone, dragon breath without a dragon) and the Hub section `/game/effects` with films, what three games do and five decisions for the owner. `warlords.Blood 0|1|2`. Each checkout runs `scripts/headless.sh scripts/ue/make_effects.py` in `unreal/` once. Next: the owner's decisions, the cost in a large battle, arrow trails. Not reviewed by an independent critic.
- T359 in review (2026-12-25), waits for the owner: the Gold Mine comes back by itself, `animation/construction` (VC01): empty ground, ruin (0.30), half restored (0.56), finished, driven by one number, with a second film that stops and runs backwards. The approved pieces move (`art/models/common/gold-mine/coming_back.py`); no builders. It ends grey: it returns neutral. After the owner accepts: mark step `animation`, then the game, where the clip must become a table for the material (1,457 parts). Not reviewed by an independent critic.
- T347 complete (2026-12-25), accepted by the owner: Gold Mine in 3D (`model/body`, `model/light`, `model/stage-1`, `model/stage-2`, all VC01): 12,451, 11,170 and 10,904 triangles, one picture set, the owner's colour a material of its own. The high model is the Blender solid: Tripo made one, but its site refused the download (403). `art/models/common/light_solid.py` does the same for any building written with `solid.py`: use it for the other mines. Not reviewed by an independent critic.
- T342 complete (2026-12-25), accepted by the owner: four sides of the Gold Mine and its two stages, ruin and half restored (`views/body`, `concept/stage-1`, `concept/stage-2`, `views/stage-1`, `views/stage-2`, all VC01), rendered from a Blender solid of VC02 (`art/concepts/common/gold-mine/build_mine.py`; shapes and materials for the other mines in `art/concepts/common/solid.py`). The owner's colour is grey in both stages. `content/art/common/style.json` written. Not reviewed by an independent critic.
- T331 complete (2026-12-25): final concept of the Gold Mine approved by the owner (`concept/character`, VC02).
- T357 in review (2026-12-25), waits for the owner: Crystal Mine in 3D (`model/body`, `model/light`, `model/stage-1`, `model/stage-2`, all VA01): 11,458, 11,743 and 11,011 triangles, one picture set, the owner's colour a material of its own. The high model is the Blender solid: Tripo still refuses downloads here (403, also over HTTP/2). `art/models/common/light_set.py` does the same for other buildings painted on their points (the Quarry is next). After the owner accepts: mark `tripo` and `light`, then the return animation. Not reviewed by an independent critic.
- T346 complete (2026-12-25), accepted by the owner: four sides of the Crystal Mine and its two stages, ruin and half restored (all VA01), from the solid of VA02 (`art/concepts/common/crystal-mine/stages.py`).
- T341 complete (2026-12-25): final concept of the Crystal Mine approved by the owner (`concept/character`, VA02).
- T336 complete (2026-12-25): three options of the Crystal Mine; the owner picked A, Fiel (VA01).
- T364 in review (2026-12-25), waits for the owner: the Dwarf Tower going up, `animation/construction` (VA01): empty ground, foundation (0.30), half built (0.56), finished, driven by one number, with a second film that stops and runs backwards. The clay rises in layers behind the shutters, bands and dome go up in pieces, the crane grows with the tower (`art/models/dwarves/tower-dwarf/going_up.py`). After the owner accepts: mark step `animation`, then the game, where shutters, jib and load need a rule in the material. Not reviewed by an independent critic.
- T361 complete (2026-12-25), accepted by the owner: Dwarf Tower in 3D (`model/body`, `model/light`, `model/stage-1`, `model/stage-2`, all VA01): 9,058, 4,555 and 12,156 triangles, one picture set, the bands a material of their own (`team`). Walls of the stages are the finished wall cut, same points. The high model is the Blender solid: Tripo made one, but its site refused the download (403). `art/models/dwarves/tower-dwarf/README.md`. Not reviewed by an independent critic.
- T354 complete (2026-12-25), accepted by the owner: four sides of the Dwarf Tower and its two stages, all VA01 (`art/concepts/dwarves/tower-dwarf/stages/`).
- T366 in review (2026-12-25), waits for the owner: final concept of the Dwarf Armory (`concept/character`, VA02), from option A, a Blender solid rendered with Cycles (`art/concepts/dwarves/armory/character/`). After the owner approves: mark step `concept`, then the four sides and the stages, from the same solid. Not reviewed by an independent critic.
- T362 complete (2026-12-25): three options of the Dwarf Armory; the owner picked A, Fiel (VA01).
- T339 complete (2026-12-25): second round of the Dwarf Tower options; the owner picked A, Fiel (VA02).
- T363 in review (2026-12-25), waits for the owner: Quarry in 3D (`model/body`, `model/light`, `model/stage-1`, `model/stage-2`, all VA01): 12,078, 13,894 and 12,820 triangles, one picture set, the owner's colour a material of its own (sign and rim of the cart). The high model is the Blender solid of the approved sides; Tripo was not run. `art/models/common/quarry/make_mine.py` keeps the unchanged rock in all stages and adds a patch where the brow fell. After the owner accepts: mark `tripo` and `light`, then the return animation. Not reviewed by an independent critic.
- T358 complete (2026-12-25), accepted by the owner: four sides of the Quarry and its two stages, ruin and half restored (all VA01), from the solid of VA02 (`art/concepts/common/quarry/stages.py`, `render_stages.sh`).
- T344 complete (2026-12-25): the owner approved the final concept of the Quarry (VA02), a Blender solid rendered with Cycles (`art/concepts/common/quarry/character.py`).
- T334 complete (2026-12-25): three options of the Quarry; the owner picked A, Fiel (VA01). Its corrections are folded into the final concept (T344).
- T328 complete (2026-12-25): three options of the Gold Mine, the first building of `common`; the owner picked C, Moderna (VC01).
- T337 in review (2026-12-25), waits for the owner: the Battering Ram (`dwarves/asba`) split in chassis, beast head, log, rope sling and wheel, each from four sides (all VA01). The machine is a Blender solid (`art/concepts/dwarves/asba/build_parts.py`, `render_parts.sh`); the head is drawn. After the owner accepts: mark `gear` and `views`, then 3D: the solid is the high detail model, only the head goes to Tripo. Not reviewed by an independent critic.
- T322 complete (2026-12-25), accepted by the owner: final concept of the Battering Ram, `concept/character` (VA02), from option A.
- T365 complete (2026-12-25), accepted by the owner: the Ore Mine comes back by itself, `animation/construction` (VA01): empty ground, ruin (0.30), half restored (0.56), finished, driven by one number, with a second film that stops and runs backwards. Made as for the Gold Mine (T359), `art/models/common/ore-mine/coming_back.py`; no builders, ends grey. Next: the game (1,156 parts: a table for the material, as T359). Not reviewed by an independent critic.
- T360 complete (2026-12-25), accepted by the owner: Ore Mine in 3D (`model/body`, `model/light`, `model/stage-1`, `model/stage-2`, all VA01): 9,240, 13,430 and 9,248 triangles, one picture set with a glow, the owner's colour a material of its own. The high model is the Blender solid of the approved sides; Tripo was not run. `art/models/common/ore-mine/pieces.py` makes the light twins and keeps the same piece in all stages, for the return animation. Not reviewed by an independent critic.
- T353 complete (2026-12-25), accepted by the owner: four sides of the Ore Mine and its two stages, ruin and half restored (`views/body`, `concept/stage-1`, `concept/stage-2`, `views/stage-1`, `views/stage-2`, all VA01), from the solid of VA02: `art/concepts/common/ore-mine/stages.py` takes the finished mine apart, `ruin.json` keeps how the blocks fell.
- T343 complete (2026-12-25): final concept of the Ore Mine approved by the owner (`concept/character`, VA02).
- T335 complete (2026-12-25): three options of the Ore Mine; the owner picked A, Fiel (VA01).
- T355 in review (2026-12-25), waits for the owner: clips of the Eagle, five slots `animation/*` (all VA01): idle, walk (340 cm/s), run at its balance speed (520 cm/s), attack with the claws, death. The fall is ours: WBC2 has only dust, the owner decides. After the owner accepts: mark step `animation`, then Unreal (step 9), speeds from `flySpeed` (`art/models/dwarves/aaeg/animation/README.md`). Not reviewed by an independent critic.
- T351 complete (2026-12-25), accepted by the owner: the Eagle in one mesh with a bird skeleton of its own (24 bones), `model/assembled` and `rig/body` (both VA01).
- T345 complete (2026-12-25), accepted by the owner: the Eagle in 3D (`dwarves/aaeg`): `model/body`, `model/wing` (Tripo HD) and `model/light` (5,976 triangles), all VA01.
- T338 complete (2026-12-25), accepted by the owner: body and views of the Eagle, `concept/body` and `views/body` (both VA01).
- T321 complete (2026-12-25), accepted by the owner: final concept of the Eagle, `concept/character` (VA02), with a sheet from above and below.
- T320 complete (2026-12-25): three options of the Battering Ram; the owner picked A, Fiel (VA01).
- T332 in review (2026-12-25), waits for the owner: the Daemon animated again, no longer after WBC2 (owner found T313 stiff): `animation/*` v002 (all VA02) and `rig/body` v002 with a whip 35 % longer that bends as a curve. Wings fold on the way up, legs hang after the body, the whip is a simulated rope thrown from hips to hand, hit on frame 28 of 56. After the owner accepts: mark step `animation`, then Unreal (step 9), speeds from `flySpeed` (`art/models/daemons/daemon/animation/README.md`). Not reviewed by an independent critic.
- T313 replaced by T332 (2026-12-25): clips of the Daemon after WBC2, five slots `animation/*` v001 (all VA01): idle, walk (300 cm/s), run at his 600 cm/s, whip attack, death. He always flies and the height is in the clips. The fall is ours: in WBC2 he only bursts into fire. After the owner accepts: mark step `animation`, then Unreal (step 9), where the import must take his speeds from `flySpeed` because he has no feet on the ground (`art/models/daemons/daemon/animation/README.md`). Not reviewed by an independent critic.
- T309 complete (2026-12-24), accepted by the owner: Daemon joined and rigged, `model/assembled` and `rig/body` v001 (both VA01), 5,995 triangles, 35 bones (23 shared, 6 for the wings, 6 for the lash), which is the limit. Its clips are T313. Not reviewed by an independent critic.
- T306 complete (2026-12-24), accepted by the owner: Daemon light model with the wings close together between the shoulder blades (`model/light` v002, VA02), 5,996 triangles.
- T316 in review (2026-12-24), waits for the owner: clips of the Dwarf Ballista after WBC2, five slots `animation/*` v001 (all VA01): idle, walk at its 150 cm/s, run, shot with reload, wreck. After the owner accepts: mark step `animation`, then Unreal (step 9), where three scripts look for feet and the import must take the speed from `rollSpeed` (`art/models/dwarves/ballista/animation/README.md`). Not reviewed by an independent critic.
- T314 complete (2026-12-24), accepted by the owner: Dwarf Ballista in one mesh (5,903 triangles) with its own skeleton of 16 bones, because a machine cannot use the humanoid one: `model/assembled` and `rig/body` (VA01). Its clips are T316. Not reviewed by an independent critic.
- T311 complete (2026-12-24), accepted by the owner: Dwarf Ballista in 3D (all VA01), six high detail parts from the Blender solid of its views and a light set of 5,903 triangles. Tripo closed the open floor of the carriage, so it is not used.
- T307 in review (2026-12-24), waits for the owner: clips of the Human Peasant after WBC2, six slots `animation/*` v001 (all VA01): walk, run at his 400 cm/s, idle, attack, brow wipe, death. After the owner accepts: mark step `animation`, then Unreal (step 9). Not reviewed by an independent critic.
- T303 complete (2026-12-24), accepted by the owner: Human Peasant joined and rigged, `model/assembled` and `rig/body` v001 (both VA01), 5,992 triangles, 23 shared bones, pick hammer in the right hand. Its clips are T307. Not reviewed by an independent critic.
- T297 complete (2026-12-24), accepted by the owner: Human Peasant in 3D (all VA01), high detail body and pick hammer from Tripo and a light set of 5,996 triangles.
- T312 in review (2026-12-24), waits for the owner: clips of the Minotaur after WBC2, six slots `animation/*` v001 (all VA01): walk, run at his 450 cm/s, idle, attack over the shoulder, flail swung round twice, death. Chain and ball are simulated (`art/models/minotaurs/minotaur/animation/chain.py`). After the owner accepts: mark step `animation`, then Unreal (step 9): `weapon_r` leaves the hand in Death, and the ball reaches 1.85 m ahead. Not reviewed by an independent critic.
- T308 complete (2026-12-24), accepted by the owner: Minotaur joined and rigged, `model/assembled` and `rig/body` v001 (both VA01), 5,996 triangles, 30 bones: the 23 shared ones, `weapon_r` and six for the chain and ball of the flail. Its clips are T312. Not reviewed by an independent critic.
- T304 complete (2026-12-24), accepted by the owner: Minotaur in 3D (all VA01), high detail body from Tripo, flail from its Blender solid, and a light set of 5,994 triangles.
- T302 complete (2026-12-24): Daemon in 3D, high detail body and wing from Tripo (VA01), accepted by the owner. The Tripo whip has holes, so the light one is built from the approved picture. The light model goes on in T306.
- T296 complete (2026-12-24), accepted by the owner: Minotaur T-pose body and flail, each from four sides (all VA01); the look of the Minotaurs in `content/art/minotaurs/style.json`.
- T282 in review (2026-12-24), waits for the owner's ear: in Unreal the player's own units speak (T267 lines) when selected, ordered, sent to build and trained, on a last blow and when the hero converts something. One voice at a time; the hero answers for a group, else its most common type; an order cuts a selection line. `Game/Voice/WarVoices`, values in `content/mechanics/unit-voice.json`. Each checkout needs `import_voices.py` once (`unreal/NOTES.md`, "Unit voices"). `check_voices.sh` recorded a match and found every line in the sound. Missing: buildings, attack, spell and "can't build" lines, a volume setting in the menu. Only the server knows of trained units and blows, so a joined network player would hear just select and order. Not reviewed by an independent critic.
- T292 complete (2026-12-24): in Unreal every side has its colour from the moment it is made, also in the arena and in `warlords.Battle`, where red units still wore blue; the iron ring of the Citadel takes the colour too. A checkout needs `import_building.py --look` again. Not reviewed by an independent critic.
- T305 complete (2026-12-24), accepted by the owner: the Dwarf Ballista split in carriage, stock, bow, winch, wheel and bolt, each from four sides (all VA01), rendered from its Blender solid (`art/concepts/dwarves/ballista/render_parts.sh`).
- T301 complete (2026-12-24), accepted by the owner: final concept of the Dwarf Ballista, `concept/character` (VA02), from option A, modelled in Blender because Codex refused to draw the front.
- T294 complete (2026-12-25): first three options of the Dwarf Tower, not accepted by the owner; see T339.
- T295 complete (2026-12-24), accepted by the owner: Human Peasant T-pose body and pick hammer, each from four sides (all VA01); the look of the Humans in `content/art/humans/style.json`.
- T286 complete (2026-12-24): the voice of a unit in the Hub shows what each WBC2 line says: a mark beside "WBC2 original", on hover or tap. Texts in `content/voice/wbc2-lines.json`, heard by Whisper, so a word may be wrong; all 1,147 lines are there, and sounds without words are empty. Not reviewed by an independent critic.
- T284 complete (2026-12-24): in Unreal the banners of the Citadel show the colour of its side, also after it is converted. A checkout needs `import_building.py --look` once. T281 makes new Citadels: they need the same. Not reviewed by an independent critic.
- T278 complete (2026-12-24): in Unreal the cloth of a unit shows the colour of its side; the red side wore blue. Red, green and yellow are washed like it (`WarSide.cpp`). `Content/` is not in git: a checkout needs `import_light_unit.py units/dwarf-runner.json --look` once, or all stay blue. Not reviewed by an independent critic.
- T279 complete (2026-12-24): every match in Unreal leaves a record; the Hub reads them at `/production/matches` with charts and findings by fixed rules. F8 in a match marks a moment with a picture. `unreal/scripts/play_matches.sh 10` lets the computers play without a window; `play_battle.sh 500` sets 500 against 500 (up to 8 armies) on L_Field. First batch of 10: side 2 won 6 of the 7 that ended, because side 1's only builder stops after the Armory in 8 of 10 (for T274, with seeds 5 and 6); catapults make 75 to 77% of the kills in big battles. Another checkout must build L_Field once (`scripts/ue/build_field_map.py`). Next: a match by the owner, then his marks. Not reviewed by an independent critic.
- T350 in review (2026-12-25), waits for the owner: the fortress Citadel going up, `animation/construction` v007 (VA07), from the light model and stages VA04; one progress number, with a second film that stops and takes the work down again. How: "The fortress going up" in `art/models/dwarves/citadel/README.md`. Next: check in the game (Unreal needs the new crane kinds). To decide: whether the light model is made again from `model/body` VA07. Not reviewed by an independent critic.
- T329 complete, approved by the owner (2026-12-25): Citadel high model `model/body` v007 (VA07), the look of VA02 with real stone on the walls that were smooth. The light model and stages VA04, approved at the same time, still come from VA06: ask the owner whether to make them again from VA07 (T350). How: "VA02 with real stone" in `art/models/dwarves/citadel/README.md`.
- T318 complete, approved by the owner (2026-12-25): light Citadel, foundation and half-built stage (`model/light`, `model/stage-1`, `model/stage-2` v004, VA04), baked and cut from the approved high model VA06, in place of the old clay ones. How: end of `art/models/dwarves/citadel/README.md`. Not reviewed by an independent critic.
- T317 complete, approved by the owner (2026-12-24): Citadel high detail model `model/body` v006 (VA06), after the note on VA05 (T315): joints close in colour to the stones, stones greyer; same shape. How: end of `art/models/dwarves/citadel/README.md`. Next: the light model baked from it. Not reviewed by an independent critic.
- T293 in review (2026-12-24), waits for the owner: new Citadel, level 1: four sides that match (`views/body` v005, VA05), the foundation and the half-built stage with their sides (`concept/` and `views/` `stage-1` and `stage-2` v003, VA03), all on one plot cut from blocks (`fortress/construction.py`). Next, by the Hub button: the Tripo model from VA05. Not reviewed by an independent critic.
- T281 in review (2026-12-24), waits for the owner: the five levels of the Dwarf Citadel drawn in the look of the new concept, `concept/levels` v003 (VA03). Next: the four sides of levels 2 to 5 (level 1: T293). Not reviewed by an independent critic.
- T275 complete (2026-12-24): in Unreal the computer's hero has a level: that of the best player's hero, up to 2 more or less, and at least 3 (so 3 to 5 in a first match). Class by chance, with the attributes and skill bonuses of WBC2. Values in `content/mechanics/computer-hero.json`. Missing: his abilities, magic and spells. Not reviewed by an independent critic, no match played by hand.
- T273 complete (2026-12-24): in Unreal the player's hero lasts from match to match. He earns experience at the end as in WBC2, has 50 levels, and on the end screen (keys 1 to 4) chooses profession, class (Fighter, Merchant, Runemaster) and attributes. Saved in `Saved/SaveGames`; check scripts use `?Hero=none`. Values in `content/mechanics/hero-levels.json` and `hero-experience.json`. Next: abilities, spells, items. Not reviewed by an independent critic.
- T268 complete (2026-12-24): in Unreal the hero's Merchant sets what his side pays, Training the experience of new units, and Resistance covers his army against fear. For that, units now earn experience and levels (`content/mechanics/unit-experience.json`), shown on their panel. Under the level 1 Dwarf only Training shows: new units start with 3 points of the 5 for level 2. Missing: poison, the hero's own experience. When T257 merges, `WarComputer.cpp` must ask `UWarBuildings::Price` instead of the sheet. Not reviewed by an independent critic, no match played by hand.
- T266 complete (2026-12-24): in Unreal the hero's ten skills, hits, Combat, damage and Speed come from Strength, Dexterity, Intelligence and Charisma on his sheet (`content/mechanics/hero-skills.json`). The level 1 Dwarf comes out as before. Magery has a value but no effect yet. Not reviewed by an independent critic.
- T267 in review (2026-12-24), waits for the owner: unit voices. The owner chose Voice D, almost identical to WBC2, for every unit with lines. "Make the voice" is a step beside the flow in the Hub (Flow page and art page): the Hub makes the lines in seconds, without a chat, and one approval covers the unit. Made for the ten units with art; the owner listens and approves. The sound is the WBC2 recording a little changed: development only. The Hub now opens ten runs at once instead of three. Study of four games and proposed rules: "How units answer" in `content/knowledge/audio.md`. Next: play the lines in Unreal. Not reviewed by an independent critic.
- T261 complete (2026-12-24): attributes are a segment of the Mechanics map (34 cards, state in Unreal read from the code). The old Mechanics and Attributes lists left the Hub; their addresses lead to the map, and the page of one mechanic or attribute still shows and edits its values. A card now has "WBC2 reference" and "Warlords (new)", which says whether our game and Unreal have it. Not reviewed by an independent critic.
- T270 in review (2026-12-24), waits for the owner: study of attack range in Age of Empires II and IV and Warcraft III (`content/knowledge/attack-range.md`). Three changes proposed on the card `combat/attack-range`; nothing changed in the game. Not reviewed by an independent critic.
- T265 in review (2026-12-24), waits for the owner: in Unreal a click leaves a mark, Shift shows the way through all orders and also queues Convert, Hold and spells, and own troops spare a base their hero converts. Open for the owner: how far Tower and Crossbow shoot (`combat/attack-range` on the Mechanics map). Not reviewed by an independent critic.
- T262 complete (2026-12-24): removed the empty race Demons, a sample from the first Hub commit; the race is Daemons.
- T333 in review (2026-12-25), waits for the owner: the actor of a unit that walks by `URTSUnitMovement` follows its true place every 0.25 s (`warlords.ActorEvery`, 0 = every frame); rules read `UWarBody::Place()`/`Facing()`, the picture and the selection rings read the true place (dossier, step 3b). 1,600 units on the march, machine busy with other sessions, two pairs of runs: game thread 80 and 44 ms a frame before, 33.5 and 34.4 after; the same army standing takes 29 to 34 ms, so a march costs no more than standing. Not measured on a quiet machine. Next: dossier steps 4 and 5 (work only for what changed, rules spread over frames). Nobody watched it on a screen. Not reviewed by an independent critic. `/tmp` on pc-gamer (tmpfs, 16 GB) was full of scratch files of other sessions during this task.
- T276 in review (2026-12-24), waits for the owner: a group sent to a place stands in rows by kind of unit (`WarFormation`: fighters in front, shooters behind, casters, siege and builders last, riders on the wings), and on a nav mesh a unit takes its own steps in `URTSUnitMovement` while the engine sleeps for it (`warlords.OwnWalking 0` to compare). 1,600 units on the march, on a machine about twice as slow as usual: game thread 153 ms with the engine's walking, 66 to 80 with ours; half of what is left is writing the place to the actor every frame. Next: the actor follows a few times a second (dossier, step 3b); one path for a group; the other seven shapes. `Warlords.Game.Computer.Match` ends or not depending on small changes of movement (see the task): the computer player needs a look. Nobody watched it on a screen. Not reviewed by an independent critic.
- T271 in review (2026-12-24), waits for the owner: a unit that stands still gets no engine tick (`URTSUnitMovement`, `warlords.SleepingUnits 0` to compare). 1,600 units fighting: 14.7 ms a frame, 68 frames a second, in one run with a nearly free processor; the engine's cost for units fell 4.2 to 4.5 times. Nobody watched a battle on a screen yet: the owner should. Next: our own walking with formations by kind of unit (dossier, step 3). Not reviewed by an independent critic.
- T264 in review (2026-12-24), waits for the owner: cheap speed fixes of the rules and the way to 1,600 units at 60 frames a second (owner's goal: eight players). Combat costs 2 to 2.6 times less (choosing a target was the cost); `time_battle.sh` now has a column for each of our systems (`WAR_TIME`) and a part `still` that showed two thirds of a frame is the engine ticking units, seven of eight of them standing. Next steps, in order, in the dossier ("Reaching 1,600 units at 60 frames a second"): standing units sleep, a march in the timing, our own walking. Do not run GPU checks while several editors are open: the driver reset twice. Not reviewed by an independent critic.
- T260 in review (2026-12-24), waits for the owner: dossier on our game in Unreal 5.9, in the Hub at `/knowledge/unreal-engine-dossier` (`content/knowledge/unreal-engine-dossier.md`): how the engine works, measured limits, the reference games, sixteen findings and an order of work. New `unreal/scripts/time_battle.sh` times a battle (400 units 11 to 15 ms a frame, 800 units 18 ms, 1,600 units 32 ms on this PC; the game thread is the limit, not triangles). The owner has five decisions to take at its end; network traffic and a packaged build are still unmeasured. No game code changed. Not reviewed by an independent critic.
- T246 complete (2026-12-24), approved by the owner: Daemon final concept from option A (VA05), strict front with big wings and empty hands, and the battle with all three in the air. Not reviewed by an independent critic.
- T247 in review (2026-12-24), waits for the owner: realistic Citadel level 1. The owner drew the four sides in Gemini with the kit in `art/concepts/dwarves/citadel/fortress/banana/` (`views/body` v003, approved by sending); Tripo model in review (`model/body` v002, VA02): shapes right, stone missing on the lower walls of the yard, to fix in the light model. A second set came for level 1: concept approved (`concept/character` v005, VA06), sides `views/body` v004 (VA04) wait for a new left and right, which did not fit the front. Pictures the owner sends are approved: add, approve, start the model. The old Citadel stays in the game. Not reviewed by an independent critic.
- T245 in review (2026-12-24), waits for the owner: Citadel levels in blocks, `concept/levels` v002 (VA02): 3 is wide and low with a crown of posts, 4 tall under great domes, 5 raised to follow; 1 and 2 as before. Replaces the level plan of T236; the realistic level 1 still waits there. Not reviewed by an independent critic.
- T244 complete (2026-12-24), accepted by the owner: Daemon option A always in the air, as in WBC2 (VA04): level flight, wind-up and whip strike. A pose study in simple 3D made from the approved sheet, because Codex has no image quota until 19:02 and Antigravity until 2026-12-31. The final drawing is T246. Not reviewed by an independent critic.
- T243 complete (2026-12-24): the Hub shows every WBC2 level of the buildings that grow (main bases 1 to 5, Eyrie and Summoning Tower 1 to 3, mines) on the building card, in the Flow, on the art page and in Art compare. The art stays one record per building. Not reviewed by an independent critic.
- T242 in review (2026-12-24), waits for the owner: Dwarf Berserker animated after WBC2 (ADJX): walk (100 cm/s, his balance speed), jog (200 cm/s), idle, attack (three cuts, hit on frame 22), idle-clash and death, all v001 (VA01). Next, after the owner accepts: mark `animation`, then step 9, Unreal, where he also joins L_TerrainLook (`art/models/dwarves/dwarf-berserker/animation/README.md`).
- T236 in review (2026-12-24), waits for the owner: the Citadel goes back to the concept, realistic as War for Westeros. The owner refused VA04 and VA05: round forge and quarters with metal, no wall towers, more dwarven, and a plan for levels 1 to 5. The five levels in blocks are in the Hub (`concept/levels` v001, VA01). The realistic level 1 is not drawn: `agy` is out of pictures until 2026-12-31 and Codex until 19:02; prompt in `art/concepts/dwarves/citadel/fortress/level-1-prompt.txt`. The approved v002 and the model in the game stay.
- T241 in review (2026-12-24), waits for the owner: battle picture of Daemon option A (VA03), a montage of existing pictures because Codex has no image quota until 19:02 and Antigravity until 2026-12-31. Hub fix: one approved option is enough for the step "Three options", so the Flow no longer asks for three concepts again. Not reviewed by an independent critic.
- T239 complete (2026-12-24): Daemon option A with bigger wings (VA02), approved by the owner.
- T232 blocked (2026-12-24): Daemon options, partly done. The sheets of A Fiel (VA01) and C Moderna (VC01), by Nano Banana, are in the Hub; the sheet of B and the three battle pictures are missing. Antigravity has no image quota until 2026-12-31; Codex is back at 19:02. Prompts in `art/concepts/daemons/daemon/`, next steps in `tasks/T232-daemon-options.md`.
- T233 complete (2026-12-24): the three concepts of a unit or building have fixed roles: A Fiel, B Nosso estilo, C Moderna, all checked against a list of the details of the WBC2 original ("The three options" in `art/pipeline/README.md`). No picture made with it yet. Not reviewed by an independent critic.
- T253 complete (2026-12-24): the Pyramid is in Common, with the quest buildings, and starts the art flow; WBC2 has no quest for it. Rebuild `buildings.json` and the icons on other machines. Not started yet. Not reviewed by an independent critic.
- T240 complete (2026-12-24): Wall of Thorns, Black Portal and Circle of Power are in Common, in "Summoned buildings" with the Wall of Ice, and start the art flow. The extractor had skipped them (old record format, `reverse-engineering/notes/buildings.md`); rebuild `buildings.json` and the icons on other machines. None was started yet. Not reviewed by an independent critic.
- T238 complete (2026-12-24): the Wall of Ice (summoned by Ice magic) is in Common and starts the art flow. Not started yet. Not reviewed by an independent critic.
- T237 complete (2026-12-24): Clay, Stone and Iron Guardian (golems in the WBC2 data, but not the Dark Dwarf units) are in Common and the Spider Eggs in Dark Elves; all start the art flow. None was started yet. Not reviewed by an independent critic.
- T234 complete (2026-12-24): Shrine and Mausoleum (quest buildings) are in Common and start the art flow. Also fixed a Hub bug: the Flow panel of an open page did not show new versions until a reload, the real cause of the unstable `flow.spec.js`. Not reviewed by an independent critic.
- T231 complete (2026-12-24): the four mines (Gold Mine, Quarry, Ore Mine, Crystal Mine) are in Common and start the art flow like any building. For a mine the construction stages show a razed mine coming back ("Buildings" in `art/pipeline/README.md`). None was started yet. Not reviewed by an independent critic.
- T263 retired (2026-12-24): quiet dark conifers, tried in a test map and refused by the owner, who is studying a new map layout first. Scripts stay on `claude/T263-quiet-trees`. The next look test must run with the match screen (`WarGameMode`).
- T235 complete (2026-12-24), merged at the owner's word. The owner likes the ground, but still finds the trees bad, so T263 replaces them. Tree shadows no longer flash, also at rest (virtual shadow maps off, plain ones on; the first fix was not enough), and leaves blink less than half as much; at 4K the start view went from 14 to 11 ms and the closed woods from 24 to 19.5 (`unreal/NOTES.md`). Other checkouts need `Content/Warlords/Trees` and `Maps/L_TerrainLook.umap` from the primary one.
- T230 complete (2026-12-24), tested and accepted by the owner: ground, light and team colour of L_TerrainLook after War for Westeros (values in `unreal/NOTES.md`), still grass, no houses or cherry trees, and 20 each of six dwarfs, with Crossbow, Smith, RuneLord and Lord new in Unreal. The Berserker follows when he has clips.
- T229 complete (2026-12-24): buildings have the same Hub flow as units. Every building page has "Create three concepts", the art form asks unit or building, and the runs follow the Dwarf Citadel ("Buildings" in `art/pipeline/README.md`). No building was started from it yet. Not reviewed by an independent critic.
- T178 complete (2026-12-24), tested and accepted by the owner, on the same map as the Citadel: closed woods and open groves in L_TerrainLook with new trees (also pines, cherries and beeches from Quixel Megaplants), units stop at the edge of a wood, tree shadows stay whole while the camera moves, and the key that selects all units on screen works again (broken since T151).
- T226 complete (2026-12-24), approved by the owner: Human Peasant final concept (VA02) from option A, with more blue on shoulders and skirt.
- T223 complete (2026-12-24): three Human Peasant options; the owner picked A, Mão da Aldeia (VA01). The proposed look of the race is in the task.
- T225 complete (2026-12-24): Minotaur final concept (VA02), approved by the owner.
- T224 complete (2026-12-24): three Minotaur options; the owner picked A, Corrente e Lã (VA01). The proposed look of the race is in the task; `style.json` comes from the approved concept.
- T219 in review (2026-12-24), waits for the owner: Dwarf Lord animated after WBC2 (ADGX): walk, jog (201 cm/s, his balance speed is 200), idle, attack (hit on frame 24), idle-lean and death, all v001 (VA01), and `rig/body` v002 (VA02) with an extra bone `weapon_r` for the poleaxe (24 bones, shared skeleton unchanged). Next, after the owner accepts: approve the rig v002 with them, mark `animation`, then step 9, Unreal; test `weapon_r` there (`art/models/dwarves/dwarf-lord/animation/README.md`).
- T228 complete (2026-12-24), accepted by the owner: Dwarf Berserker joined and rigged, `model/assembled` and `rig/body` v001 (both VA01), 5,844 triangles, 23 shared bones, a blade on each forearm.
- T227 complete (2026-12-24), accepted by the owner: Dwarf Berserker in 3D (all VA01), high detail body, helmet and blade and a light set of 5,938 triangles, without a head inside the closed helmet.
- T222 complete (2026-12-24), accepted by the owner: Dwarf Berserker T-pose body, closed helmet and forearm blade, each from four sides (all VA01).
- T221 complete (2026-12-24), accepted by the owner: Dwarf Berserker final concept from option A, Espinho de Ferro, `concept/character` v002 (VA02).
- T220 complete (2026-12-24): three Dwarf Berserker options; the owner picked A, Espinho de Ferro (VA01).
- T218 in review (2026-12-24), waits for the owner: RuneLord moves as in WBC2 (ADOX), as the owner asked after T216: staff low at his side, two-handed cast, sweep on the ground, and a death where the staff flies off; `animation/*` v002 and `rig/body` v002 (all VA02), with an extra bone `weapon_r` for the staff (24 bones, shared skeleton unchanged). Next, after the owner accepts: mark `animation`, then step 9, Unreal; test `weapon_r` there and draw the spell at `release` (`art/models/dwarves/runelord/animation/README.md`).
- T217 in review (2026-12-24), waits for the owner: Dwarven Smith animated after WBC2 (ADBX): walk, jog (200 cm/s, his balance speed), idle, attack (hit on frame 16), idle-inspect and death, all v001 (VA01). Next, after the owner accepts: mark `animation`, then step 9, Unreal, where he can replace the stand-in builders of the Citadel (T183, T199); no clip for building work: the owner said to follow WBC2, where the builder disappears while he builds (`art/models/dwarves/dwarven-smith/animation/README.md`).
- T214 complete (2026-12-24), accepted by the owner: RuneLord joined and rigged, `model/assembled` and `rig/body` v001 (both VA01), 5,954 triangles, 23 shared bones, staff in the right hand.
- T213 complete (2026-12-24), accepted by the owner: Dwarven Smith joined and rigged, `model/assembled` and `rig/body` v001 (both VA01), 5,973 triangles, 23 shared bones, a hammer in each hand.
- T215 in review (2026-12-24), waits for the owner: Dwarf Crossbow animated after WBC2 (ADMX): walk, jog (200 cm/s, his balance speed), idle, attack (release on frame 17), idle-inspect and death, all v001 (VB01). Next, after the owner accepts: mark `animation`, then step 9, Unreal; the engine draws the bolt at `release` (`art/models/dwarves/dwarf-crossbow/animation/README.md`).
- T212 complete (2026-12-24), accepted by the owner: Dwarf Lord joined and rigged, `model/assembled` and `rig/body` v001 (both VA01), 5,991 triangles, 23 shared bones. Shared code for step 7 of other units: `art/pipeline/tools/join_unit.py`.
- T210 complete (2026-12-24), accepted by the owner: Dwarf Lord in 3D (all VA01), high detail body, helm and poleaxe and a light set of 5,916 triangles.
- T211 complete (2026-12-24), accepted by the owner: RuneLord in 3D (all VA01), high detail body and staff and a light set of 5,874 triangles.
- T209 complete (2026-12-24), accepted by the owner: Dwarf Lord poleaxe with a double blade, `views/poleaxe` v002 (VA02). The concept pictures still show one blade.
- T207 complete (2026-12-24), accepted by the owner: Dwarf Crossbow joined and rigged, `model/assembled` and `rig/body` v001 (both VB01), 5,978 triangles, 23 shared bones.
- T203 complete (2026-12-24), accepted by the owner: Dwarf Crossbow in 3D, high detail pieces and `model/light` v001 (5,855 triangles), all VB01. The light body is reduced from the high model by script, not by Tripo Smart Low Poly.
- T196 in review (2026-12-24), waits for the owner: calm walk for the Dwarf Runner, `animation/walk` v003, head up, 82 cm/s, already in Unreal. Captured heads lean 18 to 45 degrees too far forward on our skeleton: use `head=` in `Mocap`.
- T197 in review (2026-12-24), waits for the owner: the Dwarf Infantry has no hat in the game, rig v007 and all clips. `concept/character` v006 and `animation/get-up` v002 wait for approval; then link the old versions that fit and mark the steps again. Its jog bends the head like the old Runner walk did.
- T204 complete (2026-12-24), accepted by the owner: Dwarf Lord T-pose body, helm and poleaxe with four sides of each.
- T191 complete (2026-12-24), sprint approved, the slower run replaced in T196: the Dwarf Runner has two captured runs, animation/walk v002 (244 cm/s) and animation/sprint v001 (411 cm/s for the 400 of his balance speed), already in Unreal. Every unit in the game follows the speed rule. Shared code: `art/pipeline/tools/captured.py`.
- T189 complete (2026-12-23), jog approved by the owner. **Speed rule**: every unit has two ways to move and one fits its balance speed (`movement` in `content/art/unit-standard.json`; "Check animations" in the Hub's Art flow page). Dwarf Infantry has animation/jog v001 at 200 cm/s and Unreal picks walk or run by speed. Not reviewed by an independent critic.
- T192 complete (2026-12-24): the owner chose the Dwarf Infantry without the hat; done in T197.
- T194 complete (2026-12-24). **Version codes**: every art version that comes from an option has an id with its letter, like VA02 (owner's request); the Hub and `art-cli.js codes <race> <unit>` show it, folders stay vNNN. Rule in `art/pipeline/README.md`, section 1. Always give `--from`. `hub/e2e/flow.spec.js` (first test) fails now and then on main too: it waits 15 s for the page's 10 s poll.
- T190 in review (2026-12-23), waits for the owner: Dwarven Smith `concept/option-a` v002, two short hammers as the owner asked. After the approval, the game picture of `concept/character` v003 (T187) still shows one hammer and must be made again.
- T198 complete (2026-12-24), accepted by the owner: Dwarf Crossbow body in T-pose, hat, quiver and crossbow apart, with four sides of each.
- T184 complete (2026-12-23). Hub Flow buttons need no pairing code on the home network (`HUB_PAIRING=off` in the service; owner is the only user). Do not expose the Hub to the internet.
- T206 complete (2026-12-24), accepted by the owner: Dwarven Smith in 3D (all VA01), high detail body, cap, hammer and tongs and a light set of 5,834 triangles.
- T176 complete (2026-12-23). **Flow** at /production/flow: Hub buttons open Claude chats through Orca, one per stage from three concepts to animation, for any unit of any race. Rules for these runs: "Runs from the Hub" in agents/profiles/claude-manual.md. No real art stage was started from it yet. Not reviewed by an independent critic.
- T175 complete (2026-12-23). Hub designed for the phone first: short header, bottom bar, cards, 44 px targets; `hub/e2e/mobile.spec.js` keeps it.
- T174 complete (2026-12-23). Hub sends light copies of pictures and models (made once in `hub/cache/`) and lets the browser keep them: an opened unit page went from 42.8 MB to 1.3 MB, near zero the second time. "Original quality" in the 3D view loads the full model. Run `npm ci` in hub/ after pulling.
- T199 in review by the owner (2026-12-24). The Citadel stands in `L_TerrainLook` in Unreal in the place of the stand-in castle and is built piece by piece from one number (key 3 in Play); fire, window light and chimney smoke move; units walk round it. Builders come when the Smith has his light model. `art/models/dwarves/citadel/faces.py` checks that no face looks inwards: Blender hid beams turned inside out that Unreal showed as holes.
- T183 complete (2026-12-24), approved by the owner. Citadel level 1 in 3D (`art/models/dwarves/citadel/`): scanned bricks on a cone, 11,632 triangles, stages and construction film with Dwarven Smiths as the builders (a stand-in from the approved concept; replace it when the Smith has his model). Unreal is T199.
- T173 complete (2026-12-23). Hub: options have names (`art-cli.js title`), buildings follow their own eight steps (`content/art/building-standard.json`) and join Art compare. Citadel level 1: concept, four sides and both construction stages in brick (v002) approved by the owner.
- T171 complete (2026-12-23). Dwarf Citadel level 1, the first building: three options in the Hub and a scale guide from the game camera (14 m wide). The owner chose A, Barro e Ferro, and approved the size.
- T170 complete (2026-12-23), approved by the owner and merged: lighter unit movement in Unreal (`RTSUnitMovement`): nav mesh walking and a light push between units. Crossing groups no longer jam.
- T163 complete (2026-12-23), approved by the owner and merged: no flicker while zooming in Unreal. The camera is placed before the engine takes its place for the frame (one frame of sky per wheel step before), and motion blur is off.
- T151 complete (2026-12-23), approved by the owner and merged: units are animated on the GPU, each in its own time. 300 units: standing 32.7 to 11.9 ms, walking 70.2 to 23.2 ms. New unit models must be added to unreal/scripts/ue/gpu_units.py.
- T156 complete (2026-12-23), approved by the owner and merged: selected units get thin rings on the ground that merge, as in War for Westeros; no text.
- T146 complete (2026-12-23), approved by the owner and merged: L_TerrainLook with eight grounds (meadow, forest, desert, snow, swamp, lake, black soil, trails), grass in the wind, units lit from the camera side. Walk jump and blinking shadows fixed after the owner's Play test. 10 ms with 40 units, 32 ms with 300 (bone animation is the bottleneck, see T151). Free Megascans wait for the owner's Epic login.
- T143 complete (2026-12-23), approved by the owner and merged: perspective camera with rotation, plus a test scene. The owner chose 38 degrees; a list in the game switches between 32 and 38.
- T186 complete (2026-12-23). Texture limit in the unit standard (owner): 2048 for colour, 1024 for normal and ORM; checked by the audit, the Hub and the importer. Tested a richer model at the closest zoom: works as a nearer LOD, not in the game (unreal/NOTES.md). The owner decided: common units keep only the light model, the high detail one is for heroes.
- T180 complete (2026-12-23), approved by the owner. The old Dwarf Infantry and the Skeletons are out of Unreal; only units inside the standard enter the game. Test keys in Play: 1 attacks, 2 dies and gets up after two seconds; units stretch now and then; camera presets are on 9 and 0. New clip animation/get-up v001.
- T185 in review (2026-12-23). Dwarf Infantry attack v002 from captured motion, get-up v001, and the unit in Unreal: 5,784 triangles near, 317 far, in L_TerrainLook beside the Runners; test keys 1 and 2 work. The owner approved the attack; the jog came with T189. Next: owner sees it in the game (step 10).
- T182 complete (2026-12-23). Dwarf Infantry walk v002 and death v002 from free motion capture (art/pipeline/mocap/, tool art/pipeline/tools/mocap.py): shoulders swing, he falls on his back with axe and shield in hand. Pending before any release: name the 100STYLE Dataset (CC BY 4.0) in the game credits.
- T179 complete (2026-12-23). Dwarf Infantry animated after WBC2 (ADIX): walk, idle, attack, idle-shield, death v001. The nine old test animation slots were removed from the Hub at the owner's request (in the media trash).
- T168 complete (2026-12-23), approved by the owner. Dwarf Infantry tier 1 joined and rigged: model/assembled v005 and rig/body v006, one mesh, one texture set, 5,784 triangles; second round fixed eyes, hat, holes and elbow after the owner's review. The shared humanoid skeleton (23 bones, no fingers) is art/pipeline/skeletons/humanoid.json with art/pipeline/tools/humanoid_rig.py. Sizes: 1.40 m, axe 0.50, shield 0.62 of it.
- T177 complete (2026-12-23), approved by the owner: the Runner has all ten art steps. Dwarf Runner in Unreal, the first unit inside the unit standard: 5,477 triangles near, 382 far, drawn on the GPU (unreal/units/, import_light_unit.py). The audit and the Hub now also check the GPU drawing.
- T172 complete (2026-12-23), approved by the owner. Dwarf Runner animated after WBC2 (ADSX): run, attack, idle, idle-stretch, death v001, rig/body v002 with closed fists.
- T169 complete (2026-12-23), approved by the owner. Dwarf Runner joined and rigged: model/assembled and rig/body v001, 23 shared bones of T168.
- T166 complete (2026-12-23), approved by the owner. Light Dwarf Runner: model/light v001, 5,477 triangles, built by art/models/dwarves/dwarf-runner/light/.
- T164 done (2026-12-23). High detail Tripo models of the Dwarf Runner: model/body, model/satchel, model/rope v001. The owner allowed its 3D to start beside the Infantry. Approved by the owner. Next: the light model (T166).
- T161 complete (2026-12-23), approved by the owner. Dwarf Runner concept/character v002, T-pose body, satchel, rope and their four views.
- T159 complete (2026-12-23). **Race art style**: `content/art/dwarves/style.json` (from the approved Dwarf Infantry) shows on `/races/dwarves` with the approved units; `art-cli.js style <race>` prints it for prompts. Dwarf Runner has three options (concept/option-a, b, c) in the Hub; the owner approved option A.
- T167 complete (2026-12-23). **Art compare** at /production/art/compare: one to four items (WBC2, 3D, concept, views, in game, animation) over the whole screen, kept in the address. Open 3D view and Compare on a card use the same large dialog; Compare shows only 3D, picture or in game. The menu has one Art group. Not reviewed by an independent critic.
- T157 complete (2026-12-23). The Art steps checklist on the unit page starts closed like the other sections; See the steps opens it.
- T155 complete (2026-12-23). **Art flow**: ten art steps every unit follows (`content/art/unit-standard.json`, `art/pipeline/README.md` section 0). The Hub shows "2 of 10" per unit, a checklist at the end of the unit page and closed sections; agents use `art-cli.js step`. Not reviewed by an independent critic.
- T165 complete (2026-12-23), approved by the owner. Light Dwarf Infantry, tier 1: model/light v001, 5,940 triangles (limit 6,000), built by art/models/dwarves/dwarf-infantry/light/. Tier 2 is on hold (owner). Next: step 7: join, one texture, rig (T168).
- T162 complete (2026-12-23), approved by the owner in the Hub. High detail models of the new Dwarf Infantry (Tripo multiview): model/body v005, model/helmet v002 (inside must be hollowed), model/axe v002, model/shield v002. views/axe-t2 v002 fixes swapped sides.
- **3D may start with the Dwarf Infantry**, following the art steps (owner, 2026-12-23). Other units wait for it. Team colour and terrain are still open.
- T145 in review (2026-12-23): the owner chose the dwarf with the sheepskin hat. `concept/character` v005 (master front without gear, 2048 px) and `concept/option-e1` v002 (game views, axe and shield, battle) wait for approval in the Hub. The hold on 3D is over (T155). Always three options first; Claude may run `codex exec` for images only.
- T153 in review (2026-12-23). Unit standard: the steps every unit follows (`content/art/unit-standard.json`), an audit of the units in Unreal and Hub warnings on Home, the art pages and /production/unit-standard. Both units in the game fail it today (Dwarf 25k triangles in 4 meshes, Skeleton 80k). Limits are proposals until T151 tests a light Dwarf. The new Dwarf 3D (T145) can follow it.
- T139 complete (2026-12-23). Lord v001, Runner v001 and Smith v002 await owner review in the Hub. Smith retains the extra blue sash from the preview (soft_fail). Next planned concepts are Titan, Griffon, Ballista and Battering Ram.
- T160 complete (2026-12-23), approved by the owner. Four-side views of the Dwarf Infantry tier-2 gear: views/helmet-t2 v001 and views/axe-t2 v001. Tier-2 3D waits with the rest.
- T158 complete (2026-12-23), approved by the owner in the Hub. Dwarf Infantry tier-2 concepts redone in the new look: concept/helmet-t2 v002 and concept/axe-t2 v002.
- T154 complete (2026-12-23), approved by the owner in the Hub. Dwarf Infantry sheepskin hat (concept/helmet v002), T-pose (concept/body v002) and four-side views of body, hat, axe and shield are done. The shield is bent like a roof tile (owner; views/shield v004, depth 12% of the height). Next: 3D once the other chat has finished. No 3D before that.
- T152 complete (2026-12-23). The owner approved Dwarf Infantry concept/character v005. Its axe and shield are concept/axe v002, concept/shield v002 and views/shield v002 (front, back), in Hub review. Helmet, tier-2 gear and all 3D still follow the old look.
- T150 complete (2026-12-23): Full unit is a summary (WBC2, concept, assembled 3D, each with its in-game picture), every whole-unit concept shares one card, the T-pose moved to Views, D/E/F/E1 split in sheet and in-game (character v004 and v005 show the E1 scene), body model has a GLB (v004), assembled v003 has a 38-degree shot and film from Unreal (art/pipeline/tools/ue_in_game_shot.py).
- T149 complete (2026-12-23). Art cards show one short line; everything else recorded is behind Details.
- T148 complete (2026-12-23). Genealogy canvas at /production/art/<race>/<unit>/tree: version cards joined by what each was made from, with approve, request and delete; replaces the History list. Versions record `sources` (`art-cli.js add --from`, `link`; rule in content/AGENTS.md); Dwarf Infantry and Skeleton are filled in. Next, when the owner asks: step 2 branch from a card with a request, step 3 combine parts of different branches.
- T147 complete (2026-12-23). The unit art page has one card per item: gear tiers (`-t2`) and Tripo takes join it, the latest version shows and a Version dropdown reaches the rest (replaces the T140 pair). Full unit holds the character and assembled model once; Views show every picture. Dwarf axe, helmet and shield views (Blender renders) are in review; the shield back is wrong. The overview still counts slots, not cards.
- T141 complete (2026-12-23). Dwarf Infantry has four more attacks (AttackDiagonal, AttackBackhand, AttackLeap, AttackShieldBash; make_attack_variants.py), interchangeable with Attack: 29 frames, hit on 14, Idle start and end. clips.json lists them with weights in sets.melee; no engine draws from it yet. verify.py 265 checks. Hub versions wait for the owner's approval. The Unreal export (T134) needs the new actions.
- T140 complete (2026-12-22). The unit art page shows a version waiting for review beside the approved one, in each slot and in Full unit, with the approve button under it; a newer hard_fail version stays in History.
- T137 complete (2026-12-22). Dwarf Infantry holds its gear: haft inside the closed right hand in every action, shield on the bracer near the wrist, no gear through the body in Idle, Walk and Attack (make_hold.py, contact.py; verify.py 143 checks). New Hub versions wait for the owner's approval: assembled v003, assembled-t2 v002, rig v003, attack v003, attack-t2 v003, walk v003. T134 must export the model again.
- T135 complete (2026-12-22). WBC2 reference sheet per unit (144, outside git), sprite shadow decoding fixed, Dwarf style guide in art/pipeline/styles/dwarves.md, method in art/pipeline/README.md, first character concepts (Dwarf Crossbow, Runelord, Dwarf Berserker). Style approved by the owner; Crossbow and Runelord redone as v002 with our own rune set; the three concepts are in the Hub in review (owner: merge concepts unapproved and continue). Next: other Dwarves in batches of 3-4.
- T132 complete (2026-12-22). Dwarf Infantry Attack is now a 1.2 s one-handed axe chop keyed by make_attack.py from the Idle frame-1 pose (hit on frame 14, feet planted, shield steady, chains with Idle); clips.json gives frames and the hit event (format in art/pipeline/README.md, "Clip data"). Tripo text_to_motion take rejected (kept as AttackTripo); slash kept as AttackSlash. verify.py 108 checks pass. Blender MCP configured in .mcp.json (blender-mcp 2.0.0); live link to a GUI Blender not yet tested. Owner approved the motion. Next: engine swap on upgrade and clip events in the game (after T126).
- T130 complete (2026-12-22). Dwarf Infantry in art/models/dwarves/dwarf-infantry/: one rigged body (Walk, Attack, Idle) with helmet, axe and shield on bone sockets; gear-tiers.json maps armor/weapon level to gear; apply_tier.py swaps tiers; verify.py (85 checks) passes. Tier-2 helmet and axe made in Tripo. Owner approved the previews. Next: one-handed attack clip, engine swap on upgrade (after T126).

- T128 complete (2026-12-22). Unit art standard concept → Tripo → Blender → Unreal in art/pipeline/README.md; Dwarf Infantry pilot (T-pose body, separate axe, helmet, shield; Smart Mesh P2 quads; UE5-named rig; walk clip) in art/pipeline/pilot-dwarf-infantry.md. Heavy Tripo files stay outside git in ~/Projects/warlords-media/ (owner: not versioned). Next: T129 Hub art versions.
- T129 complete (2026-12-22). Hub art pipeline at /production/art: per-unit slots (concept, views, model, rig, animation) with immutable versions, approve pointer, verdicts, requests, history and compare; manifests in content/art/, heavy files in ~/Projects/warlords-media/art/; agents use hub/server/art-cli.js. Dwarf Infantry and Skeleton imported. Open: requests do not create feedback items yet; model compare has no shared camera. Next: T130 Dwarf Infantry gear on sockets.
- T131 complete (2026-12-22). Art links to catalog units by id, unitId or same name (adix shows dwarf-infantry art); duplicates refused; delete version/slot/unit to warlords-media/.trash; Full unit section with the WBC2 portrait, assembled model (art/pipeline/tools/assemble_unit.py) and Compare with WBC2. Dwarf Infantry model/assembled v001 approved, walk v002 with gear in review. Next: T130 Dwarf Infantry gear on sockets.
- T133 complete (2026-12-22). Hub art for Dwarf Infantry shows the T130 tiers: model/assembled v002 (tier 1) and assembled-t2 with 3D GLBs (art/pipeline/tools/export_tier_glb.py, files in warlords-media/dwarves/dwarf-infantry/tiers/), tier-2 helmet and axe, T130 rig blend, attacks per tier in review until T132.
- T136 complete (2026-12-22). Hub art has the T132 one-handed attack (attack v002, attack-t2 v002, waiting for the owner's approval in the Hub); animation cards lead with the video.

- T127 complete. Forest Tower Tripo inputs and source guidance are in art/concepts/forest-tower/tripo/. Four matched views verified locally. Tripo generation remains untested.

- T125 complete. Skeleton proportions corrected, 20-bone rig and Walk, Attack and Death saved in art/models/undead/skeleton/skeleton.blend. See README.md for playback and verify.py for checks. Next, verify scale and export requirements before Godot integration. Files removed on 2026-12-24 at the owner's request (last in git at 13a6511); the balance stays.

- T124 complete. Editable Skeleton V3 and four Cycles renders are in art/models/undead/skeleton/. Provisional height 1.80 m. Next, validate the in-game projection before retopology and rigging. Files removed on 2026-12-24 at the owner's request (last in git at 13a6511); the balance stays.

- T123 complete. Skeleton now wears a weathered kettle helmet and carries a Swiss shield and worn sword. Local comparison updated. Keep the original 46 px projection as a blockout reference.

- T122 complete. Revised Undead concepts and scale.md supersede T121. Local comparisons are in reverse-engineering/extracted/undead-study/undead.pdf. Next, match the Skeleton blockout to the Pikeman projection.

- T121 (2026-12-22) complete. Skeleton, Liche and DragonLiche modeling sheets are in `art/concepts/undead/`. Suggested next step is a Skeleton blockout in Blender.

- **GitHub origin** (2026-12-14): Warlords history is published at
  https://github.com/AlexandreSkal/warlords_remake. The gaming PC tracks
  `origin/main` and can push over SSH.
- **Reverse engineering of the reference game (WBC2)** is set up and most
  game data is extracted. Everything regenerates from `game-files/wbc2/`
  with the commands in `reverse-engineering/README.md`. Generated data lives
  in `reverse-engineering/extracted/` (gitignored, ~700 MB).
- **Hub** (`hub/`, Node, port 5173) runs as the systemd user service
  `warlords-hub` (enabled; starts with the owner's login session). It shows design content (`content/`) and
  the WBC2 reference tables with icons. Comments are saved as files in
  `content/feedback/`; Update starts a Codex headless run on the pending
  comments (T001, T075); changes are left uncommitted for the owner.
- **Multi-agent workflow:** profile-2 since 2026-12-14. Codex coordinates,
  implements and reviews. Claude works only in sessions the owner opens by
  hand (`agents/profiles/claude-manual.md`), never by automatic fallback. The
  systemd user timer `warlords-codex` on pc-gamer starts
  `agents/runner/codex-coordinator.sh` hourly from 18:25 to 04:25; it ends
  at 05:00 every day and at 100% of the Codex limit, then continues on the
  next run.
- **Tasks:** done: T001, T002, T005-T009, T011-T022, T024-T030, T033, T036-T083, T084-T100, T101-T107, T112-T116, T118-T120.
  Queued 2026-12-18 (owner, balance and match plan): Hub track T098 (menu, done) -> T099 (safe editing, done) -> T100 (Balance/Mechanics/Attributes from
  WBC2, done); game track T102 (match start, done) -> T103 (mine attack, HP bars, done) -> T104
  (F1-F9 actions, Shift queue for every command, done); then T101 (sim reads
  Balance, done) -> T105 (day/night, done) -> T106 (grid, done) -> T107
  (elevation, done). Backlog, blocked: T108, T109, T111.
  Queued 2026-12-18 (owner, Claude): game track T112 (tower limit, done) -> T113
  (unlimited queue, repeat production, done) -> T114 (wall gates, done); reference track
  T115 (WBC2 UI, done) -> T116 (AoE2 DE reference, done); T117 (own UI layout)
  retired. Queued 2026-12-18 (owner, Claude, Q1-Q18): T118 (4-cell gates, done) and
  T119 (start screen, settings, Esc menu, camera on arrows, done) -> T120 (done, Classic UI:
  WBC2 layout on 1920x1080, letter hotkeys, card dialog; old HUD and F1-F9
  removed). T110 retired into T119.
  Retired 2026-12-14 (owner): T003, T010, T023, T031, T032, T034, T035.
  The Hub redesign and reference pairing cleanup are live on pc-gamer.
  Phase 2 started. The prototype supports conversion of mines for four resources, constructing the Human base, recruiting units and fighting the red opponent. Humans have Peasant-only mine staffing and construction. The red camp funds its own Knights and Black Mages. Each Palace trains Peasants and sustains its team. Owned structures take typed damage. The 216x216 map (T093) puts red about 120 units away and allows 60 seconds before red advances. Five Palace levels unlock advanced troops for both camps. Selection actions use WBC2 letters in the Classic UI (T120); digits select control groups. The contextual command panel supports stances and formations. Groups of up to 400 use multiple ranks. Opposing formations can share aligned two-lane gates. Phase 3 has the clickable minimap and fog of war for both teams. Control groups, an idle Peasant finder and minimap orders complete Phase 3.

## Done (milestones)

| Commit | What |
|---|---|
| T140 | Hub art shows the version waiting for review beside the approved one. |
| T141 | Four more Dwarf Infantry attacks to mix in a fight. |
| T147 | One card per item on the Hub art page, with a version dropdown. |
| T148 | Genealogy canvas for unit art in the Hub. |
| T149 | One short line on Hub art cards, the rest behind Details. |
| T150 | One concept card, a summary and in-game pictures on the Hub art page. |
| T152 | New Dwarf Infantry axe and shield concepts from the approved character. |
| T154 | Dwarf Infantry sheepskin hat, T-pose and four-side views. |
| T158 | Dwarf Infantry tier-2 axe and helmet concepts in the new look. |
| T160 | Dwarf Infantry tier-2 axe and helmet four-side views. |
| T162 | Dwarf Infantry high detail models: body, hat, axe, shield. |
| T165 | Dwarf Infantry light model, tier 1. |
| T166 | Dwarf Runner light model. |
| T168 | Dwarf Infantry joined, one texture; shared humanoid skeleton. |
| T169 | Dwarf Runner joined, one texture, shared skeleton. |
| T172 | Dwarf Runner clips after WBC2: run, attack, idle, stretch, death. |
| T177 | Dwarf Runner in Unreal; importer for light units; audit checks GPU drawing. |
| T196 | Calm walk for the Dwarf Runner, head up. |
| T197 | Dwarf Infantry without the hat, everywhere. |
| T191 | Two runs for the Dwarf Runner; captured motion shared between units. |
| T192 | Dwarf Infantry without the hat, a test. |
| T189 | Two ways to move per unit, checked against balance speed; Infantry jog. |
| T186 | Texture limit for units; test of a richer model up close. |
| T180 | Test keys for unit animations; old Dwarf Infantry and Skeletons removed from Unreal. |
| T179 | Dwarf Infantry clips after WBC2: walk, idle, attack, axe on shield, death. |
| T182 | Dwarf Infantry walk and death from motion capture; mocap tool for all humanoids. |
| T185 | Dwarf Infantry new attack and get-up; the unit in Unreal. |
| T137 | Dwarf Infantry closed hand on the axe, shield on the forearm, gear-against-body checks. |
| T136 | Hub art shows the T132 one-handed attack; video first in animation cards. |
| T133 | Hub art shows the T130 gear tiers (images, 3D, attacks, rig). |
| T131 | Art linked to catalog units by name, delete to trash, Full unit with assembled Dwarf Infantry and WBC2 compare. |
| T129 | Hub art pipeline per unit with versions, verdicts, requests, compare; art-cli; Dwarf Infantry and Skeleton imported. |
| T128 | Unit art standard for Tripo/Blender/UE5 with sources; Dwarf Infantry pilot in Tripo (9 runs), Blender preview tools. |
| T096 | Mage mana (40, regained 1/s), Ring of Fire, Resist Fire, Hand of Ice, Drain Mana on Q and Z; Black Mage kill mana; Sirian death blast. Cure left out. |
| T094 | Common temples: four neutral temples converted like mines, Archon, Dragon, Daemon and four Elementals for any race, ruins return after 240 s, red converts and trains there. |
| T093 | 216x216 map shifted east, red base mirrored about 120 units away, 96 mines, four temple sites, red troops muster by camp. |
| T097 | Hub `/world/etheria`: WBC2 campaign map, clickable provinces with bonus, tribute, rules, neighbours and starting races. |
| T092 | Hub Common race: temples and the units every race shares (Archon, Daemon, Dragon) leave the race rosters. |
| T120 | Classic UI is the only HUD: WBC2 layout on 1920x1080 (top bar, bottom-left hero/selection/3x3 block, open middle, minimap right), own art from content/ui/make_ui_art.py, B/W/K/S card dialogs with 6-slot queue, letter hotkeys replace F1-F9; scales below 1080p. |
| T119 | Start screen (Play, Settings, Quit); settings saved in user://settings.cfg (radius always/Alt, fullscreen, 16:9 resolution); Esc menu (Continue, Restart, Settings, Back); camera on arrows, screen edge and middle drag; WASD freed. |
| T118 | Gates 4 cells long, 1 deep: snap to the wall direction and replace 4 straight sections, R turns on free ground; 80 gold, 160 stone, 50 s. |
| T114 | One-cell gates on free ground or over own walls: own units pass, enemies must break them, lock with F1; price and size in content. |
| T113 | Recruit queue up to 99; per-type repeat (Ctrl+F-key/Ctrl+click) cycles in marked order; right-click or Backspace removes and refunds. WBC2 has a per-building Continuous Production box. |
| T116 | AoE2 DE reference: 446 units, 122 buildings, 473 techs, 62 civs from the .dat (genieutils-py); HUD regions from widgetui layouts; Hub Reference: AoE2 with WBC2 comparison. |
| T112 | No tower cap existed (gold income limits towers); every refused build now names its reason; unreachable sites no longer look valid. |
| T115 | Hub Reference > User interface: WBC2 screens captured with play_wbc2, labelled regions at 1024x768, hotkey table. |
| T107 | Three terrain heights with ramps and cliffs; slope speed x0.8/x1.2; ranged x1.2 from higher ground; three hills per side. |
| T106 | Map grid of 2-unit cells: buildings, mines, temples and trees fill cells, placement snaps, a one-cell gap passes one unit. |
| T105 | Day/night cycle (8/4 game minutes, editable) with WBC2 race Combat modifiers; WBC2 itself has no automatic cycle. |
| T101 | The simulation loads the 21 prototype units and conversion/repair/splash/terror parameters from content/balance and content/mechanics; unknown formats are refused. |
| T104 | Actions on F1-F9 with Tab pages, digits for control groups, mixed groups list every type, Shift queues spells and conversion, building repair. |
| T103 | Right-click attacks enemy mines (Shift queues it); HP bars hidden at full HP for units, buildings, mines and temples. |
| T102 | Matches start without a Palace; Hero and Peasants build several Palaces; Palaces convert (radius 15); start mines level 3; Hero radius 8 reaches all four; rings always drawn. |
| T100 | Hub Balance table for 144 WBC2 units, 25 mechanics and 33 attributes; unit rules must reference a mechanic. |
| T099 | Hub edits balance, mechanics and attributes files: versioned formats, shared validator, sha256 conflict check, backups, Pending changes page, content/AGENTS.md. |
| T098 | Hub menu: Game holds Races, Balance, Mechanics (ex-Systems) and Attributes; Studio keeps production tools. |
| 5b519c3 | T090 Mine conversion feedback shows observed rebuild time, including under fog. |
| 0a761ed | T089 Ground placement beneath fliers, cumulative wall costs and integer spacing. |
| 816e2c4 | T086 Dry mine income, resource caps, attacks, rebuilding and remembered mine state. |
| 573a5dc | T087 Human movement and sight by role, speed-aware gate spacing. |
| a0ac9d3 | T085 Eyrie, flying recruits, ranged pursuit and dragged walls verified after T082. |
| b702bc9 | T082 Hero and Palace mine conversion, passive income, staffing and fog-aware depletion verified in Godot. |
| T081 | Isolated scripted reference sessions with private Wine storage, display checks, hard-link protection and strict prefix scans. |
| T055 | Verified clean build, missing-library diagnostics, reset and 1080p demo. |
| T083 | Verified the WBC2 Human base: eight buildings and eleven units with reference prices and requirements. Red grows through the same tree. The Shrine is gone. |
| T080 | Verified Human towers from the WBC2 data: automatic fire, attack orders and a garrison of four. First step of the full Human base. |
| T079 | Verified wider camera, up to the whole map, and single orders for 400 units. |
| T078 | Verified Shift chains of build, move, gather and attack commands. |
| T077 | Verified rally flags for Palaces, barracks and shrines. |
| T076 | Verified Shift-queued movement routes with destination dots. |
| T075 | Hub Update runs Codex in a sandbox limited to the design content. Claude is never started. |
| T074 | Verified control groups for units and buildings, the group bar, the idle Peasant finder and minimap orders. |
| T073 | Verified fog of war: three ground states, remembered buildings and a red camp that scouts instead of cheating. |
| T072 | Verified clickable minimap, battlefield markers and camera navigation. |
| T071 | Verified opposing 50-unit armies at diagonal and single-file gates, including a blocked destination. |
| T070 | Verified simultaneous and staggered 50v50 crossings, late orders and a gate battle. |
| T069 | Verified 100-unit movement and gate passage, 50v50 combat, AI progression, revised prices and wider camera. |
| T068 | Verified contextual commands, group health, aggressive and defensive stances, line and column movement. |
| T067 | Require mouse and keyboard coverage for every building, upgrade and recruit in the Godot economy suite. |
| T066 | Verified held mouse clicks and advanced recruitment shortcuts on desktop. |
| T065 | Verified Palace upgrades, four unlocked recruits, removal of the neutral tower and expanded 72x72 map. |
| T064 | Verified Palace training, early red recovery, Human armor and damage, structure health and elimination. |
| T063 | Verified paid worker recovery, eastern camp relocation and a longer opening. |
| T062 | Verified Human roles, worker-built sites, separate team resources and autonomous recruitment. |
| T061 | Verified timed enemy attacks, retargeting, victory, defeat, draw and restart. |
| T060 | Stocked deposits block movement and spawning. Depletion restores passage. |
| T059 | Verified gathering, construction, both recruitment queues and reserved worker access. |
| T058 | Verified basic combat, damage feedback, death and reset in the simulation and desktop demo. |
| T057 | Verified collision avoidance and formation movement across 100 group orders and desktop input. |
| T056 | Phase 2 desktop controls and fixed-point unit movement verified. |
| T050 | Godot desktop startup verified. |
| T051 | Standalone fixed ticks and replay tests passed. |
| T052 | Validated JSON scenario and atomic loading. |
| T053 | Verified original 3D placeholders at 1080p. |
| T054 | Godot renders the C++ simulation through GDExtension. |
| T049 | Selected Godot 4 and planned the prototype foundation. |
| 476e700 | T048 compared RTS engines and proposed a scale test. |
| T033 merge | Safe orphan pairing report, idempotent removal and HTTP Host allowlist |
| T045 merge | WBC2 palette, accessible contrast, navigation icons and Hub branding |
| T009 merge | Codex sign-in and read-only CLI execution verified on pc-gamer |
| T041 merge | WBC2 race catalog with tiered buildings, linked recruits and recovery instructions |
| T046 merge | Serve the six approved brand SVG previews at /brand/ |
| T044 merge | Standalone heraldic Hub logo, mark, favicon and three variants |
| T043 merge | Home dashboard with pending actions, milestones, ready tasks and game counts |
| T042 merge | Game UI wireframe, six draft HUD records and per-element comments |
| T040 merge | Persistent Game and Studio navigation tree, merged race list and category routes |
| T022 merge | Systems pages and pure model functions (combat, progression, spells) |
| T019 merge | Building page with levels; race tech tree with tier rules |
| T020 merge | Heroes and Magic pages (10 page types) |
| T030 merge | Hub shell follow-ups: shared batch rule, redirects from routes.js |
| T018 merge | Hub shell: Game/Studio nav, Home, Race and Unit pages, feedback inbox, 307 redirects |
| T017 merge | Content in the v2 layout; migration script rewrites feedback targets |
| T015 merge | app.js split into router, page modules and shared components |
| T016 merge | Content schema v2 and validator (`npm run validate-content`) |
| T028/T029 merge | Unit and building sounds in the WBC2 reference |
| T014 merge | 140/144 manual rows matched (titans), dedupe by file stem |
| T013 merge | Reference polish: matched manual rows keep pages, mine levels, comparison picker; Codex UTF-8 rule |
| T008 merge | Hub Playwright e2e suite (`npm run test:e2e`), isolated from the real Claude CLI |
| T005 merge | Hub "Game structure" section: 22 knowledge pages, sanitised Markdown, comments on headings |
| T011 merge | Hub task board `/tasks`: Todo by user, Working, Open on top; Closed collapsed |
| T002 merge | Reference dedupe: one unit per code, races from Building.cfg, 128/144 manual rows matched, building levels |
| T001 merge | Hub Update button runs Claude Code headless (scoped tools, timeout, cooldown, logs in `hub/logs/`) |
| — | Hub runs as systemd user service `warlords-hub` (`hub/systemd/`) |
| a465263 | `.RLE` sprite decoder; icons for units, buildings, spell schools, heroes in the Hub |
| 097706e | Combat rules from code (melee, missile, damage, armor); hero classes/races/abilities/skills/items; Hub fixes |
| 82d4a54 + 91c1ce6 | Hub first version (built by Codex on branch `hub`, reviewed and merged) |
| f5da3eb | Buildings (`.bui`), tech tree (`Building.cfg`), spells |
| 97af2b6 | `.xcr` archive format + substitution cipher, CHM manuals, unit records |
| 6ed1832 | Workspace: Ghidra 12.2 + REA (MCP `rea`), folder layout |

Findings are in `reverse-engineering/notes/*.md` (one file per topic).

## Waiting on the owner

1. Open the firewall so the Hub is reachable on the LAN (needs sudo):
   `sudo ufw allow from 192.168.68.0/24 to any port 5173 proto tcp`
   Then open http://192.168.68.70:5173.
2. Optional: scoped NOPASSWD sudoers for `ufw`, `pacman`, `loginctl`
   (command was given in chat; do not store passwords anywhere).
3. Enable linger so the Hub starts at boot without a login session:
   `sudo loginctl enable-linger asantos`

## Next steps (suggested order)

No task is open. The owner should check on screen what the manual Claude
session could not (2026-12-17): the 216x216 map, the temples and their
creatures, the spell missiles and the Sirian blast.

Next: compare multiple match seeds and investigate unresolved missile modifiers.

Other backlog items

1. Resolve open RE points: `notes/combat.md` (÷4 condition, missile 1/6
   term, +0xa6 flags, per-unit bonus table) and `notes/heroes.md`
   (Command/Merchant formula conflict).
2. Show `combat.json` and `tech-tree.json` in the Hub (they are objects /
   nested, not flat tables).
3. Start Warlords' own design content (races, units, damage formulas) using
   the reference.
4. Blender MCP setup (not started).

## How to resume

1. Read `AGENTS.md`, then this file.
2. `git log --oneline -10` for recent changes.
3. For RE work, read the relevant `reverse-engineering/notes/*.md`.
4. For Hub work, read `hub/README.md`; run `npm test` in `hub/`.
