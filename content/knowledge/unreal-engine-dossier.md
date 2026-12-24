---
title: "Dossier: our game in Unreal Engine 5.9"
area: Engineering
order: 0
status: draft
---

## Summary

Written on 2026-12-24 (T260) for an owner who is new to Unreal. It covers how
the engine works in the words of this project, how our game is built today,
how far it scales (measured), how the reference games solve the same problems,
the faults found in the code, and what to do about them.

**Verdict.** The base is sound for the game we planned. With the army limit
of about 110 a player (T248, 27), a match of two players holds 220 to 300
units and runs at about 100 frames a second on this PC; four players stay
above 60. The limit is **not** polygons and not the graphics card: it is the
processor work the engine does for each unit, on one thread. That work sets a
ceiling of about **700 units at 60 frames a second** and **1,600 at 30** on
this PC, before fog of war, sound, effects and a busy computer player are
added. Online play is the large unknown: nothing was measured, and the way the
rules are written today rules out the network model every reference RTS uses.

The six findings that matter most:

1. **Each unit is a full engine character** (F1). Cheap to write, costly to
   run: 18 microseconds of game thread a unit a frame. Fine up to four players.
2. **Online play is unmeasured, and lockstep is ruled out** (F2). Every unit
   is sent over the network by the engine's defaults, up to 100 times a
   second. Decide the network model before many more rules are written.
3. **The rules cannot be replayed** (F3): walking runs every frame, rules 20
   times a second, the dice start from a random seed.
4. **The rules look values up by text inside their inner loops** (F4, F5, F6).
   The cheapest speed to win: a few days of work, no change of behaviour.
5. **The game cannot be packaged yet** (F11): it reads `content/` from the
   repository folder and still starts as the template project.
6. **Our triangle limit is safe, and at the usual zoom we draw far below it**
   (section "Our art limits"). There is room to show a richer model.

## Unreal in the words of this project

Short meanings, with where each one lives in our code.

- **Actor**: a thing placed in the world (a unit, a building, the camera). It
  is a container; what it can do comes from its components.
- **Component**: a part of an actor. `UWarUnit` (orders, health, side) and
  `URTSUnitClips` (which clips it plays) are components we wrote; the capsule
  that collides and the engine's movement are components that came with it.
- **Character**: the engine's ready-made actor for a person who walks: capsule,
  skeleton mesh and the **Character Movement Component**, a large piece of code
  written for one hero in a shooter. All our units are characters.
- **Controller**: the "mind" of a pawn. Ours are AI controllers; they hold the
  path a unit follows. The player has `AWarPlayerController`.
- **Subsystem**: one object per world that holds a system. Ours: `UWarMatch`
  (clock, orders), `UWarCombat`, `UWarBuildings`, `UWarEconomy`, `UWarMissiles`,
  `URTSUnitRenderer`, `URTSUnitMovement`.
- **Tick**: code that runs every frame. Thousands of small ticks are the usual
  reason an Unreal game is slow; the cure is one loop over many things.
- **Game thread, render thread, GPU**: three workers in a row. The game thread
  runs all our rules and all ticks, one after the other. The render thread
  prepares what is drawn. The graphics card draws it. A frame is as slow as
  the slowest of the three. Ours is limited by the game thread.
- **Blueprint and C++**: Blueprint is visual scripting, kept inside binary
  files. We write rules in C++ (text, testable, reviewable) and keep Blueprint
  for looks only (T248, 14). Keep it so.
- **Nav mesh**: the map of where units may walk, built by the engine from the
  ground and the obstacles. A path is a search over it.
- **Replication**: how a server sends the state of actors to clients. The
  server decides, clients show. This is Unreal's own network model.
- **LOD**: lighter versions of a model for when it is small on screen.
- **Nanite**: draws very dense static models at the detail the screen needs.
  Our trees and buildings can use it; animated units do not.
- **Lumen**: light that bounces, worked out live. **Virtual shadow maps
  (VSM)**: sharp shadows at any distance, built to be used with Nanite.
- **Cook and package**: turning the project into a game that runs without the
  editor. We have never done it; we run the editor in game mode.

