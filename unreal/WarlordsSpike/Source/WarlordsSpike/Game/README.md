# The game in C++

The rules of a match. The server decides; clients see what is replicated.

- `WarCatalog`: values from `content/`. No numbers of the game in code when a
  file can hold them; add a missing one to the fitting file there.
  A hero's skills and stats are worked out there from his attributes
  (`WorkOutHero`); ask `UnitType().Skill(...)`, never a fixed number.
- `WarSide`: stock, researches, army. `WarBody`: anything with a side and
  hits; `UWarUnit`, `Buildings/UWarBuilding` and `Economy/UWarMine` are bodies.
- `WarMatch`: the clock (steps of 0.05 s), orders, clicks, commands, news.
- `WarFormation`: where each unit of a group stands at the place it is sent to
  (rows by kind of unit, T276). `UWarMatch::Order` asks it.
  or in while it forms up: nine shapes (T713), chosen by the command `formation`. Values in `content/mechanics/formation.json`.
- `RTSUnitWay` (beside `RTSUnitMovement`): a short way round bodies the nav mesh does not know (T713). Walkers use it to pass solid
  units, `WarCombat::TakeSeat` to find a free place beside an enemy: who is behind goes to the flanks while the armies come on.
  At most eight searches a frame. `warlords.WayRound 0` switches off that of the walkers.
- `UWarMatch::TeachWay`: an idle unit makes way for its own side, all other
  standing units are solid (T325); `RTSUnitMovement` does it.
- Each mechanic is a `UWorldSubsystem` in its folder: `Economy/`, `Buildings/`,
  `Combat/`, `Computer/` (the AI). It registers in `Initialize` and works on
  `On(EWarPhase)`. Systems meet through `UWarMatch` and the bodies, and call
  each other's public functions; they do not reach inside.
- A step is three frames long at 60 a second. Work for every unit should not
  land whole on the first: listen to `UWarMatch::OnPart` too and give a third
  of the units their turn in each part, as `UWarCombat::Turn` does (T368).
- `Effects/`: `UWarEffects` draws blood, fire, dust and stains when a body is hurt or
  dies or a shot lands. Only for show. `warlords.Blood 0|1|2`; `warlords.Effect blood` (or
  `colours`, `death`, `arrows`, `bolts`, `fireball`, `mages`, `stone`, `breath`) stages one. The
  figure of a dead unit lies 30 s, but leaves the match after 6 (`UWarUnit::Die`). Settings: `content/effects/settings.json`.
- `Effects/WarShafts`: arrows and bolts in the air, and those that missed and stick in the ground or a building (T611).
- `Effects/WarStones`: the rocks the RuneLord lifts and throws, and those of his spells (T640).
- A destroyed building leaves an `AWarRuins` (`Buildings/WarRuins.h`): it falls in and its own broken walls stay for a
  while. Only for show; the building itself is dead for the rules at once.
- `Hero/`: `FWarHero` is what a hero has learned (levels, profession, class,
  attributes bought) and makes his sheet from it; `UWarHeroes` keeps the one of
  the player, rewards him when `UWarVictory` ends the match, and saves him in
  `Saved/SaveGames/WarlordsHeroes.sav`. `?Hero=none` in the address of the map
  plays with a new hero and saves nothing: every check script must use it. In the
  console: `warlords.HeroExperience 500`, `warlords.HeroForget`.
  `FWarHero::Body` is the body he wears, looks only: `?Body=axe-woman`, an id of `heroBodies` in
  `content/art/<race>/style.json` (T616). It is not saved, and a body not in Unreal yet falls back to his own.
- `Hero/WarAbility`: the abilities he buys with ability points, and what each changes, read from
  `content/mechanics/hero-abilities.json` (T728). Ask `FWarHero::Gift(Stat, For)` for what is added and `Share` for what is left
  of a price or a time. One with "Waits for" is shown on the end screen and not sold: make its `Stat` count, take the word
  away, and `Hero.Abilities.All` proves that it changes something.
- `Hero/WarRetinue`: the units that stay with him (T732), all from `content/mechanics/retinue.json`. `FWarRetinue` is what he keeps;
  `WarRetinue` has the rules without a world; `UWarVeterans` is the end of a match: who fell, what the others learned, who may join
  (`Take`, `Swap`, `Dismiss`). It gathers at `UWarVictory::OnLosing`, while the units of a side that resigns still stand, or at `OnWon`.
  The end screen shows it with `Hud/WarRetinuePage`, key 8. `UWarUnit::Veteran` is his place among the members, `OwnName` his name.
