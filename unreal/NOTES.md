# T126 spike notes

Measurements on pc-gamer (Ryzen 9 5900XT 16c/32t, 32 GB RAM + 31 GB zram,
RX 9060 XT 16 GB, RADV Vulkan 1.4, CachyOS, KDE Wayland).

## Install (2026-12-22)

- Zip `Linux_Unreal_Engine_5.9.0.zip`: 41.41 GB, 331,433 files, 87 GB
  unpacked. Build 5.9.0, changelist 61469031.
- `install_engine.sh`: 8 min 21 s, installed size 83 GB.

## Spike project build

- `WarlordsSpikeEditor` Linux Development (5 actions, shared PCH): 35 s.
  RAM peak +3 GB over the 16.9 GB baseline. Unreal Build Accelerator runs
  the actions locally.

## Editor

- Starts on the desktop session with `-vulkan` (needs DISPLAY=:0,
  WAYLAND_DISPLAY=wayland-1 when launched from an agent shell).
- Editor RSS after opening an empty level: 4.8 GB.

## Unreal MCP

- Enabled through the `.uproject` plugins `ModelContextProtocol` and
  `AllToolsets`. Server auto-starts at http://127.0.0.1:8000/mcp,
  loopback only, no authentication.
- 4 meta-tools (`list_toolsets`, `describe_toolsets`, `describe_tools`,
  `call_tool`) over 126 toolsets: actors, levels, assets, materials,
  Blueprint and AnimBlueprint DSL (text form of Blueprints), Blueprint
  diff, IK Rig and IK Retargeter, Control Rig, Sequencer, skeletal mesh,
  physics assets, Niagara, PCG, StateTree, Behavior Tree, GAS, UMG,
  profiling (CSV, GPU, memory, stats), automation tests, Live Coding,
  Python execution.
- Gotchas:
  - The HTTP server rejects headers without a space after the colon
    (`malformed_request_header`).
  - `call_tool` needs `toolset_name` and the short `tool_name`; the full
    `Toolset.Tool` form in `tool_name` returns "not found" in 5.9.0.
  - `execute_python` output goes to the editor log (`LogPython`), not to
    the tool result.
- Probe: three cubes spawned through `AddToSceneFromAsset`, read back
  through `execute_python` at x = 0, 200, 400. `scripts/mcp_call.py` is
  the probe client.

## Still to measure

- Blender Skeleton import and animation playback.
- 400 animated units FPS.
- `simulation/` as a UE module.

## Tripo Studio MCP (2026-12-22)

- Skill `tripo-studio-mcp` 0.1.16 from Tripo-Developer/Tripo-Studio-MCP,
  copied into the user skill folders (Orca profile and `~/.claude`).
- MCP server `tripo` (user scope, Orca profile):
  https://msapi.tripo3d.ai/mcp, OAuth with dynamic client registration.
  `claude mcp login tripo` needs a TTY; from an agent shell run it under
  `script` with `--no-browser` and open the single printed URL (the
  terminal hyperlink repeats the URL, so copying it raw doubles it).
- 40 tools: text/image/multiview to model, texture, PBR, remesh, smart
  low poly, UV unwrap, segment, rig, motion presets, text to motion,
  retarget, export (glb, fbx, usdz), uploads. The Tripo DCC Bridge is not
  needed (Windows/macOS only).
- Read-only check passed: model assets and model tasks listed (0 each on
  a new account).