## How our game is built today

- **Rules**: `Game/`, C++, server side. `UWarMatch` advances in steps of
  0.05 s (20 a second). Each step: every unit carries out its order, then the
  phases Economy, Production, Combat, World, Outcome run.
- **Bodies**: everything with a side and health is a `UWarBody` on an actor.
  All live in one list, `UWarMatch::Bodies()`.
- **Walking**: the engine's AI controller finds a path on the nav mesh and the
  Character Movement Component walks it, every frame. `URTSUnitMovement`
  (T170) switches it to the cheap "nav walking" mode and pushes units apart.
- **Drawing units**: `URTSUnitRenderer` (T151) hides each unit's own skeleton
  and draws all copies of a model as one batch whose bones the graphics card
  works out. This is the method Epic's staff now recommend for crowds.
- **Values**: `FWarCatalog` reads `content/` once, at the first use.
- **Screen**: Slate widgets and a canvas (`Game/Hud/`), no Blueprint.
- **Missiles**: plain data in one list, drawn as instances. Good.
- **Network**: orders and commands already go through server calls. Bodies
  replicate their side, health and stance. Nothing was run with two machines.

## What we measured

`unreal/scripts/time_battle.sh <dir> 50 100 200 400` (new in T260) plays the
real match without a window: two armies from `warlords.Battle` meet and fight
on `L_TerrainLook`, with the screen of a match, at 1920x1080, seeing 60 m of
ground. The engine's own profiler records every frame. Milliseconds a frame,
mean, and in brackets the worst 5% of frames:

| Units | Walking to meet | Fighting | Game thread, meeting | GPU, meeting |
|---|---|---|---|---|
| 0 | 8.1 | | 2.5 to 4 | 7.4 |
| 100 | 8.5 (9.5) | 8.4 | 6.9 | 7.7 |
| 200 | 9.7 (12.7) | 8.6 | 9.1 | 8.4 |
| 400 | 11.3 to 15.0 (14.8 to 21.6) | 9.1 to 11.5 | 11.0 to 14.5 | 8.9 to 11.7 |
| 800 | 18.2 (26.2) | 15.2 | 17.8 | 12.5 |
| 1,600 | 31.8 (43.6) | 28.6 | 31.4 | 11.9 |

16.7 ms is 60 frames a second, 33.3 ms is 30. Read with care:

- The machine was shared with another session's editor, which also used the
  graphics card. Four runs of 400 units gave 11.3 to 15.0 ms, so differences
  below 3 ms mean nothing. Repeat on a quiet machine before deciding on them.
- It is the editor's development build, not a packaged game, which is faster.
- This PC is strong (Ryzen 9 5900XT, RX 9060 XT). A common PC has a slower
  processor core, and the game thread uses one core.

What the game thread spends at 1,600 units, fighting (28 ms):

| Part | ms | What it is |
|---|---|---|
| Character movement | 12.0 | the engine's movement component, one tick a unit |
| Our subsystems | 5.9 | match steps, drawing units, pushing apart, missiles |
| Actor ticks | 4.9 | the engine visiting each actor and controller |
| Screen | 1.5 | health bars, minimap, widgets |
| Queueing ticks | 1.3 | the engine sorting who ticks |

Other numbers:

- **Cost grows in a straight line**: about 3 ms plus 0.018 ms a unit.
- **Spawning**: 400 units in one frame took 220 ms, 1,600 took 987 ms, so
  about 0.3 to 0.4 ms a unit. One unit leaving a building is not felt.
- **Path search** stayed below 0.3 ms a frame, on open ground with short ways.
  A map full of walls and woods will cost more; not measured.
- **Without Lumen** the empty view took 5.8 ms of GPU in place of 7.4.
- **Shadow cache on** (`r.Shadow.Virtual.Cache 1`): no difference beyond noise.
- **Close zoom** (12 m of ground): no difference beyond noise.
- Earlier, in a test world without a map: 400 units fighting cost 3.5 ms a
  step for the rules alone (T255); the screen costs 1.2 ms with 400 units (T256).

