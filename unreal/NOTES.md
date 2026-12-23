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

## Playable Tripo Skeleton (2026-12-23)

- Source: owner's Tripo export `skeleton 2.zip` (FBX + 2K PBR textures),
  80k faces, already rigged with the UE5 Mannequin bone names (87 bones)
  and one clip, `hit_to_head`. Kept in `WarlordsSpike/SourceArt/`
  (ignored, owner asset).
- Tripo's FBX imports with a scale of 100 on `root` and bones in metres.
  Retargeted clips drop that scale and the mesh collapses to ~1 cm.
  `scripts/blender/fbx_for_unreal.py` re-exports it in centimetres
  (scene unit 0.01, transforms applied, FBX_SCALE_NONE) at 1.80 m; then
  every bone has scale 1.
- `scripts/setup_spike_content.sh` copies the engine's Third Person
  template (Manny, input, level). Template files are read-only and must be
  made writable or the editor cannot save them.
- `scripts/ue/setup_skeleton2.py` (run with `scripts/run_py.sh`, editor
  open) imports the mesh, calls
  `IKRetargetBatchOperation.auto_generate_retarget_assets` (both skeletons
  matched the "Fortnite Humanoid" template), retargets `ABP_Unarmed` and
  its 21 clips (idle, walk and jog in 8 directions, jump, fall, land), and
  makes `BP_Skeleton2Character` the game mode pawn. No credits spent; no
  Blueprint edited by hand.
- Checked in Play: the Skeleton stands in idle at 1.80 m, facing forward.
- Agents see the game through `SceneCaptureToolset.CaptureGameViewport`
  (needs the PIE world from `ListWorlds`).

## RTS sample with Skeleton units (2026-12-23)

