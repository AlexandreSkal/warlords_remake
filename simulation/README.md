# Standalone simulation

Run `make -C simulation test` with GNU Make and a C++20 compiler.
World advances one integer tick per step. Schedule unique IDs on future
ticks only. Commands for elapsed ticks are ignored. Snapshots are ordered
by spawn tick then submission order. Copy before advancing or resetting.
No renderer or wall clock is required.

Run `make -C simulation core` for the dependency-free test or install
JsonCpp (Arch package jsoncpp) for the complete suite. The fixture at
`content/prototype/scene.json` has version 1 and an entities array.
Each entity has a unique positive id, positive spawn tick, signed x and z
(all 32-bit integers in world units), and type unit or building.
Loading returns a new World only after all rows validate.

Use move_to(id, x100, z100) for an active unit. Targets and snapshot fields
x100 and z100 use hundredths of a world unit. The adapter converts snapshots
back to world units. New orders replace the destination before the next step.
Human speeds use compressed reference ranks from 9 to 18 hundredths per tick.
Untyped actors keep 15. Diagonal movement uses an integer distance estimate.

## Balance files

A match takes its unit and mechanic values from a Catalog. balance.hpp builds
it from parsed content files: balance_unit_ids() names the Balance file of
each role (titan-human is the Sirian, human-hero the Hero) and
balance_mechanic_ids() the mechanics it reads. The host reads the files and
passes them to load_catalog, then to load_scene. The game stages them in
game/bin/content and reads them at every reset.

Units give hits, damage, combat, speed, range, view, damage type, armor, cost
and build time. Speed goes through the movement-speed table and view through
the sight table. Range counts missile tiles of 75 hundredths; none is melee at
210. Tags flier and cavalry and the rules splash-damage, fear-effect (terror
only), ignore-armor, damage-multiplier (against cavalry only) and
allowed-targets (air) set the traits. Mechanics give the conversion radii,
Command step and times, the repair interval, the splash radius and the terror
time. Times are reference seconds at 8 ticks per 3, rounded down; other values
round half up to whole numbers or hundredths. Every number is first rounded
half up to thousandths. Unknown formats, versions or missing files are refused
with the file named. Attack period, missile tile, melee reach, mine income,
building sight and tower support are still constants.

Without a catalog the built-in values of human_combat.hpp and
human_buildings.hpp apply. Standalone tests use them. Run make -C simulation
balance for the loader.

## Day and night

Each match starts by day. A cycle lasts day-minutes of day, then night-minutes
of night (weather-modifier: 8 and 4, at 20 ticks a second). night() and
daylight_change() read the clock; combat(id) is a unit's Combat now. The
combat-by-race table gives each unit, by its Balance race (humans reads the
Human row), a Day or Night modifier plus the Fine one; both sides of every
blow use it and Combat stays at least 1. The Hero takes hero-race. There is
no rain: Fine always applies, Rain is unused. Buildings, towers and untyped
actors keep their Combat. Run make -C simulation daynight.

## Navigation

The fixture stores tree centers as optional trees100 pairs in hundredths.
The renderer and simulation use the same coordinates. Navigation bounds
are ±3600. The map is a grid of cells of nav::cell = 200 hundredths (two
units) with edges on multiples of 200 (T106). Trees take one cell; buildings,
temples and mines take a square of cells read from the content
(mechanics/building-grid, Rules::footprint): Palace and mines 2x2, tower and
wall 1x1. Footprints snap: odd sizes centre on a cell, even sizes on a cell
corner. A blocked square is its cells grown by the unit radius 55 with rounded
corners, and units keep 110 between centres. Units still move continuously,
not cell by cell. A cell is wider than one unit (110) and narrower than two,
so a one-cell gap lets exactly one unit through and cells touching at a corner
let nobody pass. Each step checks the whole movement segment. Routes between
two areas that no free cell joins are refused at once: a flood fill of the
free cells, cached per set of grid obstacles, labels the areas. A unit whose
goal is covered by a new building stops where it is.