## How many units a map can hold

On this PC, in the heaviest moment (everybody walking), as built today:

| Match | Units | Frames a second |
|---|---|---|
| 2 players at the limit of 110 | 220 to 300 | about 100 |
| 4 players | about 500 | about 75 |
| 8 players | about 900 | about 48 |
| Ceiling for 60 | about 700 | 60 |
| Ceiling for 30 | about 1,600 | 30 |

These are ceilings for today's code, and three things will lower them: fog of
war (each side seeing its own part of the map is a classic top cost), the
computer player, and effects and sound. Reserve half. My advice for a budget:
**500 units on the map at 60 frames a second on this PC**, which is a 2v2 at
the planned limit, and keep `time_battle.sh` as the test that guards it.

If the game should one day hold 2,000 units or more, the unit must stop being
an engine character (F1). That is a rewrite of movement, not of the rules.

## Our art limits

`content/art/unit-standard.json`: 6,000 triangles, one mesh, one material,
35 bones, textures 2048 (colour) and 1024, four versions by distance.

- **The triangle limit is safe.** A unit shows its full 5,500 to 6,000
  triangles only when it is large on screen. By the screen sizes in
  `unreal/units/*.json` (0.20, 0.10, 0.05) and the rule measured in
  `unreal/NOTES.md`, a 1.4 m dwarf uses: the full model up to about 8 m of
  ground across the screen, 45% up to 16 m, 18% up to 31 m, and 7% beyond.
  This is worked out, not measured again.
- **At the match's usual zoom (35 m) every unit is the 7% version**: about
  400 triangles and 520 vertices. 800 units are then about 0.3 million
  triangles, which this graphics card does not notice. In the measurements
  the GPU went from 7.4 to 12.5 ms for 800 units, shadows included.
- **So there is room to look better.** The far versions were set when bone
  animation ran on the processor (T151 ended that). Try showing the 18%
  version at the usual zoom (move the screen sizes one step) and judge by eye
  and with `time_battle.sh`. I expect no measurable cost.
- **One mesh and one material matter more than the triangle count**: they
  keep each unit type to one batch. The run drew 265 batches with 800 units
  on screen against 180 with none. Keep this rule strict.
- **Bones**: 23 or 24 of 35. Bone count times vertices is what the graphics
  card pays for animation. No reason to change.
- **Textures**: about 8 MB of graphics memory a unit type. Twelve units a race
  and four races in a match are about 400 MB. Fine on 8 GB cards.
- **Buildings** (15,000 triangles, two materials, three versions): fine; they
  are few and do not move. Turn Nanite on for them, since Epic recommends it
  for all static geometry when virtual shadow maps are used.
- **Heroes** with a richer model up close (T186): affordable, they are few.

Published triangle counts of the reference games are scarce. Fans who opened
StarCraft II's files reported 1,000 to 2,000 for most units and about 8,000
for the largest; this is not confirmed by Blizzard. Our 6,000 is generous for
an RTS, and the far versions make it harmless.

## How the reference games do it

| Game | Units | How units are drawn | How they walk | Network |
|---|---|---|---|---|
| Age of Empires I and II | 8 players; 200 a player in II | 2D pictures | grid search, groups | Lockstep: only orders are sent, every machine runs the same match. Turns of 200 ms, an order runs two turns later, checksums catch a split. |
| Age of Empires IV | 200 a player | 3D | flow fields, hierarchical search and steering together (GDC 2022) | lockstep |
| StarCraft II | 200 supply a player | 3D, light models | nav mesh of triangles plus steering | lockstep |
| Warlords Battlecry 2 | about 55 by its formula; ours is doubled | 2D pictures | grid | not studied by us |
| War for Westeros (PlaySide, Unreal 5) | not published | animation baked into textures, with blending (their "VAMP") | not published | not published |
| Age of Darkness (PlaySide, Unreal) | 65,000 | animation baked into textures | their own flow fields | single player |
| Stormgate (Unreal 5) | hundreds | Unreal draws | their own engine "SnowPlay" under Unreal | lockstep with rollback, 60 steps a second |
| Bannermen (Unreal 4) | not published | Unreal draws | own nav mesh and paths in fixed-point numbers, on its own thread | lockstep |

