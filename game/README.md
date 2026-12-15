# Warlords desktop prototype

Use Linux x86_64 and [Godot 4.5.1 stable](https://github.com/godotengine/godot/releases/tag/4.5.1-stable).
Download Godot_v4.5.1-stable_linux.x86_64.zip and SHA512-SUMS.txt from that release.
Run the following from the download directory.

    grep ' Godot_v4.5.1-stable_linux.x86_64.zip$' SHA512-SUMS.txt | sha512sum -c -
    unzip Godot_v4.5.1-stable_linux.x86_64.zip
    install -Dm755 Godot_v4.5.1-stable_linux.x86_64 ~/.local/bin/godot
    export PATH="$HOME/.local/bin:$PATH"

From repository root run `game/smoke.sh` for import and headless startup.
Run `godot --path game` on the desktop.