Use move_group(ids, x100, z100) for desktop orders, including single clicks.
The simulation tries the line perpendicular to the dominant travel axis,
then the other axis and nearby centers. Slots are 150 apart. The prototype
uses one line for up to ten units and multiple ranks with 240 spacing for groups of 11 to 400. Aligned lines share translated paths
when possible. Independent routes reserve final slots and regroup at arrival.
A greedy grid search tries 50 then 25 increments with line-of-sight shortcuts.
Blocked units retry every five ticks. The planner does not guarantee shortest
paths or resolve every possible crowd deadlock. Run make -C simulation crowd for an open field, a narrow gate, a column and a 50 versus 50 battle. The reported peak tick measures optimized simulation time only.

## Elevation

Every cell is low, middle or high ground (levels 0 to 2, elevation.hpp, T107).
The scene's optional ground array raises rectangles of cells in order
({x0,z0,x1,z1,level} in world units with even edges); ramps
({x0,z0,x1,z1,level,up}) rise one level from level at the low end toward up
(+x, -x, +z or -z) along their whole length. Two cells join where their ground
meets at the same height along the shared edge; elsewhere the edge is a cliff.
Cliffs are stadium obstacles (a run of edges grown by the unit radius, rounded
ends) that the area flood fill also respects; fliers ignore them. A ramp of
one cell's width passes one unit, like a one-cell gap.
Each tick a walker whose next step climbs moves at uphill times its speed and
one whose step descends at downhill times (slope-speed: 0.8 and 1.2); the
fraction carries over the ticks, so the average is exact. A ranged blow, unit
or tower, from a cell whose ground is higher than the target's deals
high-ground times its damage (1.2), rounded half up; melee only when
ranged-only is false. ground() counts a ramp half a level above its low end.
Fliers neither give nor take the bonus, and spells are unchanged. Buildings
need level ground: every footprint cell at one level, none on a ramp. Groups
line up at the level of the click. Sight ignores heights. Run make -C
simulation elevation.

## Routes

queue_move, queue_attack, queue_attack_mine, queue_gather, queue_resume and queue_build add a
command after the ones the units already have ahead, or start it at once when
they have none. A command that became impossible is skipped. queue_build places
and charges for the site immediately, and its turn only decides when work
starts. One Peasant builds while the rest of its group waits, and another takes
over if it dies. Entering a mine ends the Peasant’s route.
waypoints(id) lists the places left, without revealing hidden enemies.
A group plans its formation again at every point. It waits up to three seconds
for stragglers, or when its way is blocked, then goes on. Points that cannot be
reached are skipped. Any other order makes a unit leave the route.

rally(id, x100, z100) sets a flag on an owned building and clear_rally(id)
removes it. Each recruit gets a move order to the flag when it spawns, so a
group gathers side by side. A Peasant flagged within one unit of an explored
owned mine enters it if space remains. With no path to the flag it stays at the exit.
Run make -C simulation waypoints queue.

## Unit combat

Unit rows accept positive integers team, hp, damage, period (ticks) and
range100 (hundredths, minimum 130 for contact clearance plus a movement step).
Knight defaults are 1, 150, 30, 20 and 210. Team 1 is player-controlled in Godot.
Use attack(id, target) for active opposing units. Pursuit precedes strikes.
Idle defenders retaliate against one in-range attacker, lowest ID first.
Reissuing an attack preserves cooldown. Successful movement cancels pursuit.
Damage resolves simultaneously and dead units leave the snapshot that tick.
Owned buildings are attackable.
Human profiles follow AHBX, AHDX, AHGB, BKP0, BABA and BMSH in the local
unit and building references. human_combat.hpp covers their melee matchups,
armor by attack type and Black Mage hit probability. See reverse-engineering/notes/combat.md.
The fixed seed resets each match. Speed, range and cooldown remain prototype
values. Unknown melee conditions, special multipliers and missile modifiers
other than adjacency are omitted. Untyped sandbox actors retain fixed damage.