- `Computer/WarComputerLevel` holds the six levels of the computer
  (`content/mechanics/computer-levels.json`, `AWarSide::Level`): prices, army limit,
  research, towers, mana, hero, attacks, repairs, experience. `UWarLevelChoice` asks
  the player before the match; `L_Match?Level=lord` answers for him, `?Level2=lord`
  for one side. A computer without a level plays by the rules of a player: leave it
  so for measurements. Side 2 wins most matches of equal computers (T279).
- `Computer/WarComputerHero` makes the hero of a computer side for each match, by
  the level of the best hero of the players.
- F8, or the panel of F10, shows how far units and towers shoot (`UWarCombat::ShotReach`, T576): all that the player sees,
  or only those of a selection that shoots; blue own, orange rivals, a fainter ring inside for the least range of a siege weapon.
  Over the head of who converts, hero, general or Citadel, stand a bar and a percentage (T610): gold the player's, red a rival's that is seen.
- F10 opens a panel to try the camera and the size of buildings and mines (T530). `War::BuildCell` can change in play:
  never keep it, or a length worked out from it, in a static or a cache; `UWarBuildings::Resize` tells who must follow.
- `Magic/`: the magic of the heroes (T730), all from `content/mechanics/hero-magic.json`. `FWarHeroMagic` is what he keeps from match to
  match (spells bought, points of each sphere); what his abilities give comes from `FWarHero::Gift`. `WarMagic` has the rules without a world:
  skill, chance, mana by Magery, and `Lessons` and `Learn` for who sells them (`UWarHeroes::Study` saves), the page Magic of the end screen. `UWarMagic` is the match: what
  research taught, Gem of Wisdom, Dig, Freeze Magic. Casting is `UWarCombat::CastLearned` in `WarCombatMagic.cpp`, through the order `Cast`
  of every caster. A new spell is a row in `spells`, `effects` and `words`, and in `charms` when it lasts; with something under "Waits for"
  nobody can have it. Console: `warlords.HeroStudy`.
- `Hero/WarItem` and `Hero/WarItems`: the items of the heroes (T731), all from `content/mechanics/hero-items.json`. `FWarHeroItems` is what he
  wears and carries, saved with him: ask `Learned().Items.Bonus(skill)` beside `UnitType().Skill(skill)`, and `Gift` for the power of a whole
  set. `WarItems` makes items without a world; `UWarItems` is the match: chests, the lost backpack, the choice of a spell, and the command
  `item`. Change them only through that command, which also keeps them for the saved hero. The cards of the page are in `Hud/WarItemCards`.
- `Weather/`: `UWarWeather` turns day into night by the clock of the match, and lets it rain (T537). Rules:
  `content/mechanics/weather-modifier.json`; ask `CombatOf(Body)`. Looks: `content/effects/weather.json`, read at the
  start of a map. It has dice of its own. It takes the lights of the map as they are when night or rain first comes:
  nothing else may change them in play. Console: `warlords.Weather night storm`, `warlords.Lightning`,
  `warlords.WeatherVolume 0.5`. It plays the rain too, and a thunder after each flash: near ones soon and loud (T547).
  In a match rain begins and ends by chance (T555): `FWarTestWorld` and `-WarSky=fine`, which the scripts of pictures
  pass, keep it fine, for rain changes Combat. `-WarSeed` brings the same weather again.
- `Campaign/` (T659): `FWarEtheria` has the provinces of `content/world/etheria.json`, their shapes and the rules of who takes what, without
  a screen; `UWarCampaign` is the map over the start menu and, in a match opened with `?Province=<id>`, waits for `UWarVictory`: a victory
  takes the province, then the other races move, also after a defeat. Saved in `Saved/Campaign.json`; a run with `-unattended` uses
  `CampaignOfChecks.json`. Drawn by `Hud/SWarCampaignMap`, the page around it is `Hud/SWarCampaign.cpp`. Chances, colours and battlefield:
  `content/world/etheria/campaign.json`; a province can name its own map with `battlefield` in `etheria.json`. Check:
  `unreal/scripts/play_match.sh --campaign <folder>`; in its steps `tap province-<id>` clicks on a province.
  Key M changes to the map of tiles (T716) when `warlords-media/world/etheria/atlas` is there: `Hud/WarAtlas` loads its tiles in the
  background, `Hud/SWarCampaignAtlas.cpp` draws it, shapes and figures are in `content/world/etheria/atlas/`. Look at it with
  `HUD_STEPS=unreal/scripts/check_atlas.steps MATCH_OPTIONS=?Menu=1 unreal/scripts/play_match.sh --steps <folder>`.