What this tells us:

- **Every one of them that plays online uses lockstep**: the same match runs
  on every machine and only the orders travel. Ensemble wrote that sending the
  state of units would have stopped at 250 moving units on a modem. It needs
  rules that give exactly the same result on every machine.
- **Those who use Unreal for an RTS at scale use it to draw**, and run the
  match in their own code beside it (Stormgate, Bannermen). Bannermen's team
  called it "a lot of work". Our `simulation/` was built for exactly that.
- **For crowds, animation runs on the graphics card.** PlaySide bakes it into
  textures. We use the engine's newer way to the same end, which Epic's staff
  recommended in June 2026 for crowds, together with its Mass framework.
- **Many units sharing one goal use a flow field**: one map of directions for
  the whole group in place of one path a unit (AoE IV, Age of Darkness).
- **A marketplace RTS framework for Unreal** built on Mass claims "up to 250
  skeletal meshes" at 60 frames. Ours holds 700. T151 and T170 paid off.

## Findings

Severity: **high** blocks a goal, **medium** costs speed or work later,
**low** is tidying. No game code was changed in T260.

### F1. Each unit is a full engine character (high for large armies)

A unit is a character actor, a movement component, an AI controller with its
path follower, a capsule and a hidden skeleton. The engine ticks each one.
Measured: 12 of 28 ms at 1,600 units is the movement component alone.
For the planned game this is fine. Steps, cheapest first:

1. Keep the budget of 500 units and the test.
2. Let `URTSUnitMovement` move the units itself along the path it already
   reads, in one loop, and switch the engine's movement component off for
   them. It already owns spacing. Expected: most of the 12 ms.
3. Only if armies of thousands become a goal: units as plain data (the
   engine's Mass framework), with an actor only for what the player selects.

### F2. Online play: unmeasured, and lockstep is ruled out (high)

- Every unit is a replicated pawn. By the engine's defaults it may be sent
  100 times a second with its movement (`Pawn.cpp`), plus our component with
  health, side and stance. Nobody has run a server and a client.
- A rough guess, to be replaced by a measurement: 30 bytes an update, 10
  updates a second, 400 units is about 1 megabit a second for each client.
- Lockstep needs rules that give the same result on every machine. Ours walk
  with the engine's floating-point movement and nav mesh, tied to the frame
  rate, so they cannot.
- T248, 13 said: measure the traffic of hundreds of units early. Do it now:
  it decides how much of the rules must change, and the rules are growing.

The two ways, honestly:

| | Server decides (today) | Lockstep |
|---|---|---|
| Work | tune what is sent; the engine does the rest | walking, paths and rules rewritten to be exact, apart from the engine |
| Traffic | grows with units | tiny, does not grow |
| Replays, saved matches | hard | free |
| Cheating by seeing the whole map | hard: the server sends only what a side sees | easy: every machine knows all |
| Players joining late | easy | hard |
| Used by | Planetary Annihilation, Ashes of the Singularity | all our references |

My recommendation: stay with the server deciding for the first playable
version and for 1v1 and 2v2, measure it this month, and cut the traffic with
the engine's own tools (update rate, dormancy, one compact list of unit states
in place of one actor each). Keep lockstep as the answer only if the measured
traffic or the wish for replays demands it. The engine's newer replication
system, Iris, is still marked Experimental in 5.9: do not build on it yet.

### F3. A match cannot be repeated (medium)

Walking happens every frame and the rules read positions 20 times a second,
so the same orders give different results at different frame rates. The dice
(`UWarMatch::Dice`) start from a random seed. Consequences: no replays, no
exact bug reports, tests of whole matches can pass or fail by chance.
First step: seed the dice from the match setup and log the seed.

### F4. Values are looked up by text inside the inner loops (medium, cheap)