## Towers

human_buildings.hpp lists price, build ticks, hits, armor and ground radius of
each building. Towers also have damage, range and speed. The BWTC values come
from the reference; one missile tile is 75 hundredths, as for the mages. The
game's rate of fire per speed point is unknown: 160/(7+speed) ticks is a guess.

A finished tower strikes the enemy given by attack(tower, victim) while it is
in range, or else the nearest one its team sees. garrison(ids, tower) walks up
to four units in and queue_garrison chains it. They leave the snapshot, show in
crew(tower) and change tower(id). unload(tower, unit) brings them back. Units
inside still keep their side alive. The manual gives Peasants no bonus of their
own and no size to cavalry: both are treated as infantry. shots() lists the
missiles of the last tick. Red does not build towers yet.
Run make -C simulation towers.

## Economy

The optional resources object holds nonnegative balances for gold, stone,
metal and crystal. Deposits have a kind, integer world x and z, and a positive
amount. The scene sets separate resources and enemy_resources balances.
A Hero converts known mines in range over 200 ticks, a Palace over 400.
A Hero's radius is 8 units, enough for the four mines around a start position,
plus a fifth of a unit per Command point above 10. A finished Palace converts
within 15 units. conversion_radius(id) gives the radius in hundredths.
A new order cancels the channel. Levels 1–3 pay 0.5, 1 and 2 per second
until stock runs out. Up to eight Peasants can enter an owned mine.
Each adds 0.25 per second and dies on enemy conversion or razing. Dry mines
release workers and pay 0.5 per second. The wallet cap is 1000 plus 500 per
Palace level above one. Full wallets pause extraction. Razing awards up to
75, 150 or 300, consumes twice that stock and leaves a neutral site rebuilding
for 4800 ticks if stock remains. Otherwise the ground is free. Teams remember
only observed states until they scout again.

Pass a Peasant or Hero ID to can_build and build with coordinates in hundredths of world units.
Matches start without a Palace. Either builds one for 100 gold and 100 stone, and a
team may hold several. Construction and
recruitment reserve costs immediately. Sites occupy space from placement and
run independent queues. A blocked exit retries without charging again.

human_buildings.hpp holds the Human tree from Building.cfg and the .bui and
.arm records: price, time, strength, Palace level and what each unit needs.
Reference seconds become 8 ticks per 3, so a Barracks takes 80 ticks.
recruit(id, role) queues a unit and missing(role) names what a team lacks for
it. Palace level one is not checked for buildings. level(team) counts finished
Palaces only.
A building queues up to World::max_queue (99) units, a technical limit, each
paid as it joins; unqueue(id, index) takes one out and gives its price back.
toggle_repeat(id, role) marks a type as repeating (T113): when the queue runs
empty the building trains the marked types in the order they were marked,
cycling, each paid as it starts. Short of resources it waits for that type;
a type it can no longer train is passed over. Units queued by hand go first;
unmarking stops after the unit under way.
Splash around Catapult and Titan targets is 150 hundredths, a guess. Terror,
spells and different walking speeds are not modelled. Run make -C simulation base.

Run make -C simulation economy for the isolated rules and game/verify.sh
for the desktop integration test.

idle_peasants(team) lists Peasants without a path, deposit, site or target.

## Tactical AI and outcomes

The scenario's positive enemy_attack_tick enables elimination rules and
sets the start of red military orders. Load a scenario without that field
for sandbox play. Use load_scene(text,false) for isolated navigation tests.
Team 2 evaluates team 1 every 10 ticks, by distance then ID, skipping
unreachable candidates. The AI uses the same pursuit, collision, damage
and cooldown rules as player attacks. Red follows the same fog as blue (see Vision). The red economy runs from the opening, evaluating
needs every ten ticks. The prototype manages one red Peasant and a camp
near its spawn. Without a Palace, red founds one first, with its Hero when no
Peasant is left. When red's Hero knows no mine to take, it explores unseen
ground within 30 units of the camp. It pays the same prices as blue and follows red_steps through
the whole tree, adding two recruits before each step. It trains the unlocked
unit it has ordered least, up to six troops plus two per Palace level. Red reserves 20 gold for one replacement Peasant from its Palace. Unit names
are those of role_name, with Knight as the default. Run make -C simulation humans
for permissions, ownership, interruption, queue order and enemy spending.