- UE 5.9 ships a free top-down strategy sample as the Third Person
  template's Strategy variant (`Templates/TemplateResources/Standard/
  Variant_Strategy`). `scripts/setup_strategy_content.sh` copies it to
  `/Game/Variant_Strategy`; its level `LVL_Strategy` was the startup
  map until Dark Plains. It brings an RTS camera, click and box selection, right-click move
  orders that spread a group with an Environment Query, and 6 sample
  units (Manny/Quinn).
- `scripts/ue/add_skeleton_units.py` makes `BP_SkeletonUnit` (child of
  `BP_StrategyUnit`) and places 5 at the player start. The sample's
  construction script replaces the mesh with Manny or Quinn, and a class
  default alone does not survive it; `ue/dsl/BP_SkeletonUnit.dsl`
  overrides the construction script to set the Skeleton mesh.
- The Blueprint DSL toolset reads and writes Blueprint graphs as text
  (Read showed the whole BP_StrategyUnit graph), so Blueprint changes can
  be reviewed in git as `.dsl` files.
- Checked in Play: 5 Skeletons idle at the start, and a move order sends
  them running as a group around the walls (navmesh path following).
- `scripts/launch_editor.sh` opens the editor and waits for MCP: a
  relaunch right after closing fails to bind port 8000 unless it waits
  for the old sockets to clear.

## Dark Plains RTS map (2026-12-23)

`/Game/Warlords/Maps/L_DarkPlains` is now the startup map: a 504 m
dark-fantasy plain with two flat base clearings (south and north), a
muddy road between them, five lakes, low hills, spruce groves and a
dense forest rim. Cold low sun, fixed exposure, desaturated grade, long
hard shadows. Rebuild it in this order (editor open):

1. `python3 scripts/terrain/make_dark_plains.py WarlordsSpike/SourceArt/Terrain`
   (heightmap, layer weights, tree and rock positions; seed 7).
2. `python3 scripts/terrain/make_dark_textures.py` (tileable grass, mud,
   rock, macro and ripple textures from periodic noise).
3. `scripts/run_py.sh scripts/ue/make_dark_materials.py` (imports them;
   builds `M_DarkPlains_Landscape` and `M_DarkWater`).
4. `scripts/run_py.sh scripts/ue/build_dark_plains.py` (level from scratch).
5. `python3 scripts/ue/rebuild_nav.py`, then
   `scripts/run_py.sh scripts/ue/add_skeleton_units.py`.
6. Once per project: `python3 scripts/ue/tune_strategy_camera.py`.

Findings:
- The PCG Biome sample's landscape material is flat colour with no
  textures, and its pine, broadleaf trees and saplings use leaf cards
  that read as loose green squares from above. Only `PCG_Spruce_01` and
  `PCG_Boulder_01` are used. The Water plugin is enabled but unused (the
  lakes are one plane with `M_DarkWater`).
- The Strategy camera is orthographic. Its zoom changes the ortho width,
  clamped to 10-25 m, which is too close for a 504 m map;
  `tune_strategy_camera.py` widens it to 15-90 m (default 30 m) and pans
  faster. Judge screenshots by ortho width, not camera height.
- A hard cut where the lake basin meets the plain left a 1.6 m step that
  the slope test painted as a rock wall; the basin now blends over a
  wide band.
- The nav mesh does not follow an imported landscape. A
  `RebuildNavigation` issued from the script that made the landscape
  covered only 20 m; from a later call it covers the map, hence
  `rebuild_nav.py` as its own step. Checked in Play: move orders succeed
  at the south base and on the road.
- `les.new_level()` can create the asset without opening it. The first
  build then wrote the terrain into `LVL_Strategy`; that level was
  restored with `setup_strategy_content.sh` (its 5 Skeleton units were
  not re-added). `build_dark_plains.py` now refuses to run unless the
  open world is `L_DarkPlains`.

## Dwarf Infantry units (T134, 2026-12-22)

The Dwarf Infantry (T130 gear, T132 attack) joins the Skeletons as RTS
units. Steps 2-4 ran on 2026-12-22 once the T126 session closed.

1. `blender -b --factory-startup --python-exit-code 1 -P
   scripts/blender/export_dwarf_infantry.py -- WarlordsSpike/SourceArt/DwarfInfantry`
   writes `SK_DwarfInfantry.fbx` (rig, body, Idle 1-369, Walk 1-57,
   Attack 1-29) and one `SK_DwarfInfantry_<gear>.fbx` per gear piece, in
   centimetres with bone scale 1. `scripts/test_export_dwarf.sh` checks
   the files by re-importing them (55 checks: size, scale, actions, the
   hand and pelvis match the source blend at the hit frame, each gear
   piece weighted 1.0 to its bone and following it rigidly). Done; the
   files are in place.
2. `scripts/run_py.sh scripts/ue/setup_dwarf_infantry.py`: imports body
   and gear to `/Game/Warlords/DwarfInfantry`, retargets `ABP_Unarmed`
   from Manny, makes `BP_DwarfUnit` (child of `BP_StrategyUnit`) with
   gear components Helmet, Weapon, Shield and the dwarf Attack as
   Response Animation. Done: gear imported on the dwarf skeleton,
   `ABP_Unarmed` and 21 clips retargeted (Fortnite Humanoid template on
   both sides).
3. Write `scripts/ue/dsl/BP_DwarfUnit.dsl` into `BP_DwarfUnit` through
   `BlueprintToolsets.BlueprintDslToolset.Write`: sets the dwarf mesh
   (the sample's script would swap it for Manny) and the leader pose of
   the gear components. Done; the write warns that the parent's
   BeginPlay/Overlap/Tick entries were kept (upsert), which is wanted.
4. `scripts/run_py.sh scripts/ue/add_dwarf_units.py` places 5 dwarves
   3 m in front of the Skeletons on the open level. Done, Dark Plains
   saved.

Gear: Unreal gets no sockets from Blender empties. Each piece is a
skeletal mesh on the dwarf skeleton, skinned 1.0 to its socket's bone at
its rest-pose place, following the body with Set Leader Pose. A tier swap
is a change of the component's mesh (`gear-tiers.json`).

Checked in Play (captures in `unreal/captures/t134-*.jpg`):
- facing: toes 12.5 cm ahead of the foot along the actor's forward, as
  the Skeletons (11.6 cm); head bone 116 cm above the feet (Skeleton 163);
- gear: Helmet, Weapon and Shield present on all 5; each stays 0.00 cm
  from its bone on the body while running and during Attack (leader pose);
- move orders (`Move Unit To`, the interface the RTS controls call) send
  them as a group at 600 cm/s with the retarget's jog;
- sent onto a Skeleton with interact on arrival, the dwarf switches to
  the single-node Attack and back to the Anim Blueprint after the clip.
Not checked by an agent: mouse selection and right-click in the viewport
(the same `Move Unit To` path); owner to try by hand. Open points: the
jog is fast for short legs (lower Max Walk Speed or a dwarf blend space);
the map is dark at night for reading the units; Idle/Walk from Blender
are imported but the unit uses the retargeted Manny locomotion.

Fixes after the owner's first Play test (2026-12-22,
`captures/t134-fixes-no-trails.jpg`):
- Speed: `WALK_SPEED` 200 cm/s in `setup_dwarf_infantry.py` sets the
  CDO's Max Walk Speed (Play: about 197 cm/s, was 600).
- Black trails behind walking dwarves: stale Virtual Shadow Map cache
  pages (gone with `r.Shadow.Virtual.Cache 0`). The dwarf body had no
  Physics Asset, which VSM uses for the bounds of moving skinned meshes.
  `setup_dwarf_infantry.py` now creates one
  (`SkeletalMeshEditorSubsystem.create_physics_asset`); no trails in 6
  captures over two moves.
- Skeletons falling: their Response Animation was the sample's
  `MF_Emote_FingerGuns` (Manny skeleton) played on the Skeleton2
  skeleton, which dropped the head from 163 cm to below the floor. It
  played on Interact, which a single-unit move always requests on
  arrival. `scripts/ue/skeleton_response.py` retargets the dwarf Attack
  to Skeleton2 (`/Game/Warlords/Skeleton2/Anims/FromDwarf/`) and sets it
  as the Response Animation of `BP_SkeletonUnit`; heads stay at
  163-170 cm through Interact.
- Zoom from a script: `pc.call_method("Do Camera Modify Zoom Command",
  (delta,))` on the player controller; setting the camera directly is
  overwritten by the pawn.

## Still to measure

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