`WarCombat.cpp` asks the catalog by name while it works: the helpers `Number`
and `Cell` (lines 23 to 28) search a table by text, and `FWarTable::At` turns
text into a number on every call. `Unit.Has(TEXT("hero"))` (lines 47, 335,
1016) builds a name each time. `Fighter()` (line 358), which gathers the
fighting values of a body from several lookups, is rebuilt up to six times a
unit a step (lines 403, 428, 445, 529, 639, 681, 913). The same pattern is in
`WarBuildings.cpp` and `WarEconomy.cpp`. Cure: read every number once in
`Initialize` into plain fields, turn tags into booleans on the unit type when
the catalog loads, and keep one `FWarFighter` a unit a step.

### F5. One flat list of bodies, copied and cast every step (medium, cheap)

Four systems copy the whole list each step and ask each body what it is
(`UWarMatch::Step`, `UWarBuildings::Step`, `UWarEconomy::Step`,
`UWarCombat::Step`). `CountArmy` walks all bodies for every side, 20 times a
second. Cure: lists by kind and by side kept up to date when a body joins or
leaves; count the army when something changes, not every step.

### F6. Buildings and walls are outside the combat grid (medium, cheap)

Units are in a grid of 10 m cells, rebuilt once a step: good. Buildings,
mines and walls are in one list (`Wide`) that every search for a target scans
whole (`WarCombat.cpp:308`). A base with a hundred wall pieces makes every
search a hundred checks longer. Cure: put them in the grid by the cells they
cover.

### F7. The rules run all at once, every third frame (medium)

At 60 frames a second a step lands on one frame in three, with the whole cost:
3.5 ms for 400 units, about 14 ms for 1,600. This is why the worst frames are
a third slower than the mean. Looking for targets is already spread over
steps; spread the rest by unit number, or run the step on a worker thread once
it no longer touches actors.

### F8. One path search a unit, at once (medium, later)

An order to 200 units starts 200 searches in the same frame
(`UWarUnit::Walk`), and `URTSUnitOrders::WalkableGoal` adds up to five
projections and one more search each. A unit chasing a moving target asks
again every 0.25 s. Cheap on open ground, as measured; it will show on maps
with walls and woods. Cure, in order: ask for paths in the background
(`FindPathAsync`), one path for a group that the others follow in formation,
and a flow field for large groups as AoE IV and Age of Darkness do.

### F9. The nav mesh is rebuilt for every building (medium)

`RuntimeGeneration=Dynamic` rebuilds the tiles under each building, wall, mine
and ruin that appears or goes. Our buildings only block: they already use
boxes that mark "no way" (`NavArea_Null`). The mode "Dynamic Modifiers Only"
does just that and is much cheaper; an old engine report measured 120 against
42 frames on a large level. Try it and check that units still walk round new
buildings. Epic also advises tiles of 32 to 128 cells a side.

### F10. Spawning reads a file from the disk every time (low, cheap)

`WarStandIn::UnitClass` reads and parses `unreal/units/<type>.json` and loads
the class on each `SpawnUnit`. Keep the class by type after the first time,
and load all classes of the races in play when the match starts, so that the
first unit of a kind does not stall the game. The dead are destroyed after
six seconds and new units are created fresh; reuse them later if the profiler
ever shows the memory cleaner in a long match.

### F11. The game cannot be packaged (medium)

- The catalog reads `content/` and `unreal/units/` by the repository's own
  folders. A packaged game has no such folders.
- The default game mode is still the template's `BP_ThirdPersonGameMode`, the
  project is named `WarlordsSpike`, described as "T126 spike".
- The content is built by editor scripts; nobody knows what a cook complains
  about. `ModelContextProtocol` and `AllToolsets` are editor tools with an
  open local port and must stay out of a game build.

Make one packaged build soon, long before it is needed. It finds a class of
faults nothing else finds, and it gives the true speed.

### F12. The screen redraws everything every frame (low)

Health bars project every body to the screen each frame
(`AWarScreen::PaintBars`), the minimap walks all bodies each frame, and about
forty widget values are asked again each frame. Measured 0.6 ms at 100 units
and 1.5 ms at 1,600. Leave it; when fog of war arrives, draw the minimap into
a small texture a few times a second.