- `Hud/` reads the state and sends orders and commands through
  `AWarPlayerController`. No rules there.
  `WarHudModel` works out what is shown without widgets, `AWarScreen` turns
  keys and buttons into orders, `SWarScreen` draws. Look at it with
  `unreal/scripts/check_hud.sh <folder>`: true clicks and keys, and pictures.
  In its steps `tap <id>` and `hover <id>` find a card, an order or a part of
  the screen by name (`SWarScreen::Find`), so no step holds their places.
  The pages over the orders (cards, trade) are in `SWarScreenPages.cpp`.
  The panels look as those of the civilization of the player (T554): `FWarScreenArt::Wear` changes what the brushes show,
  from `content/ui/art/panels/<race>/`; `Framed` and `SWarBacking` draw them. Without a set they are plain. A race with a `body.png`
  there has its own hero on the plate and in the sheet (`IsHero`, T607); the others show the Dwarf.
- Races (T607): the player's comes from `?Race=humans` or `race` of a layout in `content/test-layouts.json`; without it, Dwarves. A race can be
  played when `content/balance/buildings/<race>.json` exists: its Keep, builder, tower, researches and trade come from there and from
  `content/mechanics/`. A building or unit without a model is a plain figure. The computer plays only Dwarves. Tests: `Tests/WarHumansTest.cpp`.
- The Orcs (T666) are the third race, by the same files; select Orcs in the race dropdown. Their rules are for any race that has them on a sheet
  or in a table: poison, disease, fear by power and radius, stone for a kill, a missile that lives (`UWarCombat::Follow`, `Suffer`), many units
  at once (command `power`, `mechanics/instant-summons.json`), reward for razing, races that never repair, researches for sight, experience and
  missiles. Tests: `Tests/WarOrcsTest.cpp`.
- Researches (T725): `UWarBuildings::Learned` adds up the rows of `mechanics/research.json`; `UWarCombat::LearnedBy` keeps them for a fight.
  Those that open an action have a file of their own: Dwarven Brew (command `brew`, key L, `UWarCombat::Drink`), the powers of the Cathedral
  (`power` too, `mechanics/building-powers.json`: Holy Word `Smite`, Rites of Dawn `UWarWeather::Clear`). One without an effect has `waits` on its
  sheet and is not sold; `Research.All` in `Tests/WarResearchTest.cpp` walks every other one and fails if it changes nothing.

- `Voice/`: `UWarVoices` says the lines of the player's own units (T282). It only
  listens, to the controller (`OnPicked`, `OnOrdered`, `OnAsked`) and the news of
  the match, with dice of its own. Values: `content/mechanics/unit-voice.json`.
  `warlords.VoiceVolume 0` in the console silences them. Bring new voices in with
  `ue/import_voices.py`; `unreal/scripts/check_voices.sh <folder>` records a
  match and looks for each line in the sound.

- `Music/`: `UWarMusic` plays one piece in the start menu, four in turn during a match and one at its end (T556). It
  only listens, as the voices, and steps back while one speaks. Values: `content/mechanics/match-music.json`. Console:
  `warlords.MusicVolume 0`, `warlords.NextMusic`. Bring pieces in with `ue/import_music.py`.

- `Sound/WarVolume`: the volumes the player sets in the panel of F9 (T584). Whatever plays a sound multiplies its loudness by
  `War::Loudness(kind)`. A new kind of sound is a line in `EWarVolume` and one in the table of `WarVolume.cpp`; the panel
  (`Hud/SWarSoundPanel.cpp`) and the settings follow. The values in `content/` stay the mix the game comes with.

- `Sound/WarClash`: `UWarClash` plays the sounds of a fight (T589). It only listens: `UWarCombat::OnBlow` and
  `UWarMissiles::OnStruck`. Which sound, how loud, how far and how many at once: `content/effects/attack-sounds.json`.
  A fight out of view or in the fog is not heard. Console: `warlords.AttackVolume 0`. Bring the sounds in with
  `make_attack_sounds.py` and `ue/import_attack_sounds.py`.

