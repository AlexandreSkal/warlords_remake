# Warlords desktop prototype

Use Linux x86_64 and [Godot 4.5.1 stable](https://github.com/godotengine/godot/releases/tag/4.5.1-stable).
Download Godot_v4.5.1-stable_linux.x86_64.zip and SHA512-SUMS.txt from that release.
Run the following from the download directory.

    grep ' Godot_v4.5.1-stable_linux.x86_64.zip$' SHA512-SUMS.txt | sha512sum -c -
    unzip Godot_v4.5.1-stable_linux.x86_64.zip
    install -Dm755 Godot_v4.5.1-stable_linux.x86_64 ~/.local/bin/godot
    export PATH="$HOME/.local/bin:$PATH"

Install Git, GNU Make, g++, Python with venv and JsonCpp development files
(Arch: git make gcc python python-pip jsoncpp). From repository root:

    python -m venv ~/.local/opt/warlords/venv
    source ~/.local/opt/warlords/venv/bin/activate
    pip install scons==4.9.1
    bridge/build.sh
    game/smoke.sh
    godot --headless --path game --script scenario_test.gd
    godot --path game

bridge/build.sh records an md5 of every input in game/bin/build.stamp. At start the game compares them
(game/build_check.gd) and shows an "Out-of-date build" banner when sources or balance files changed since,
including Hub edits. Close Godot, run bridge/build.sh and start again.

Restart from the Esc menu. Each tick is 50 ms. Close Godot before rebuilding.
The build uses godot-cpp godot-4.5-stable at e83fd0904c13356ed1d4c3d09f8bb9132bdc6b77
in ~/.local/opt/warlords/godot-cpp (override with GODOT_CPP).
It stages content/prototype/scene.json in game/bin. Rebuild after fixture changes.
It also stages content/balance/units and content/mechanics in game/bin/content.
reset() reads unit and mechanic values from them each time, so run bridge/build.sh
(or copy the folders) after a Hub edit and press Enter. A bad file makes reset fail.
The bridge exposes reset(json), step(), tick(), attack(id, target) and snapshot() rows [id, type, x, z, team, hp, max_hp, role].
night() and daylight_change() give the time of day: the top right panel shows
Day or Night and the time left, and night dims the sun and turns the light blue.
The client draws view(), which holds only what blue knows and adds an in-sight flag to each row. vision() returns the fog grid.
While a building is placed, its ghost snaps to the map cells with site(kind, x, z)
and white lines show the cells around it; cell() and cells(kind) give the cell
side and a footprint. See simulation/README.md for standalone commands.
Raised ground (T107): grounds() gives each map cell's ground (0, 2, 4 for low,
middle, high; odd on a ramp) and ground_height(x, z) the height in levels.
terrain.gd draws plateau tops, ramps and rock walls at 1.2 world units a level
after every reset; units, trees, mines, ghosts and markers stand on it, and
clicks follow the view ray to the first raised surface. The fog veil is still
drawn at height 0, so over a hill it sits slightly offset.

## Start screen, settings and menu (T119)