### F13. Shadows and light are set for looks, not yet for speed (medium)

- `r.Shadow.Virtual.Cache=0` (T178) redraws all shadows every frame. Epic's
  page calls this setting a debugging one, and says animated meshes spoil the
  cache anyway and that models without Nanite are "much more expensive" in
  these shadows. On the wide forest view it cost 1 to 3.5 ms (T178).
- `r.Shadow.RadiusThreshold=0` keeps the shadow of every small thing.
- Lumen costs about 1.6 ms of 7.4 on the empty view. A top-down game under
  one sun gains little from it.
- There are no quality levels yet: `DefaultScalability.ini` only holds the
  shadow rule. At 1440p or 4K the GPU time grows with the pixels.

Cure: define Low, Medium and High before the first players: Lumen off and
plain shadow maps on Low, today's look on High. Turn Nanite on for buildings
and rocks. Measure each on a quiet machine with `time_battle.sh`.

### F14. Pushing units apart can go quadratic (low)

`RTSUnitSpacing::Steps` sorts by X only. A long single file along Y, or a
tight crowd, makes every unit check every other. 400 units are nothing; 1,600
in one column would cost milliseconds. Use the combat grid when F6 is done.

### F15. What is not built yet will cost (medium, plan)

Fog of war and sight, the computer player, sound, effects, and more than six
kinds of unit on screen. Give each a share of the budget when its task is
written, and run `time_battle.sh` in its acceptance checks.

### F16. Small things (low)

- `DefaultEngine.ini` holds a `SecurityToken` of the Android file server, a
  plugin we do not use, written by the editor. Our rule is no tokens in the
  repository: remove the section.
- Plugins on and unused: `PCGBiomeCore`, `PCGBiomeSample`, `Water`.
- `URTSUnitRenderer::Playing` and `Remove` search their list one by one.
- Epic's forum reports a leak of animation tracks in 5.8 when crowd units die
  through the Mass framework. Our renderer frees its tracks itself
  (`URTSUnitRenderer::Hide`), so it should not apply; confirm with a long
  match that spawns and kills thousands and watch the graphics memory.

## The development flow

What works well, and should stay:

- Rules in C++ with automation tests, values in `content/`, Blueprint for looks.
- Content built by scripts from sources, so any machine can rebuild it.
- Checks without a window that an agent can run (`capture_look.sh`,
  `check_hud.sh`, now `time_battle.sh`).
- One worktree a task.

What to add:

1. **A speed budget in the tests.** Write down the numbers of this page as
   limits and fail a task that passes them.