- `Vision/`: `UWarSight` knows what each side sees now and has seen (T327). It
  hides nothing before `Begin`, which `AWarGameMode` calls, so tests and maps without
  a match see all. Ask `Sees` for what is seen now, `Shows` for what a player may
  point at (also a building he remembers), `Hides` before drawing anything at a place,
  and leave a building's or mine's look alone while `Freezes`. The black and dark land
  is `M_FogOfWar` (`ue/make_fog.py`). `?Fog=none|known|hidden` in the address of the map;
  without it a player gets `hidden` and computers alone `none`. The computer does not
  use it. Check with `unreal/scripts/play_match.sh --fog <folder>`.

Commands (`FWarCommand`): Subject is the building unless said otherwise.

| Verb | Fields | Does |
|---|---|---|
| `place` | Units (builders), What, Place, Number (turns of 45 degrees), bQueue | sends the nearest builder; on arrival he pays, places the site and works in it |
| `wall` | Units (builders), What, Place, To, Number (0 to 3, how it bends: `UWarWalls::Bends`), bQueue | a wall from Place to To; the builders share its pieces, each paid when its work begins |
| `lock` | Subject (a gate) | shuts it to its own side too, or opens it |
| `train` | Subject, What, Number (1: turn repeating on or off) | queues a unit |
| `research` | Subject, What | queues a research |
| `upgrade` | Subject | queues the next level |
| `cancel` | Subject, Number (place in the queue; -1: all) | takes it out, pays back |
| `repair` | Subject, Number (1: fast) | pays for the missing hits, which come back in time |
| `leave` | Subject (a site) | puts the builder out; the site waits |
| `unload` | Subject (a tower, or a piece of a stone wall), Units (one, or none for all) | lets out who is inside; brings down who is on the wall |
| `rally` | Subject, Place | where new units go |
| `stop` | Units | forget their orders and stand |
| `raze` | Subject | destroys an own building or mine |
| `cheat` | What, Number | in a test: a rule of the side off (1) or on (0) |
| `resign` | none | the side gives up and has lost |
| `stance` | Subject, Units, What (a name of `EWarStance`) | sets the attitude |
| `convert` | Subject | an own Citadel begins to convert what is around it |
| `stop-converting` | Subject | and ends it |
| `trade` | Subject (a Trading Post), What (given), For (wanted), Number (amount) | gives one resource for another (`Economy/WarTrade`, values in `mechanics/trade.json`); cut to the stock and to the room under the limit |

A system may take over a verb for some subjects only (`TeachCommand` with
`Takes`): Economy does `raze` for mines, and refuses `train`, `research` and
`upgrade` for a building that converts.

Prices on a sheet are not what a side pays: ask `UWarBuildings::Price(Side, Cost, What)`,
which counts the Merchant skill of its hero and, for a unit or a research, his
abilities. Its seconds: `Takes(Side, Offer)`.

Orders (`EWarOrder`) belong to: `Convert`, `Work` Economy; `Build`, `Repair`,
`Garrison`, `Climb` Buildings; `Attack`, `AttackMove`, `Hold`, `Patrol`, `Guard`, `Cast`
Combat. Priorities of a right click: attack an enemy 100, work in an own mine
90, help build or repair 80, go into a tower 75, up on a wall 74, convert 70, move 0.

`UWarGarrison` (in `Buildings/`) has the units inside a tower (T475), kept in `UWarBuilding::Crew`:
who may go in, what each gives, how they come out. `UWarCombat::Fighter` of a tower counts
them already. `FWarFighter::DamageType` and `Missile` are those of the tower with its
crew, so do not read them from its sheet. Values: `content/mechanics/garrison.json`.

Walls (T578), in `Buildings/`: `UWarWalls` has the grid of pieces (2x2 cells), whether a piece is a block or a
section (`ShapeOf`), what hangs together (`Joined`), lines and gates. A sheet says it with `wall`: `of` (stone,
wood), `walkway` (cm; shooters may stand there) and `gate`. The ground in an open gate is a nav area of its
side (`WarGateAreas.h`), which `UWarWalls::WaysOf` leaves out of the ways of the others; ask the nav mesh with
that filter. `UWarWallShooters` has who stands on a wall: he is on the map, `UWarUnit::Upon()` is his piece,
and any order that would walk brings him down first. Values: `content/mechanics/wall-shooters.json`.
An army sent by an order through a closed wall breaks the nearest piece (`UWarCombat::Breach`).
Pieces that meet only at a corner join too, when no third does it (T591): the section between is turned and longer
(`EWarWallShape::Up`, `Down`). Its place on the grid is still 2x2 cells; `EdgeFrom` and `Lay` follow what is seen.
Their models (T592) are pieces that `WarWallLook` puts together from what stands beside each (`UWarWalls::LookOf`);
without `/Game/Warlords/Walls` in Content plain shapes stand there. How they are made: `art/models/common/walls/README.md`.
A part that must not stand in the way needs `SetCanEverAffectNavigation(false)` before it gets its mesh:
after it, the part stays on the nav mesh for good.