The game opens on the start screen (start_screen.tscn, the main scene): Play
starts the skirmish (main.tscn, which tests still load on their own),
Settings and Quit. Settings: conversion radius always shown or only while Alt
is held (this covers the old T110 backlog item), window or fullscreen, and
the window size 1280x720, 1600x900 or 1920x1080 (fullscreen uses the
desktop's). Each change is applied and saved at once in user://settings.cfg;
the start screen loads and applies the file. A match loaded without the start
screen uses the defaults (radius always shown).

Esc in a match first cancels placement or targeting; otherwise it opens the
menu: Continue (or Esc), Restart match, Settings (Esc or Back returns),
Back to start screen. The match waits while the menu is open. Space no
longer restarts. Files: settings.gd, settings_panel.gd, start_screen.gd,
game_menu.gd, menu_style.gd (WBC2-like brown and gold, to be restyled by T120).
Tests: start_screen_test.gd, menu_test.gd, camera_test.gd (arrows, edge, not
WASD); they use their own settings files and delete them.

## Desktop verification

After the one-time setup above, run `game/verify.sh` from the repository root.
It builds and tests the standalone core, rebuilds the adapter, checks the staged
fixture, imports the project, launches headlessly and tests the preview, native
snapshot, frame schedules, reset and RTS controls. Run `game/verify.sh --check-only` to
diagnose an existing build. Run `game/verify_test.sh` to also exercise the
missing-library diagnostic in a temporary directory.

For a desktop check run `godot --path game --resolution 1920x1080`.
Expect two blue units, a Peasant and the Hero, in a clearing of visible ground, black fog around it.
There is no Palace yet. A pale ring around the Hero shows how far it converts.
Press Esc and Restart match twice. Each reset should return to exactly two visible actors and four visible mines after
one tick. Close the window and check `git status --short` for generated files.
For a reproducible image run
`godot --path game --resolution 1920x1080 --script scenario_test.gd -- --capture`.
The result is /tmp/warlords-demo.png.

## Replacing Godot

Keep simulation/ and content/prototype/scene.json. Link JsonCpp in the new
C++20 host and call load_scene with the document text. Advance World by one
step per 50,000 accumulated microseconds, retaining the remainder. Render
snapshot entries by stable id and map type to local assets. On reset replace
the world from the fixture and clear cached visuals. Port the input handling,
camera, meshes and adapter. Compare the new host with the standalone tests
before changing simulation rules.

## Key map (T104)

Digits are for control groups, F keys run the actions of the selection, and
plain letters give generic orders.

| Keys | What they do |
|---|---|
| 1-9 | Select a control group; press twice to centre the camera |
| Ctrl + 1-9 / Shift + 1-9 | Save the selection as a group / add it to the group |
| F1-F9 | The actions shown on the command panel, numbered on each button |
| Tab | Next page of actions, when there are more than nine |
| Shift + any order | Queue it after the orders ahead (right-click, F keys, placements) |
| Ctrl + a recruit's F key (or Ctrl + click) | Mark that unit type as repeating, or clear the mark (T113) |
| Backspace | Remove the last unit queued in the selected building, price back |
| T | Attack a mine (click it) |
| G / F | Aggressive / defensive stance |
| L / C | Line / column formation |
| . | Next idle Peasant |
| Esc | Cancel placement or targeting; otherwise open the menu (T119) |
| Arrow keys | Move the camera (so do the mouse at the screen edge and middle drag) |
| Alt (held) | Show the conversion radius, when Settings hide it |
| Enter | Play again after a victory or defeat |

A building queues up to 99 units (a technical limit); each recruit button
shows how many of its type are queued, and a loop mark when the type repeats.
Under the buttons the queue panel shows the first six units, the first with
its progress, a +N counter for the rest, and the repeat cycle. Right-click a
queued unit to remove it; its price comes back. When the queue runs empty the
building trains the repeating types in the order they were marked, cycling,
each paid as it starts; short of resources it waits. Units queued by hand go
first. Clearing a mark stops after the unit under way. WBC2 has one
Continuous Production box per building instead (see
reverse-engineering/notes/gameplay.md).

What the F keys hold depends on the selection:

- A building: its recruits in order, then Upgrade, Convert (Palace), up to
  three studies, the Market pair and sale, Unload all and one key per unit in
  a tower. At the Palace: F1 Peasant, F2 Upgrade, F3 Convert, F4 onwards research.
- Units: the actions of every type selected, grouped by type in this order:
  Hero (Convert, then the building menu and Repair), Peasant (building menu:
  F1 Palace, F2 Barracks, F3 Smithy, F4 Archery Range, F5 Stables, F6 Market,
  F7 Cathedral, F8 Library, F9 Tower; Tab: F1 Eyrie, F2 Wall, F3 Gate, F4 Repair),
  White Mage, Red Mage, Black Mage (their spells). An action shared by two
  types is listed once. A Hero alone has F1 Convert and the menu from F2.
- A spell key makes one mage of that type cast: the one closest to the cursor
  that has the mana. The others keep their orders.

Shift chains every command: move, attack, build, gather, garrison, convert,
spells and repair. For example, with a Red Mage, Shift + right-click a point,
Shift + its Ring of Fire key, Shift + right-click another point: the mage walks,
casts where the first walk ends, then walks on. A queued conversion takes what
is in reach where the walk ends. A queued spell with nobody able to cast is skipped.

## Phase 2 controls

- Left-click a unit or drag a box around both. Green rings show selection.
- Left-click empty ground to clear. Right-click ground to move or redirect.
- Hold Shift to chain commands: move, attack, gather, build or resume a site, in
  any order. For example press F2 (Barracks), Shift-click a site, then Shift plus right-click
  where the Peasant should go next. Chained sites are placed and paid for at the
  click. Green dots mark the places ahead of the selected units. An order
  without Shift drops the rest, but placed sites stay.
- A Peasant stays in the mine after entering it.
- Select a Palace or production building and right-click the ground or minimap to
  plant a flag. Its recruits walk there. Peasants flagged to an owned mine enter
  it if a place is free. Right-click the building to remove the flag.
- Right-click a red unit, building or mine to attack. Units retaliate in range. Ground orders disengage.
- A health bar appears over anything hurt (units, buildings, temples, mines) and hides again at full health. The selection panel always shows health. Floating numbers show damage. Defeated units disappear.
- Try a duel, reset, then attack with both blue units.
- Pan with the arrow keys or the mouse at the screen edge (WASD is kept for hotkeys). Scroll to zoom, from a close view to the whole map. Middle drag pulls the map along.
- Unseen ground is black. Explored ground is grey and keeps terrain, deposits and
  enemy buildings as last seen. Enemy troops show only in sight of your units or buildings.
- Click the minimap below the match timer to center the camera. Right-click it
  to move the selection there.
- Ctrl plus a digit saves the selected units or building as a group. Shift plus
  the digit adds to it. The digit selects the group and a double press centers
  the camera. Saved groups appear above the command panel and can be clicked.
  Digits select groups even with a building selected; recruits are on F keys.
- Press the period key or the Idle button to find the next idle Peasant.

The bottom command panel shows total selection health and available actions.
Select a Palace for upgrades, a production building for its recruits, or a
Peasant to build. Click the highlighted command choices or use their keys.

- Research: a selected Palace, Smithy, Stables, Archery Range, Market or
  Cathedral offers up to three studies on the F keys after its recruits. A study occupies the
  building, is paid once and improves units alive and to come.
- Convert (F1 on a Hero, F3 on the Palace) converts the mines and enemy buildings in
  reach, the enemy Palace included. A converted building keeps its hit points;
  its queue and research are lost and its garrison is put out. A building of
  another race would count as owned but offer nothing.
- Mages hold up to 40 mana, start full and regain one a second. With mages
  selected, each spell has its own F key and one mage of its type casts it:
  White Mage Heal Group (15); Red Mage Ring of Fire (30) and Resist Fire (7);
  Black Mage Hand of Ice (10) and Drain Mana (12). Black Mages gain 5 mana per
  kill. A dying Sirian explodes and hurts every unit around it.
  Idle White Mages cast it by themselves when an ally near them is hurt.
- Sirians and Dragons cause Terror: struck enemies run away at -2 speed for
  15 compressed seconds, with a violet health bar, and cannot attack.
- Market, after Trade: one F key picks the pair (Gold → Metal and so on), the
  next sells 100 for 50, Shift with it sells 500. Purchases stop at the stock cap.

- G selects aggressive stance. Idle units seek enemy troops within twelve world units.
- F selects defensive stance, ends pursuit and retains in-range retaliation.
- Select two or more units and use L for line or C for column. The choice
  applies to subsequent movement orders until changed or reset. Obstacles
  may force a different orientation. Right-click the destination.

Units route around trees, buildings and other units. Up to ten units form a line
with 1.5 units between centers. An aligned line follows a shared route when
it fits. Otherwise units take individual paths and regroup. Blocked clicks
use nearby free slots on the map. If no route exists, the previous
order remains active.
Larger groups of up to 100 units spread into ranks with 2.4 units between centers.
The camera starts at size 21 and supports zooming out to 28.
Rebuild with game/verify.sh after updating the native simulation, then
relaunch Godot. A running instance retains its previously loaded extension.

## Economy

Select the Hero and click Convert or press F1. After 10 seconds, all known
mines in reach switch sides. A new order interrupts conversion. Each side
starts with 300 of each resource and no Palace. The four nearby mines are
level 3. Explore to find more.

The pale rings show how far your Hero and each finished Palace convert. The
Hero's ring (8 units) reaches the four start mines; Command widens it. A
Palace converts within 15 units in 20 seconds and trains nothing meanwhile.

Select a Peasant and press F1 (F2 with the Hero) or click Palace, then click a green
location, to found a Palace for 100 gold and 100 stone. You may build several.

Owned mines produce 0.5, 1 or 2 resources per second at levels 1, 2 or 3.
Right-click an owned mine with a Peasant selected to send it inside.
Each of up to eight Peasants adds 0.25 per second. They die if the mine
changes hands or is razed. When stock runs dry, workers leave and income
falls to 0.5 per second. Click a mine to inspect it. Select a fighter, press
T or click Attack mine, then click a visible mine. Even your own mines are
valid targets. Right-click (Shift to queue) attacks a visible enemy mine. With stock remaining, the mine rebuilds after 240 seconds.
Otherwise it disappears. Storage starts at 1000 per resource and grows by
500 per Palace upgrade. A full wallet stops extraction.

- Select Peasants or the Hero to see the building menu. Click a button or press its
  F key (shown on it; Tab for the second page), then click a green location. A red footprint is blocked and the status line
  says why: not enough of a resource, Palace level, map edge, unexplored ground,
  ground not level, cell occupied, units, trees or a mine in the way, or no way
  for the builder to reach it (T112). A refused click keeps placement on. Esc or
  right-click cancels. Prices and requirements follow WBC2 and show on the buttons.

  | Peasant key | Building | Palace | Trains |
  |---|---|---|---|
  | F1 | Palace | - | Peasant (F1 with the Palace selected) |
  | F2 | Barracks | 1 | Pikeman, Squire (needs an Archery Range) |
  | F3 | Smithy | 1 | Catapult (needs a Library) |
  | F4 | Archery Range | 2 | unlocks the Squire |
  | F5 | Stables | 2 | Mercenary, Knight (Cathedral), Knight Lord (Cathedral and Library) |
  | F6 | Market | 2 | nothing yet, research comes with T084 |
  | F7 | Cathedral | 3 | Sirian, the Titan (Palace 5, one at a time) |
  | F8 | Library | 4 | White Mage, Red and Black Mage (Palace 5) |
  | F9 | Tower | 1 | holds four units |
  | Tab, F1 | Eyrie | 3 | Eagle, Pegasus (Eyrie 2), Dragon (Eyrie 3) |
  | Tab, F2 | Wall | 1 | click for one section or drag a line |
  | Tab, F3 | Gate | 1 | your units pass, enemies do not |

- Select a building and press F1, F2 or F3, or click, to train its units. Press F1
  at the Palace for a Peasant. A gray button names what is missing.
- Construction takes 4 to 10 seconds of a Peasant's work. A new order pauses
  it. Right-click the site with a Peasant to resume.
- Each building queues up to five recruits. Clear an exit if a finished recruit
  cannot leave. Enter resets all progress.

Select the Eyrie and press F4 at Palace levels 4 and 5 to upgrade it.
Hold Shift when releasing a wall drag to queue construction. Each valid
section costs 20 gold and 40 stone. Blocked sections leave gaps.

Gates (T114, T118): a gate is 4 cells long and 1 deep (gate-length in
content/mechanics/building-grid.json). Place a Gate (Tab, F3 for a Peasant) on
your own straight wall: the ghost turns with the wall and the gate replaces
the 4 sections it covers, with no refund; a bend refuses it. On free ground R,
or the "R Turn gate" button, turns it. It costs 80 gold and 160 stone and 50 s
of work (content/mechanics/gate.json). Your units walk through all 4 cells,
side by side, and the door opens while they pass; enemies must go round or
break it, and a destroyed gate leaves a 4-cell gap. Select the gate and press
F1 or click Lock gate to shut it to everyone (an iron bar shows); it closes
once your units in it have left. F1 again unlocks it.

## Repair

Peasants and the Hero repair damaged buildings of their own for free, 10 hit
points a second each (a guess). Select them, press Repair (Peasants: Tab, F3)
and click the building, or right-click it with Peasants selected. Shift queues
it. The health bar hides again when the building is whole.

## Towers

With a Peasant selected, press F9 for a Tower: 350 gold, 250 stone and ten
seconds of work. It shoots the nearest enemy in sight and in range.

- Select it to see its range as a yellow circle. Right-click an enemy to make
  it the preferred target.
- Select units and right-click the tower to send them in, up to four. Each one
  adds the bonus from the WBC2 manual. A spellcaster changes the missile.
- Press F1 (Unload all) to send everyone out, or a unit's own F key or button. The crew of a
  destroyed tower ends up on its ground, unharmed.

## Skirmish

Both sides play Humans with provisional models. Only Peasants can staff mines.
Peasants and the Hero build. Neither camp starts with a Palace (500 HP): red
founds its own. Click yours and press F1 to train a Peasant. Red starts with 300 of each resource and
keeps a worker reserve for recovery, including before its barracks opens.
Buildings can be attacked during construction.
Destruction cancels the site's queue and frees its footprint.

Pan east to reach the red camp on the 216 by 216 map, about 120 units away. Red troops advance
after 60 seconds. Both teams use the same Human combat profiles.
Eliminate enemy units and their Palace to win. The other buildings and
pending recruits do not keep a side alive. A simultaneous wipe is a draw.
Press Enter to restart.

## Common temples

Four neutral temples stand on the map: Celestial and Dragon on the blue half,
Elemental and Infernal on the red half. A Hero or a Palace (Convert) converts one in
reach like a mine; select it and press F1 to F4 to train Archons, Dragons,
Elementals or Daemons. Any race may use a temple. A destroyed temple stays a
ruin for 240 seconds and comes back neutral.

## Palace progression

Select the Palace and press F2. The four upgrades cost 300 gold + 100 stone,
500 + 100, 1000 + 200, and 1000 gold + 500 of everything else. Each adds 100 HP
and opens the buildings and units of its level. The Palace trains nothing
while it grows. Pikemen do triple damage to cavalry, the Titan ignores armor
and Catapult stones also hit the enemies around the target.