Resolve outcomes after combat, production and scheduled spawns. Count active
units and Palaces. A recruit that arrives this tick counts, an unfinished queue does
not. The terminal states victory, defeat and draw freeze ticks and gameplay
orders until reset. The prototype starts both teams on tick one.

## Vision

The scenario's boolean fog field turns on fog of war. Without it, or with
load_scene(text,false), every team sees the whole map. Each team keeps a
72 by 72 grid of one-unit cells with the last tick each was in sight, so a
cell is Unseen, Explored or Visible. Short, average, long, very long and extreme sight use 9, 10, 12, 14 and 16
world units respectively. Buildings see
12. The distances are prototype values.
Terrain does not block sight.

sight(team, point) reads the grid. view(team) lists what a team may know:
its own entities, enemies in sight and remembered enemy buildings as last
seen. snapshot() is the raw world, for tests and tools. attack rejects
targets the team does not know. A pursuer that loses its target walks to the
last known position and stops. New sites need explored ground.

Red marches on blue's starting position, which is public, then patrols the
ground it has not seen for longest until it finds a target. Navigation still
avoids unseen obstacles for both teams, a small leak accepted for now.
Run make -C simulation vision.

## Two-way gate regression

The crowd suite sends two opposing formations of 50 through a tree wall
with a single opening, first horizontally and then vertically. Explicit
movement orders isolate navigation from attack behavior. A separate
battle enables combat in the same opening. The two-way planner stages
large converging orders on right-hand paths with 240 hundredths of headway,
rounded up to whole ticks at the preceding unit’s pace.
It recognizes aligned edges on cardinal and 45-degree routes with clear exit flanks.
Single-file traffic waits until the preceding formation reaches the exit flank.
Other geography falls back to ordinary navigation. A formation that has
entered the gate keeps its progress when a new order arrives.

## Flight and walls

Eagles, Pegasi and Dragons cross ground obstacles. Only fliers and ranged
attacks can target them. The prototype assumes a Dragon range of 300 and
keeps Titans ground-only. A wall section fills one cell and a line takes
every cell it crosses, so a wall leaves no gap.
The preview and placement use the same line calculation. Construction
skips blocked sites and charges only for sections actually placed.

## Gates

A gate (T114, T118) is a building gate-length cells long (building-grid,
4 by default) and one cell deep, whose price and Peasant work come from
mechanics/gate (80 gold, 160 stone, 50 reference seconds). It runs along
x, or along z when turned (Entity::turned); its footprint is a World::Box
with half sides along each axis, made of one-cell squares for obstacles,
reach and attack range. Other buildings stay square. Peasants and the Hero
build it on free cells, facing as asked, or over their own wall sections:
facing() turns it with the wall under the click, and the sections it
covers are taken down when the site is placed, with nothing paid back. A
section with a wall beside it across the gate (a bend, crossing or thick
wall) refuses it: "Gate must run along a straight wall". Enemy walls and
other buildings stay "Cell occupied". A finished gate is no obstacle for
units of its side, so their routes, groups and area flood fill pass
through it; for everyone else, and for its own side while under
construction, it is a wall. Enemies attack it like any building and a
destroyed gate leaves its cells free. lock_gate(id, true) shuts it to
everyone; it closes once no unit of its side stands in it, so nobody is
shut inside. gate_state(id) is locked, open (a unit of its side within a
cell of it) or closed, for the renderer. The area cache keeps the last
four obstacle sets, as the sides see gates differently. Run make -C
simulation gates.