`Cast` takes the spell in What: `doomstones` (a volley, `UWarCombat::Lift` and `Hurl`: each stone is a missile of its own), `stonecall`. `Combat/`: `UWarCombat`
answers who fights whom, fear, mana and expected damage; `WarRules` has the
numbers without a world; `UWarMissiles` flies the shots; `UWarExperience` gives
units points and levels (`UWarUnit::MoreCombat` and so on, on top of the sheet). `warlords.Battle 30`
in the console puts two armies on the map.

`Record/`: `UWarRecorder` writes down each match (T279) and only listens. A match
in the window is always kept, in `~/Projects/warlords-media/matches/`; a run with
`-unattended` only with `-WarRecord=<folder>`. F8 marks a moment, with a picture.
Computers against each other: `unreal/scripts/play_matches.sh 10 <name>`. Tell a new
mechanic's news through a delegate of `UWarMatch`, then note it there.

`Start/`: `UWarStartMenu` is the menu a map begins with when its address says nothing
about what to play, and never under `-unattended` (`?Menu=1` forces it). Its layouts are in
`content/test-layouts.json`; those the owner saves go to `Saved/TestLayouts.json`.
Choose a layout with bases, then a race (Dwarves by default). Test starts use
`first-units` in `starting-towers.json` even without buildings. Campaign races still need towers.
During a test, press Esc, choose a race and a unit, then press 1 for your base or 2 for the enemy base.
Repeat to add more. Common and Neutral include shared units and heroes. G toggles fog for both sides.
A layout without a map is played on the map that is open, but never on one marked `field`. A
layout becomes options of the map: `?Free=1?Instant=1?Unlocked=1?NoLimit=1?Units=5`,
`?Computers=3` (nobody plays side 2). `body` in a layout becomes `?Body=`. They set `AWarSide::Cheats` of side 1; ask
`Side->Has(EWarCheat::Free)` where a new price, time, requirement or limit is worked out.
`cheat` (What: the option, Number: 1 or 0) switches one, in a test only. Look at it with
`unreal/scripts/play_match.sh --menu <folder>`.

`Start/WarSetup`: units bought with set-up points before a match (T729; `content/mechanics/setup-points.json` has who may buy what,
the prices are `setupPoints` on the unit sheets). `?Setup=20` gives both sides points, `?SetupArmy=dwarves_runelord.1` is what the player
bought; the menu (key P, `Hud/SWarSetup.cpp`) writes them and keeps the choice. `?SetupRetinue=1.3` calls members of the retinue by their `Id`,
chosen anew for each match. What is bought is `UWarUnit::bStarter` and takes nothing of the army limit. `WarSetup::PutAround` puts any list of units beside a place.

`Battle/WarBench` is the test bench (T710), "Army against army" in the start menu: two armies put together on the map, on any map, that wait
for orders to a whole side. `?Bench=1?Army1=dwarves_dwarf-infantry.10?Army2=orcs_ogre.10_goblin.10` opens it from a script. Keys and
buttons: `tasks/T710-army-test-bench.md`; the panel is `Hud/SWarBench.cpp`. Armies kept under a name (T720) go to
`Saved/BenchArmies.json`, and any of them can stand on either side: `tasks/T720-bench-saved-armies.md`. Each army chooses its
researches (T726): `_known.armorer-1` in the same text, given by `UWarBuildings::SetKnown`, where a finished research goes too.

The unit panel writes each value as WBC2 does (T726): the own one, then all that research, hero, spells, illness, sky and garrison
add or take in one number, "10 +5". `Beside` in `Hud/WarHudModel.cpp`; the numbers are those of `UWarCombat::Fighter`.
`?Shape1=TwoFlanks` and `?Shape2=` give each side its formation. `Battle.Ranks` (`Battle/WarRanksTest.cpp`) plays three fights of Dwarves
and Orcs and measures who fights and who is stuck; with `-RanksTrace`, `unreal/scripts/draw_ranks.py` draws them from above.

Tests: `Tests/WarTestWorld.h` gives a small world with a running match. Run
`unreal/scripts/build_and_test.sh Warlords.Game.<Part>`.

A match: a map with two `WarStart` actors and the game mode `WarGameMode`.
