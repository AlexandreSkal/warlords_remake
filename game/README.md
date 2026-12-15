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
See simulation/README.md for standalone commands.

## Desktop verification

After the one-time setup above, run `game/verify.sh` from the repository root.
It builds and tests the standalone core, rebuilds the adapter, checks the staged
fixture, imports the project, launches headlessly and tests the preview, native
snapshot, frame schedules, reset and RTS controls. Run `game/verify.sh --check-only` to
diagnose an existing build. Run `game/verify_test.sh` to also exercise the
missing-library diagnostic in a temporary directory.

For a desktop check run `godot --path game --resolution 1920x1080`.
Expect two blue units, one red opponent and a tower with a gold flag, visible above the terrain.
Press Enter twice. Each reset should return to exactly five actors and eight deposits after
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
- Right-click the red unit to attack. It retaliates when in range. Ground orders disengage.
- Health bars follow units. Floating numbers show damage. Defeated units disappear.
- Try a duel, reset, then attack with both blue units. The tower stays neutral.
- Pan with WASD or the arrow keys. Scroll to zoom. Enter resets the demo.

Units route around trees, the tower and other units. A group forms a line
with 1.5 units between centers. An aligned line follows a shared route when
it fits. Otherwise units take individual paths and regroup. Blocked clicks
use nearby free slots within ±18 world units. If no route exists, the previous
order remains active.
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
  and press T or click its recruitment button. The starting tower is neutral.
- Press P at a barracks to train a Peasant for 10 gold.
- Barracks train Knights for 20 gold and 10 metal. Shrines train purple-crested
  Black Mages for 20 gold and 10 crystal. Black Mages have longer reach and less health.
- Each site queues up to five recruits, three seconds each. Clear an exit
  if a completed recruit cannot spawn. Enter resets all progress.

## Skirmish

Both sides play Humans with provisional models. Only Peasants can gather or
build. Knights and Black Mages serve as troops. Peasants have 75 health and 10 damage versus 100 and 20 for a blue Knight. No special worker exceptions
are assigned. The red Peasant starts in the eastern clearing with no stock,
gathers, constructs a barracks and then expands into a shrine.
The playable area spans 48 by 48 units. Pan east to find the red camp at x=19.
Red saves 10 gold for a replacement Peasant. With a completed barracks,
it queues one replacement after a loss, even during shrine construction.
Losing the worker before the barracks opens can stop the economy.

The starting red Knight retaliates immediately if attacked. After the 60-second
countdown it actively pursues the closest reachable blue unit and retargets
as the situation changes. Its reach is 2.6 world units versus a blue Knight's
2.1. Give attack orders to close the distance or train longer-range Black Mages.

Eliminate all red units, including the eastern Peasant, to win. Losing the last active blue unit ends the
match even if buildings or queued recruits remain. A simultaneous wipe is
a draw. The result freezes the field. Press Enter to start a fresh match.
