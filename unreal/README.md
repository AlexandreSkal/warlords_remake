# Unreal Engine spike (T126)

Evaluation of Unreal Engine 5.9 as the Warlords engine. Nothing here
replaces `game/` yet; the decision goes in `NOTES.md`.

## Install the engine (pc-gamer)

1. Owner: sign in at https://www.unrealengine.com/linux and download the
   5.9 Linux zip (agents never handle the Epic login).
2. Run:

   ```sh
   unreal/scripts/install_engine.sh ~/Downloads/Linux_Unreal_Engine_5.9*.zip
   ```

   It installs to `~/UnrealEngine/UE_5.9`, limits UnrealBuildTool to 16
   parallel compile actions (32 GB RAM) and adds an "Unreal Engine 5.9"
   launcher. It refuses to overwrite an existing install.
3. Test: `bash unreal/scripts/test_install_engine.sh`.

The first editor start compiles shaders once (30-60 min); later starts use
the cache.

## Agent rules for Unreal

- Logic in C++, data in text files (JSON, like `content/`).
- Blueprints only as thin glue: they are binary and agents cannot review
  them.
- Unreal MCP (Epic plugin) serves http://127.0.0.1:8000/mcp to local
  clients only.
