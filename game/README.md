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
The bridge exposes reset(json), step(), tick() and snapshot() rows [id, type, x, z].
See simulation/README.md for standalone commands.
