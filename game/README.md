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

Press Enter to reset. Each tick is 50 ms. Close Godot before rebuilding.
The build uses godot-cpp godot-4.5-stable at e83fd0904c13356ed1d4c3d09f8bb9132bdc6b77
in ~/.local/opt/warlords/godot-cpp (override with GODOT_CPP).
It stages content/prototype/scene.json in game/bin. Rebuild after fixture changes.
The bridge exposes reset(json), step(), tick(), attack(id, target) and snapshot() rows [id, type, x, z, team, hp, max_hp, role].
The client draws view(), which holds only what blue knows and adds an in-sight flag to each row. vision() returns the fog grid.
See simulation/README.md for standalone commands.

## Desktop verification

After the one-time setup above, run `game/verify.sh` from the repository root.
It builds and tests the standalone core, rebuilds the adapter, checks the staged
fixture, imports the project, launches headlessly and tests the preview, native
snapshot, frame schedules, reset and RTS controls. Run `game/verify.sh --check-only` to
diagnose an existing build. Run `game/verify_test.sh` to also exercise the
missing-library diagnostic in a temporary directory.

For a desktop check run `godot --path game --resolution 1920x1080`.
Expect two blue units and a four-tower Palace in a clearing of visible ground, black fog around it.
Press Enter twice. Each reset should return to exactly three actors and twelve deposits after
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

## Phase 2 controls

- Left-click a unit or drag a box around both. Green rings show selection.
- Left-click empty ground to clear. Right-click ground to move or redirect.
- Hold Shift to chain commands: move, attack, gather, build or resume a site, in
  any order. For example press B, Shift-click a site, then Shift plus right-click
  where the Peasant should go next. Chained sites are placed and paid for at the
  click. Green dots mark the places ahead of the selected units. An order
  without Shift drops the rest, but placed sites stay.
- Gathering never ends by itself. A new command interrupts it, unless it was
  already chained when the gathering began: then the deposit runs out first.
- Select a Palace, barracks or shrine and right-click the ground or minimap to
  plant a flag. Its recruits walk there. Peasants flagged to a deposit gather
  from it. Right-click the building to remove the flag.
- Right-click a red unit or building to attack. Units retaliate in range. Ground orders disengage.
- Health bars follow units. Floating numbers show damage. Defeated units disappear.
- Try a duel, reset, then attack with both blue units.
- Pan with WASD or the arrow keys. Scroll to zoom, from a close view to the whole map. Enter resets the demo.
- Unseen ground is black. Explored ground is grey and keeps terrain, deposits and
  enemy buildings as last seen. Enemy troops show only in sight of your units or buildings.
- Click the minimap below the match timer to center the camera. Right-click it
  to move the selection there.
- Ctrl plus a digit saves the selected units or building as a group. Shift plus
  the digit adds to it. The digit selects the group and a double press centers
  the camera. Saved groups appear above the command panel and can be clicked.
  With a barracks or shrine selected, 2 through 5 recruit instead.
- Press the period key or the Idle button to find the next idle Peasant.

The bottom command panel shows total selection health and available actions.
Select a Palace for upgrades, a production building for its recruits, or a
Peasant to build. Click the highlighted command choices or use their keys.

- G selects aggressive stance. Idle units seek enemy troops within twelve world units.
- F selects defensive stance, ends pursuit and retains in-range retaliation.
- Select two or more units and use L for line or C for column. The choice
  applies to subsequent movement orders until changed or reset. Obstacles
  may force a different orientation. Right-click the destination.

Units route around trees, buildings and other units. Up to ten units form a line
with 1.5 units between centers. An aligned line follows a shared route when
it fits. Otherwise units take individual paths and regroup. Blocked clicks
use nearby free slots within ±36 world units. If no route exists, the previous
order remains active.
Larger groups of up to 100 units spread into ranks with 2.4 units between centers.
Above 25 actors, only damaged troops show individual health bars.
The camera starts at size 21 and supports zooming out to 28.
Rebuild with game/verify.sh after updating the native simulation, then
relaunch Godot. A running instance retains its previously loaded extension.

## Economy

Select a blue Peasant (straw hat) and right-click a labeled deposit. Up to four workers can
gather at one deposit. Each adds 10 per second after arrival until redirected
or depleted. No return trip is required. The opening stock supports a first
building and recruit.

- With a Peasant selected, press B for a barracks or H for a shrine. Each costs 50 gold and 30 stone.
  Click a green location. A red footprint is blocked. Esc or right-click cancels.
- Construction takes four seconds after the Peasant arrives. A new order
  pauses work. Right-click the site with a Peasant to resume. Select the building
  and press T or click its recruitment button.
- Press P at your Palace to train a Peasant for 10 gold.
- Barracks train Knights for 20 gold and 10 metal. Shrines train purple-crested
  Black Mages for 20 gold and 10 crystal. Black Mages have longer reach and less health.
- Each site queues up to five recruits, three seconds each. Clear an exit
  if a completed recruit cannot spawn. Enter resets all progress.

## Towers

With a Peasant selected, press R for a Tower: 350 gold, 250 stone and ten
seconds of work. It shoots the nearest enemy in sight and in range.

- Select it to see its range as a yellow circle. Right-click an enemy to make
  it the preferred target.
- Select units and right-click the tower to send them in, up to four. Each one
  adds the bonus from the WBC2 manual. A spellcaster changes the missile.
- Press N to send everyone out, or click one unit's button. The crew of a
  destroyed tower ends up on its ground, unharmed.

## Skirmish

Both sides play Humans with provisional models. Only Peasants can gather or
build. Knights and Black Mages serve as troops. Both camps have a Palace (500 HP).
Click yours and press P to train a Peasant. Red starts with 10 gold and
keeps a worker reserve for recovery, including before its barracks opens.
Barracks (600 HP) and shrines (500 HP) can be attacked during construction.
Destruction cancels the site's queue and frees its footprint.

Pan east to reach the red camp on the 72 by 72 map. Red troops advance
after 60 seconds. Both teams use the same Human combat profiles.
Eliminate enemy units and their Palace to win. The other buildings and
pending recruits do not keep a side alive. A simultaneous wipe is a draw.
Press Enter to restart.

## Palace progression

Select an idle Palace and press U or click the upgrade button. Each upgrade
occupies the Palace for five seconds, adds 100 HP and preserves damage.
The unlock order and prices are prototype choices. Both camps use these rules.
Select the listed building and click a recruit above the command bar or press its level number on the keyboard (2 through 5).
The starting Knight and Black Mage remain available at level 1.

| Level | Upgrade gold / stone | HP | Unlock | Building |
| --- | --- | --- | --- | --- |
| 2 | 40 / 20 | 600 | Mercenary | Barracks |
| 3 | 60 / 30 | 700 | Red Mage | Shrine |
| 4 | 80 / 40 | 800 | White Mage | Shrine |
| 5 | 100 / 50 | 900 | Knight Lord | Barracks |

Mages currently use basic ranged attacks. Losing the Palace prevents new
advanced orders. Previously paid recruits can still finish training.

The advanced recruits cost 15, 25, 25 and 40 gold in level order, plus
10 metal at a barracks or 10 crystal at a shrine. White Mage has the same
basic damage and range as Black Mage with stronger physical armor. Knight
Lord costs as much gold as two Knights and uses one production slot.