2. **A quiet machine for measuring.** Two editors at once spoil every number.
3. **A packaged build every week or so** (F11).
4. **Two machines, or two windows, online** as soon as F2 is taken up.
5. **A backup of what is outside git**: `Content/` can be rebuilt, but the
   owner's downloads (Megaplants) and the heavy art in `~/Projects/
   warlords-media/` exist only on this PC.
6. **One home for the rules.** `simulation/` (exact, portable, built for
   Godot) and `Game/` in Unreal now both hold rules. Decide with F2 which one
   lives; do not grow both.
7. **Learn the profiler.** Unreal Insights shows where each millisecond goes;
   `scripts/trace_timers.sh` already reads its files. `stat unit` in the
   console shows game thread, render thread and GPU live.

## Suggested order of work

Now, small and safe (each a task of its own, no change of behaviour):

1. F4, F5, F6: values read once, lists by kind, buildings in the grid.
2. F10: remember the class of each unit type.
3. F16: the token and the unused plugins.
4. F3, first step: the dice seeded from the match.

This month, to decide the large questions:

5. F2: run a server and a client with 200 and 400 units and measure traffic.
6. F11: one packaged build.
7. F9: try "Dynamic Modifiers Only".
8. The art test: the 18% version at the usual zoom.

Later, when the match is playable:

9. F1 step 2: our own movement loop in place of the engine's component.
10. F13: quality levels.
11. F8: paths in the background, then groups, then flow fields.
12. F7: spread the rules over the steps.

## Open questions for Warlords

Decisions that are the owner's:

1. **How many players in one match at most?** Two, four or eight changes the
   budget: 300, 500 or 900 units.
2. **Online: how important are replays and saved matches?** They are free with
   lockstep and hard without it (F2).
3. **Which PC is the least we support?** It sets the budget more than anything
   else on this page.
4. **Is 500 units at 60 frames on this PC the right budget?**
5. **May the far versions of units become richer** at the usual zoom, if the
   measurement shows no cost?

## Sources

Measured here: `unreal/scripts/time_battle.sh`, 2026-12-24, results in the
task file T260. Read in the engine: `Engine/Private/Pawn.cpp` (replication
defaults). Our own notes: `unreal/NOTES.md`, T151, T170, T178, T186, T255, T256.

- Bettner and Terrano, "1500 Archers on a 28.8: Network Programming in Age of
  Empires and Beyond", 2001: https://www.gamedeveloper.com/programming/1500-archers-on-a-28-8-network-programming-in-age-of-empires-and-beyond
- Frank Cheng, "Pathing in Age of Empires IV: Flow Fields and Steering
  Behaviors", GDC 2022: https://www.gdcvault.com/play/1027659/Pathing-in-Age-of-Empires
- 80.lv, interview with PlaySide's Ryan McMahon on War for Westeros,
  2026-09-04: https://80.lv/articles/interview-how-war-for-westeros-turns-game-of-thrones-into-an-epic-rts
- PlaySide, "Lighting the Path: Pathfinding for 60K Units in Age of Darkness",
  Unreal Fest Gold Coast 2024: https://forums.unrealengine.com/t/talks-and-demos-lighting-the-path-pathfinding-for-60k-units-in-age-of-darkness-unreal-fest-gold-coast-2024/2108516
- Frost Giant, "Stormgate and SnowPlay: Modernizing RTS on UE5", GDC 2024:
  https://forums.unrealengine.com/t/1835255 ; the lockstep and rollback
  explanation relayed at https://devtrackers.gg/stormgate/p/13d80016-frost-giant-s-snowplay-gif-in-the-kickstarter-is-deceptively-misleading ;
  60 steps a second: https://www.keengamer.com/articles/news/stormgate-gets-a-developer-update/
- Pathos Interactive, lockstep for Bannermen in Unreal Engine 4, 2017:
  https://blog.photonengine.com/?p=3721
- Epic staff on crowds with instanced skinned meshes, June 2026:
  https://forums.unrealengine.com/t/animbank-and-instanced-skinned-mesh-component/2734825
- The track leak report for 5.8: https://forums.unrealengine.com/t/mass-crowds-using-skinnedmeshinstance-leak-gpu-memory-every-wave-of-spawned-and-killed-entities-permanently-grows-the-animation-track-pool-5-8/2742508
- Epic, Virtual Shadow Maps (5.9): https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine
- Epic, Optimizing Navigation Mesh Generation Speed (5.9): https://dev.epicgames.com/documentation/en-us/unreal-engine/optimizing-navigation-mesh-generation-speed-in-unreal-engine
- Epic, Iris replication system, marked Experimental: https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine
- Epic, Overview of Mass Entity: https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-mass-entity-in-unreal-engine
- Nav mesh modes, engine report UE-18627: https://issues.unrealengine.com/issue/UE-18627
- The marketplace RTS framework on Mass: https://forums.unrealengine.com/t/rts-unit-template-a-multiplayer-rts-framework-for-ue5-mass-entity-gas-250-units-60fps/2735388
- Lockstep in Unreal, forum threads: https://forums.unrealengine.com/t/rts-determinism-with-a-non-deterministic-physics-engine/85363
- StarCraft II triangle counts, a fan forum, unconfirmed: https://www.hiveworkshop.com/threads/poly-count.162994

Not found, said plainly: published triangle counts for Age of Empires IV,
StarCraft II and War for Westeros; how many units War for Westeros shows; how
Warlords Battlecry 2 plays online. The units a player of AoE II, AoE IV and
StarCraft II may have (200) are from general knowledge of those games, not
from a page read for this dossier.
