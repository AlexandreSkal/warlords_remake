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

History: these units were removed in T180 with their scripts; a copy of their
content was deleted on 2026-12-24 (owner); git keeps the scripts.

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

History: these units were removed in T180 with their scripts; a copy of their
content was deleted on 2026-12-24 (owner); git keeps the scripts.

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
muddy road between them, five lakes, low hills, fir groves and a dense
forest rim. Cold low sun, fixed exposure, desaturated grade, long hard
shadows. Ground, trees, dead wood and rocks are scanned CC0 assets from
Poly Haven (list in `scripts/assets/fetch_polyhaven.py`; each download
keeps a `source.json` with page and licence). Rebuild in this order
(editor open, not in Play):

1. `python3 scripts/assets/fetch_polyhaven.py` (~420 MB to
   `SourceArt/PolyHaven`), then per model
   `blender -b --python scripts/blender/split_for_unreal.py -- <asset>.fbx <asset>/ue`
   (one cm-scale FBX per mesh, LOD0 only, origin at the base).
2. `python3 scripts/terrain/make_dark_plains.py WarlordsSpike/SourceArt/Terrain`
   (heightmap, Land/Shore/Mountain/Forest weights, scatter; seed 7) and
   `python3 scripts/terrain/make_dark_textures.py` (macro variation and
   water ripples).
3. `scripts/run_py.sh scripts/ue/import_nature.py` (textures, materials
   `M_PH_Surface`/`M_PH_Foliage` with instances, `SM_*` meshes; the big
   firs take ~4 min the first time) and
   `scripts/run_py.sh scripts/ue/make_dark_materials.py`.
4. `scripts/run_py.sh scripts/ue/build_dark_plains.py` (level from scratch).
5. `python3 scripts/ue/rebuild_nav.py`, then
   `scripts/run_py.sh scripts/ue/add_skeleton_units.py`.
6. Once per project: `python3 scripts/ue/tune_strategy_camera.py`.

Findings:
- The PCG Biome sample's landscape material is flat colour with no
  textures, and its trees use leaf cards that read as loose green
  squares from above, so the map no longer uses it (the plugins stay
  enabled). The Water plugin is enabled but unused (the lakes are one
  plane with `M_DarkWater`).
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
- Scanned firs need Nanite Foliage. Plain Nanite simplifies the
  needles away at RTS distances (only trunks were left at 30 m view
  width). `r.Nanite.Foliage=1` and `r.Nanite.AllowVoxels=1` in
  DefaultEngine.ini (editor restart, shader recompile) plus
  `shape_preservation = VOXELIZE` on the foliage meshes keep full
  canopies at every zoom.
- The fir's `twig_alpha` map does not match its needle atlas (the
  needles are modelled geometry, ~2M triangles per tree); used as an
  opacity mask it cut almost every needle. `M_PH_Foliage` has a
  `UseOpacityMask` switch, off for the firs and on for the saplings.
- Cost: ~5,800 Nanite instances (most of them 0.3-2M-triangle voxelized
  firs) with Lumen and virtual shadow maps took 13.7 ms of GPU per frame
  at the widest zoom (ProfileGPU, PIE viewport about 1280x750). Full
  screen at 1440p still to measure.
- When the editor window is not focused, PIE is throttled to exactly
  3 fps (333 ms). That is the editor's "use less CPU in background"
  setting, not rendering cost; it is not exposed to Python, so measure
  GPU time with `ProfileGPU` or keep the window focused.
- Interchange imports a material per FBX slot next to the mesh, and one
  can take the mesh's name (the mesh then gets a `1` suffix).
  `import_nature.py` imports through a scratch folder and keeps only
  the renamed `SM_` mesh. Imports done while Play runs fail silently.
- Trees have no collision yet: units walk through forests, and the nav
  mesh ignores them.
- `quit_editor()` over MCP saved, then crashed on shutdown (signal 11)
  and the process hung; it had to be killed.
- `les.new_level()` can create the asset without opening it. The first
  build then wrote the terrain into `LVL_Strategy`; that level was
  restored with `setup_strategy_content.sh` (its 5 Skeleton units were
  not re-added). `build_dark_plains.py` now refuses to run unless the
  open world is `L_DarkPlains`.

- `build_dark_plains.py` destroys every actor in the level, including
  the 5 Dwarf Infantry units T134 adds. Run T134's `add_dwarf_units.py`
  again after a rebuild.

## Closer camera and Skeleton LODs (2026-12-23)

History: these units were removed in T180 with their scripts; a copy of their
content was deleted on 2026-12-24 (owner); git keeps the scripts.

- `tune_strategy_camera.py`:
  - zoom (ortho width) now runs 6–90 m instead of 10–25 m, default 30 m;
  - each wheel step changes the zoom by 15% of its current value.
- Unreal picks skeletal LODs by camera distance even with an ortho
  camera, so zooming alone never changed the LOD. The pawn's
  zoom event now also moves the camera back by 4× the view width along
  its view direction (pitch -50, yaw 135: offset
  `(1.816, -1.816, 3.064) × width`). Screen size is then about
  200 / width (cm).
- `skeleton_lods.py` generates and calibrates the Skeleton LODs:

  | LOD | Triangles | Screen size | Used at zoom width |
  |-----|-----------|-------------|--------------------|
  | 0   | 79,936    | 1.0         | up to ~11 m        |
  | 1   | 19,982    | 0.18        | 11–22 m            |
  | 2   | 6,394     | 0.09        | 22–44 m            |
  | 3   | 1,998     | 0.045       | over 44 m          |

  Read in Play: widths 6 and 10 m gave LOD0, 15 and 20 m LOD1, 30 and
  40 m LOD2, 50 and 90 m LOD3. Forced LOD3 still reads well at 10 m.
- To compare later: Nanite skinned meshes (`r.Nanite.AllowSkinnedMeshes`)
  instead of hand LODs.

## Dwarf Infantry units (T134, 2026-12-22)

History: these units were removed in T180 with their scripts; a copy of their
content was deleted on 2026-12-24 (owner); git keeps the scripts.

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

## RTS camera and test scene (T143, 2026-12-23)

- `URTSCameraComponent` (C++, on `BP_StrategyPawn`) replaces the sample's
  fixed orthographic view: perspective, FOV 54 (about 32 vertical), turning
  around the ground point in the middle of the screen. The sample still
  keeps the zoom as the camera's ortho width; the component reads it as the
  width of ground seen.
- Keys: `[` `]` or numpad 4/6 turn 45 degrees, Alt + mouse turns freely,
  Backspace faces home, 9 and 0 pick pitch 32 and 38 (default).
- The list at the top right of the game picks the same two cameras, so the
  owner can keep comparing them (Slate, in the component; no Blueprint).
- The sample turned mouse drags by a fixed -45 degrees;
  `scripts/ue/rts_camera_drag.py` makes them follow the camera.
- Scene: `scripts/assets/fetch_test_buildings.sh` (CC0),
  `scripts/blender/test_buildings.py`, `scripts/ue/setup_camera_test.py`.
  It also raises the exposure of Dark Plains by 1 stop.
- Tests in parts at the same time, right after an import, can fail once with `LogFileManager: Error moving file ... CachedAssetRegistry`: they
  fight for one cache file. Read the log; such a part passes when it runs again (T586).
- Checks: `scripts/build_and_test.sh` (editor closed), then in the open
  editor `scripts/check_camera_keys.py`, `scripts/check_camera_list.py`
  (real clicks on the list; a floating Content Browser window blocks them)
  and `scripts/capture_camera.py`.
- HighResShot shows an ortho view about 1.6 times wider than its width.
- Not checked by an agent: Alt + mouse and right-button drag.
- The project's Content was copied from the T126 worktree; open this one:
  `warlords-T143/unreal/WarlordsSpike`.

## Still to measure

- 400 animated units FPS.
- Network traffic of hundreds of units.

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

## Terrain look study (T146, 2026-12-23)

`/Game/Warlords/Maps/L_TerrainLook`: the T143 scene on a new ground with
meadow, dirt trails and black dead soil, and grass that moves. Rebuild:

1. `python3 scripts/assets/fetch_polyhaven.py`, then `split_for_unreal.py`
   for the three new models (stones, dry branches, weed).
2. `python3 scripts/terrain/make_terrain_look.py WarlordsSpike/SourceArt/TerrainLook`
   and `blender -b --python scripts/blender/grass_tufts.py -- WarlordsSpike/SourceArt/TerrainLook/grass`.
   Trees: `scripts/headless.sh scripts/ue/make_trees.py` (about 7 minutes, T178).
3. `scripts/headless.sh scripts/ue/import_nature.py scripts/ue/terrain_look_materials.py
   scripts/ue/build_terrain_look.py "scripts/ue/build_terrain_look.py --scene"`,
   then `B=scripts/ue/build_terrain_look.py; scripts/headless.sh "$B --nav"
   "$B --nav-build" "$B --save"` for the nav mesh.
4. `scripts/capture_look.sh <out-dir>` for pictures and frame time;
   `LOOK_CHECK=check_move.py scripts/capture_look.sh <out-dir>` checks that
   units walk.

- After `setup_dwarf_infantry.py`, run `scripts/headless.sh
  scripts/ue/lock_dwarf_root.py`: the dwarf export has an extra top bone, and
  its walk travels and snaps back without this.
- `LOOK_CHECK=check_smooth.py scripts/capture_look.sh <dir> "" 1` measures how
  smoothly units walk; `shadow_flicker.py <dir>` how much shadows blink.
- A level that has just loaded locks its navigation for about 2 s and drops a
  build asked for in that time; `headless_steps.py` waits for the lock.
- `headless.sh` and `capture_look.sh` need no window and no MCP, so they run
  beside an editor open on another worktree.
- Blending, grass colour and wind are HLSL text (`ue/terrain_look_*.ush`).
- Grass density is per 100 m2 (10 x 10 m), not per 10 m2.
- Grass takes some hundred frames to appear after the camera moves.
- Layers: Grass, Forest, Desert, Snow, Swamp, Dead, Road; zones are in
  `ZONES` in `terrain/make_terrain_look.py`.
- `capture_look.sh` prices changes: `LOOK_GRASS=none|still|moving|noshadow`,
  `LOOK_ARMY=260`, `LOOK_SERIES="cvar 1|cvar 2"` (add up in one run),
  `LOOK_PROFILE=1`. Check that nothing else uses the machine: another
  editor or a browser test run spoils the numbers.
- Changing grass and calling `grass.FlushCache` in a -game run removes the
  grass for good; change the grass types before it grows.
- Update rate optimization with blending costs nearly as much as posing.
- Single Layer Water needs Opacity 0, or it renders black.

## Selection rings (T156, 2026-12-23)

After `setup_strategy_content.sh`, run `scripts/headless.sh
scripts/ue/clean_selection.py`: it makes the ring material and takes the
"selected" text and the counter out of the sample's HUD (that content is not
in git). Without it there are no rings, only a warning in the log.

- Since T722 the same pass draws a soft patch in the colour of its side under every unit the player sees
  (`URTSCameraComponent::Marks`; strength in `content/mechanics/team-marks.json`, 0 for none), and the ring has that
  colour too. `RTSSelection::Bright` lifts dark colours: a plain blue ring is lost in the shade, so it has dark edges
  and a pale middle as well. Names of inputs in a material ignore case: `MarkS` and `Marks` were one.
- `RTSSelectionRings` stamps a distance field around the selected units each
  frame; a post-process material draws its outline. The larger value wins, so
  overlapping rings merge.
- Drawn after tonemapping, because TSR breaks up a thin decal that moves over
  still ground. There, world position still carries the TSR jitter: take the
  line of sight from `GetViewportUV`, or the ring shimmers.
- Checks: `LOOK_CHECK=check_selection.py scripts/capture_look.sh <dir>`, the
  same with `LOOK_ARMY=260` for frame time, and with `LOOK_STILL=1` followed
  by `python3 scripts/ring_shimmer.py <dir>`.

## Units animated on the GPU (T151, 2026-12-23)

Run `scripts/headless.sh scripts/ue/gpu_units.py` after importing or changing
a unit (also after `setup_dwarf_infantry.py` and `lock_dwarf_root.py`).

- `RTSUnitRenderer` draws all units whose Blueprint has `RTSUnitClips`, with
  the engine's `UAnimSequenceTransformProviderDataInstance`: the CPU only says
  which clip, from when and how fast. `warlords.GpuUnits 0` in the console goes
  back to one skeleton per unit.
- A mesh needs "Optimize for Instancing" on every LOD, and its material the
  usage InstancedSkinnedMesh, or units turn grey. The base material of Tripo
  imports belongs to the engine: set the usage on our material instance.
- An action the Blueprint starts with Play Animation is picked up and played.
- Hidden meshes keep moving their physics bodies unless collision is off.
- `LOOK_CHECK=check_gpu_units.py scripts/capture_look.sh <dir>` takes pictures
  both ways and checks clicks; `LOOK_ARMY=260` times both ways.
- `check_smooth.py` reads the unit's own skeleton: use it with
  `LOOK_CVARS="warlords.GpuUnits 0"`.
- HighResShot frames taken in a row look grainy in both ways (no TSR history).
- A new worktree with a copied `Intermediate` builds the old worktree's
  sources: delete `Intermediate/Build` first.

## Zoom without flicker (T163, 2026-12-23)

- In a frame the engine ticks up to `TG_PostPhysics`, then takes the camera's
  place, then ticks `TG_PostUpdateWork`. Anything that places the camera must
  tick before that, or the frame shows the place somebody else gave it: the
  sample pawn's `Zoom Modifier` throws the camera away at every wheel step.
- Motion blur is off (`r.DefaultFeature.MotionBlur`): the zoom moves in steps,
  so the view blurred and sharpened at each one.
- In a test world, raise `GFrameCounter` before each `World->Tick`; components
  tick once per engine frame. A controller without a local player updates its
  camera only with `bUseClientSideCameraUpdates = false`.
- Checks: `LOOK_CHECK=film_zoom.py scripts/capture_look.sh <dir>`, then
  `python3 scripts/zoom_flicker.py <dir>`.

## Cheaper unit movement (T170, 2026-12-23)

- `RTSUnitMovement` moves every unit that has `RTSUnitClips` along the nav
  mesh, without sweeps or overlap events; `RTSUnitSpacing` keeps units apart.
  `warlords.LightMovement 0` goes back to the engine's movement.
- Only the nav mesh stops a unit now. Rebuild it after moving buildings.
- The engine's own avoidance (`SetAvoidanceEnabled`) changed nothing here.
- `LOOK_CHECK=time_army.py scripts/capture_look.sh <dir>` times an army;
  with `LOOK_TRACE=1`, `scripts/trace_timers.sh <dir>/walk.utrace` lists what
  the game thread spent.
- `LOOK_CHECK=check_crowd.py` checks crossing groups, feet, interaction and
  a gathering.

## Light units (T177, 2026-12-23)

For a unit that followed the ten art steps, first the Dwarf Runner. One file
per unit in `unreal/units/`: clips, texture sizes and far versions. Its speed comes from the
balance and `content/mechanics/move-speed.json` (T324).

```
blender -b --factory-startup --python-exit-code 1 -P scripts/blender/export_light_unit.py -- \
  <clips.blend> units/dwarf-runner.json WarlordsSpike/SourceArt/DwarfRunner
scripts/headless.sh "scripts/ue/import_light_unit.py units/dwarf-runner.json" scripts/ue/gpu_units.py
scripts/headless.sh "scripts/ue/build_terrain_look.py --armies" ../art/pipeline/tools/ue_unit_audit.py
LOOK_CHECK=check_light_unit.py scripts/capture_look.sh <dir>
```

- `gear` in the unit's file (T616, first the Axe Woman) lists what a hero holds as a piece of its own, because it must
  be able to change (owner, 2026-12-28): `name`, `object` in the blend, `bone`, `textures`. It becomes `SK_<gear>` on the
  skeleton of the body, following only that bone, in a component of its own in the Blueprint; `RTSUnitRenderer` plays the
  same clip on both. `heroLimits` in `content/art/unit-standard.json` allows one such piece, and its triangles count.
  `balance` names the unit whose speed another body of a hero has. A checkout made before T700 needs the Axe Woman and the
  Rune Elder exported and imported (`units/dwarf-hero-{axe-woman,rune-elder}.json`), or its hero falls back to the Dwarf Hero.
- The clips blend of the Runner comes from
  `art/models/dwarves/dwarf-runner/animation/make_clips.py`.
- Unreal finds no valid bind pose in the file with the clips and takes the first frame of Idle for it ("rebind using the time zero
  pose" in its log). A body stooped in Idle then carries that fold in every clip: the Thrall had a black hole in his chest (T681).
  `"rest": true` in the unit's file sends his T-pose in a file of its own and imports the mesh from it. Only he has it so far; a unit
  that shows a tear in the game which Blender does not is the next to try.
- No Manny clips, no Anim Blueprint, no physics asset: `RTSUnitRenderer`
  plays the unit's own clips. With `warlords.GpuUnits 0` such a unit stands
  in its T-pose, because nothing animates it on the CPU.
- All light units share one material, `Units/M_LightUnit`.
- `idle_extra`, `attack`, `convert`, `death` and `get_up` in the unit's file name its
  other clips (T180); a unit without one simply does not play it. `convert` plays on and on
  while a hero or general converts; he turns to the camera for it, as in WBC2 (T608).
  A checkout made before T608 needs the Dwarf Hero exported and imported again.
- `move` and `move_fast` name the walk and the run (T189). The game plays the
  one whose own speed is nearest to the unit's, and keeps it up to 10% past
  the middle so that it does not flicker. `gpu_units.py` measures both speeds;
  the audit records them for the speed rule of the Hub.
- The game has two places for ways to move. Since T324 the Dwarves but the Runner put `Jog`
  and `Sprint` there: nobody walks under 167 cm/s on level ground, and the Walk (80) would play
  at twice its speed. The Walk is imported too, but not played.
- All of a race again: make the clips of each unit, then `export_light_unit.py`, then one
  `headless.sh` with one import per unit and `gpu_units.py` at the end.
- A machine (T377, the Ballista): `wheel` (bone, radius in cm) in the unit's file gives the
  speed of its clips, because it has no feet; `capsule` (radius, half_height) is its body for
  clicks, room, blows and the selection ring. A group gives wide bodies more room. The nav mesh
  does not know them: a machine still takes every lane a man fits through.
  `forward` in `capsule` (cm) moves the model to the middle of its circle when it is longer in front (the Battering Ram, T444).
  `at` in `wheel` says where its wheels stand (cm to the front and to the side of the model, one of each pair): the renderer
  looks for the ground under each and draws the machine leaning with it, also its wreck (`URTSUnitRenderer::Lean`, T452). It
  is stiff, so over a hump the middle wheels may be some centimetres in the ground. Only the look leans: capsule, ring and
  rules stay upright. After a change run `gpu_units.py`. Units without wheels stand upright on any slope.
  A body that falls flat is level too, so on a rise the arms of a large one end inside the ground: `lies` in the unit's file (the Ogre, T678; the Troll) says where
  it touches the ground when dead, cm of the game to its front and its right, and it goes down leaning with it. Take the points from the last frame of `Death`.
- `play_match.sh --steps <dir>` with `HUD_STEPS=<file>` plays a match by true clicks and keys and
  films it (`film <name>`, `film off`); `there X Y Z [right]` clicks on a place of the land; `at Type Side X Y` and `over X Y` put a unit or building, and the view, at a place of
  the map in metres; on `L_Match` an even slope of 13 degrees goes up from (-22, -14) to (-12, -8). `MATCH_OPTIONS="?Free=1?Instant=1?Unlocked=1"`.
  `guests Type Side Yaw Right Up [Right Up ...]` makes new units, each so many metres from the building of the last `house` as seen on the screen (T607); `house Palace` takes the one closest to the last `at`.
  `around DwarfBerserker` (`around StandInUnit`: one without a model), then `beside Type Side Right Up`, puts others, also buildings, next to a unit; each type and side
  is one unit, moved again at the next call. `-WarSeed=N` after the folder keeps the map the same (T388).
- A bone may turn, move and grow, but only evenly: the crowds of Unreal keep one size of it, not three. What should only get
  longer (the string of the Gobshooter, T675) must grow in all directions, or it keeps its old length in the game.
- A machine or beast whose missile starts far from its body (the Catapult, T511; the mouth of the Dragon, T515) has a row in the table `leaves` of
  `content/mechanics/missile-flight.json`: metres in front of its middle and over the ground. Others shoot from 0.7 of their
  height. `top` in its file covers the arm when it swings, or the shadow is dropped.
- A checkout made before T593 needs `Content/Warlords/DwarfHero` (`export_light_unit.py`, then `import_light_unit.py`): the hero has a body of his own
  and no longer wears that of the Dwarf Lord. `top` in his file covers the standard, 2.43 m high.
- In a file of steps a hero that is brought somewhere walks back to where he stood: give him an order there (`key H`, `click X Y right`), wait, then bring the others.
  The words `anchor` and `beside` count right only with `BUILD_RUNNER="X Y"` set to where the runner was brought. `UE_LOG` gives a run its own log beside other runs.
- Engines side by side for tests may fail one on `CachedAssetRegistry ... Error moving file`: run that test again alone.
- A unit with two blows that chain (the Giant, T727): `attack_back` names the second, which begins where `attack` ends and ends where it
  begins. `UWarCombat` takes turns while blow follows blow and begins with `attack` again after a pause; the renderer does not fade between
  the two, and takes `blow_blend` seconds from standing into a row and out of it. Both need the same frame for the hit, as the table
  `contact` has one row for a unit. His mace is found by `heads` in `content/effects/settings.json` (bone, cm in the bone's own axes: along
  it is -Y in Unreal). `combat_lab.sh giant` and `felled` film him; `LAB_WIDE=17 LAB_FPS=30` from near.
- A flier (the Eagle, T378; the Griffon, T514; the Firebat, T546, whose clip of death ends with the body under the ground; the Harpy, T566; the Giant Bat, T671): `fly_speeds` names the `clips.json` with the `flySpeed` of its clips, because
  no foot touches the ground. The clips lift it 2 m, so `capsule` reaches from the ground to over its back (clicks,
  life bar, arrows) and the import raises the bounds as high, or the engine drops its shadow. The file is
  named as the unit in the balance (`eagle`), the art may have another name (`aaeg`). `top` (the Daemon, T389)
  is how high its clips reach, when its wings beat higher than the capsule; the export prints it.
  `lift` (T719) hangs a flier so many cm higher than its clips do, without a new clip: 130 for the Griffon and the Eagle, 110 for the others,
  each unit up to a fifth more or less, so that they pass over each other.
  `gpu_units.py` writes it and makes the capsule as much taller; after a change run it with only those files:
  `scripts/headless.sh "scripts/ue/gpu_units.py units/griffon.json"`. `RTSUnitRenderer` lowers the body to the height of the clip
  where a blow lands (the middle of Attack), or its claws would pass over a Dwarf, and to the ground in Death. Every new flier gets one.
  `size` (the Firebat, T560) makes a flier smaller or larger in the game only: blend, clips and height of flight stay.
- `walk_speeds` (the Titan, T571) names the `clips.json` with the `walkSpeed` of clips whose feet are not `ball_l` and `ball_r`. With `size` the
  ways of the clips and these speeds change with the body, so the feet do not slide.
- No building trains the Daemon, the Minotaur (T414), the Firebat (T546), the Barbarian or the Reaver (T658) yet. The Thrall comes by Slavehorde, from the Prison of the Orcs (T666).
  `shooters` in `content/effects/settings.json` gives a thrower a missile of its own look, as the spear of the Barbarian (`make_arrows.py`, `make_effects.py`). To see one in a match: `War.Hud bring daemon 1 X Y` in the console (metres
  from the first Dwarven Smith), as the steps of `play_match.sh --steps` do.
  Open ground for a film with `-WarSeed=1`: `bring minotaur 1 -45 -20`, by a quarry; the towers of the base hide what is near them.
- Several Unreals and Blenders at once fill the 32 GB: Linux then kills some of them (T414). One at a time, with 6 GB free.
- `headless.sh` steps may wait for the editor: leave a generator `later`.
- The Blueprint text tools work without MCP through
  `unreal.ToolsetRegistry.execute_tool`.
- `LOOK_UNITS` picks the army `check_gpu_units.py` times. 300 of a kind at
  1080p, ms per frame, another session compiling meanwhile, so only roughly:

  | | standing | walking |
  |---|---|---|
  | Dwarf Runner | 11.6 | 29.4 |
  | old Dwarf Infantry | 12.7 | 29.9 |
  | Skeleton | 12.1 | 27.9 |

  The scene and the units' movement (T170) set these times, not the models.
  With T170 merged, on a quieter machine, 300 Runners: 8.8 standing, 9.0
  running.

## Test keys and retired units (T180, 2026-12-23)

- In Play, for the selected units, or all when none is selected:
  **1** attacks again and again until 1 or a move order; **2** dies, lies two
  seconds, gets up and stands. `RTSUnitTestKeys` does it by setting
  `Action` on `RTSUnitClips`, which any game code may do.
- A standing unit plays `idle_extra` once every 5 to 15 seconds.
- The camera presets moved from the keys 1 and 2 to 9 and 0.
- Check: `LOOK_CHECK=check_test_keys.py scripts/capture_look.sh <dir>`;
  `LOOK_UNITS=DwarfInfantry/BP_DwarfInfantryUnit` picks another unit (T185).
- Only units inside `content/art/unit-standard.json` enter the game (owner):
  `import_light_unit.py` refuses the others and a Hub test reads the audit.
- `scripts/ue/retire_units.py` takes a unit out of the maps and the project.
  The old Dwarf Infantry and the Skeletons left this way.
- A second import of an FBX mesh does not update its clips; the importer now
  reads the clips apart.

## Closed woods and tree shadows (T178, 2026-12-23)

- The trees are grown by the engine's Procedural Vegetation Editor (plugin,
  Experimental) from its own samples: `make_trees.py` makes three leaf trees,
  three spruces and two shrubs in `/Game/Warlords/Trees`. `--tint` only colours
  the leaves again. In the sample material "Controls" is brightness,
  saturation, contrast; "Tint" needs alpha 1.
- `make_terrain_look.py` plants them: closed woods (`WOODS`, the Forest zone,
  the rim), an open edge with shrubs, single trees in the meadow. `CLOSED` and
  `OPEN` are the metres between trunks.
- No unit enters a closed wood: `ClosedWoods` in the level is an unseen post on
  each trunk that only cuts the nav mesh.
- After building the C++, `scripts/headless.sh scripts/ue/orders_to_edge.py`
  once per checkout: a click into a wood or the lake sends the units to its edge.
- Superseded by T235 below: virtual shadow maps are off, so the next point no
  longer matters.
- `r.Shadow.Virtual.Cache=0`: with the cache, tree shadows were stored with
  square pieces missing once the camera moved, and stayed so when it stopped (13% of
  the picture wrong). HZB, receiver mask, static separation, depth range,
  invalidation culling, larger Nanite buffers and Static mobility did not help.
  Cost: 0.1 to 1 ms with the machine free, up to 3.5 ms over the big forest
  with another editor open. A shadow LOD bias of 0.5 brings holes back.
- `LOOK_CHECK=film_pan.py scripts/capture_look.sh <dir>` films a camera move;
  `LOOK_CHECK=check_move.py` checks woods, orders and the four far zones.
- Guests from Quixel Megaplants (downloaded from Fab by the owner, USD, no
  pictures; kept outside git in `~/Projects/warlords-media/megaplants/`):
  umbrella pines by the desert, cherries at the lake and the houses, young
  beeches at the edge of the woods. `LD_PRELOAD=/usr/lib/libjemalloc.so.2
  python3 scripts/assets/prepare_megaplants.py <packs> <packs>/light` makes them
  static and lighter; then `UE_ARGS=-EnablePlugins=InterchangeOpenUSD
  scripts/headless.sh "scripts/ue/import_megaplants.py <packs>/light"` (8
  minutes, once). `guests()` in `make_terrain_look.py` places them.
  - The tree is a Nanite assembly that points at its twigs in
    `Trees/Sources/Megaplants`: do not delete those.
  - Materials need "used with voxels" and "used with Nanite assemblies", or the
    game draws the trees black.
  - Distance fields are off for them: one tree took over 5 minutes.
- `LOOK_CHECK=look_trees.py` with `LOOK_TREES="Name:scale ..."` stands up to six
  trees in a row for a picture.
- `Content/` is not in git: after a merge the other checkout also needs
  `Content/Warlords/Trees` and the rebuilt map, or it shows the old woods.

## A richer model up close (test, T186, 2026-12-23)

Owner (2026-12-23): common units keep only the light model; the high detail
model up close is for heroes. Not in the game yet.

- Captures: `captures/t186-close-light-vs-high.jpg` (light left, high right),
  at the closest zoom the player has (6 m of ground across the screen).
- How: the high detail Tripo model, reduced from 2 million to 80,000
  triangles, takes the skeleton weights of the light one, so it plays the same
  clips. It becomes the nearest version (LOD0) of the mesh and the light model
  the next one (`import_lod`), so Unreal switches by distance, also for units
  drawn on the GPU.
- What changes to the eye: ears, beard and hair edges, round sleeves and boots.
  The textures are 2048 in both.
- Frame time with 20 units: no difference larger than the noise of a shared
  machine (both between 7 and 14 ms). About 45 MB more on disk per unit.
- For real use: allow it in the unit standard (80,000 triangles is over the
  limit of 6,000), one material instead of three, and clean the blue paint on
  the neck, which the light model already had fixed.
- `set_forced_lod` does nothing on units drawn on the GPU.
- Scripts, blend and film: `~/Projects/warlords-media/tests/t186-close-up/`.

## Buildings: the Dwarf Citadel (T199, 2026-12-24)

`BP_Citadel` is a thin Blueprint of `ARTSBuilding` (C++, `RTSBuilding.h`). One
number, `Progress`, drives it: 0 is empty ground, 1 the finished house, and it
can stop anywhere. While it grows it shows the mesh of the building site, whose
material moves every piece by that number; finished, it shows the light mesh
with its three versions by distance. Rebuild:

1. `blender -b --python-exit-code 1 --python scripts/blender/export_fortress.py --
   <work folder of light_body.py> <tex of run_light.sh> WarlordsSpike/SourceArt/Citadel` (T356).
   The model and its pictures come from `art/models/dwarves/citadel/fortress/light_body.py`, the work
   (crane, scaffolding, hours of every block) from `going_up.py` there.
2. `B=scripts/ue/build_terrain_look.py; scripts/headless.sh
   scripts/ue/import_building.py "$B --citadel" "$B --nav" "$B --nav-build" "$B --save"`.
   It refuses a building over the limits of `content/art/building-standard.json`
   or without simple shapes for units to walk round.
3. `LOOK_CHECK=check_building.py LOOK_PART=walk|stages|film
   scripts/capture_look.sh <out-dir> "" <frames>`.

- In Play, key **3** builds it again; pressed during the work it stops or goes on.
- The path of a piece travels in its vertices: UV1 start and end, UV2 and UV3
  where it comes from and for how long, colour alpha its kind (crane, rope, load, stone).
  The rules are those of `art/models/dwarves/citadel/fortress/going_up.py` (`SITE` in `import_building.py`).
- The front of a building is +X in the rules; the art looks to -Y. `faced()` in the export turns it. The
  first clay Citadel did not, so its gate stood on a side of its footprint (T356).
- Exports are made for cells of 2 m (`War::Cell`): 16 m wide, the 8 x 8 cells of the balance; the art is 25 m.
  In a match buildings and mines are smaller (T420): `cell-cm` in `content/mechanics/building-scale.json`, 100 (T530), is the
  side of a cell of a footprint (`War::BuildCell`), and `War::ModelScale` (0.5) scales the actors at run time, with
  what blocks, flags and lamps. So change that one number, not the exports. Range, sight and speed keep the 2 m.
- The first clay Citadel (not that of T419) is kept in `~/Projects/warlords-media/unreal-retired/*/Citadel-clay`.
- Fire, the flicker of the windows and the chimney smoke are in the materials.
- The banners take the colour of the side (T284): `SetBanners`, primitive data 1-3,
  read by `DYE` in `import_building.py`, which finds the banner by its place in
  the picture. After a change: `scripts/headless.sh "scripts/ue/import_building.py --look"`.
  The clay Citadel also dyed an iron ring on its roof (T292); this one has none.
- Interchange reads the `UCX_` shapes only with `auto_generate_collision` on.
- Never copy `Intermediate/Build` from another checkout: its paths point there,
  so the build updates the other checkout and leaves yours old.
- No builders yet: they come with the light model of the Dwarven Smith.

### Placing a building (T569)

- Between buildings the whole box of a footprint counts (`FWarPlot`), not its solid cells, and `over` in
  `content/balance/buildings/`: cells the finished model reaches past its box. `Buildings.Works` measures it on the meshes.
- Nothing is kept free for works (T585; T569 did, and the owner found it far too much ground). They give way instead:
  `UWarBuilding::FreeForWorks` says where the neighbours and mines begin on each side, `ARTSBuilding::SetFree` hands it to the
  materials of sites and raises (primitive data 5-8), and those cut what stands farther out and leave out a crane that does
  not fit whole. The crane is read from `move` in building.json (`w` its wheel, `m` its mast). A checkout needs
  `import_building.py <Name> --look` for every building with a site or a raise, about 25 s each, or their material files.
- `Turns` are of 45 degrees everywhere (`War::Turned`). Aslant a building snaps to half cells, so that walls can join.
- The see-through model is `WarBuildingLook::InHand` with `M_Placing`. A checkout needs
  `scripts/headless.sh scripts/ue/make_placing.py` once; without it only the grid is shown.

### Walls (T592)

The walls are no Blueprint of `RTSBuilding`: `AWarPlainBuilding` puts them together from the pieces in `/Game/Warlords/Walls`.
How the pieces are made and exported: `art/models/common/walls/README.md`. A checkout with `SourceArt/Walls` needs

    scripts/headless.sh "scripts/ue/import_walls.py"

once, 90 s (`Bone` only that wall, `--look` only the materials, 20 s), after `import_mine.py OreMine2`, whose fire burns in the braziers. Without
the pieces plain shapes stand there. Each piece reads its progress and side colour from its custom data, as `RTSBuilding`.

### What is left of a destroyed building (T452)

`AWarRuins` (`Game/Buildings/WarRuins.h`) takes the look of the building as it stood, breaks it down into the ground behind
dust (`UWarEffects::Crumble`) and leaves `SM_<Name>Rubble`, its own broken walls in its own material, for `rubble-seconds`.

    blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_rubble.py -- WarlordsSpike/SourceArt/<Name> [look.png]
    scripts/headless.sh "scripts/ue/import_building.py <Name> --rubble"

`--no-rods` leaves out thin things, as weapon racks, which would turn into lumps (Workshop). Made before the import, it comes in with it.
Do both for every new building or level, after its import; without its own it leaves that of the Armory, as stand-ins do.
Under a minute each; the same name gives the same ruin.

## Buildings of the Humans (T607)

Solids written by script, no Tripo: `art/models/humans/buildings/`. All of them share one set of pictures (`HumanBuildings`), so one material.

1. `textures.py` (Poly Haven, CC0, and our lion) makes the pictures, `work.py` builds a solid, its work and its rubble from `designs.py` and `kit.py`.
2. `export.py -- unreal <building> <level> ...` writes `SourceArt/<Name>`; its first lines say how. Then `import_building.py`, as for any building.
3. `verify_move.py` checks the work, `film.py` and `show.py` draw it for the Hub, `art/concepts/humans/buildings/publish.sh` puts all of it there.

A checkout needs the folders `ArcheryRange` to `Tower`, `Palace2` to `Palace5` and `HumanBuildings` in `Content/Warlords`, the units `Pikeman`, `Squire`,
`WhiteMage`, `RedMage`, `BlackMage`, `Mercenary`, `Knight`, `KnightLord`, `Pegasus`, `TitanHuman`, `HumanHero`, and `make_effects.py` for the magic of the mages. Without them `Warlords.Game.Humans` fails.
`film_effects.sh <out-dir> humans 300 2900` films the last six as they run, strike and fall; `human-titan-death 150 3400` the end of the Titan.
When a rig changes its bones, delete the folder of that unit in `Content/Warlords` before the import: Unreal adds the new bones to the old skeleton and
keeps the old ones, and the import stops at the limit of 35 (Mercenary, Knight and Knight Lord, whose riders are thrown off since T649).

## Buildings of the Orcs (T667)

Solids by script like those of the Humans, with the same `work.py`, `export.py` and `import_building.py`: `art/models/orcs/buildings/`, how in
`kit/README.md` there. One set of pictures, `OrcBuildings`. Every level is a building of its own: `Orchold`, `Orchold2` to `Orchold5`.
`kit/run.py export unreal orchold <level> <work> <pictures> <SourceArt>`, `make_rubble.py`, then `import_building.py Orchold2` and `Orchold2 --rubble`.
A building that makes its own ruin (Beast Pit, Prison, Goblin Tower, Battleyard, Hovel, Shaman's Hut, Totem, Orc Tower, every level of the Orchold): `kit/run.py ruin` in place of `make_rubble.py`.
A model asks for its shaders when it is loaded (`AskForShaders`, `WarBuildingLook.cpp`, T687); before, a building was flat grey for the frame in which it was finished.
`GoblinTower` (T686) shoots plain arrows from its top, only at fliers; nothing in C++ is its own.
`Totem` (T691) strikes fliers with the lightning of the Titan (kind `lightning`): its row in `leaves` of `missile-flight.json` is where the eyes of its skull are. For a building the metres in front are along its own front, for it does not turn to its target. The third number is how far to the side it starts at a target behind it, so that its head does not hide the beam.
`OrcTower` (T690) throws the boulder of the Troll from its top: `boulders.shooters` in `content/effects/settings.json`, test `Orcs.TowerBoulder`. Its
horns reach over its plot of 3 x 3: `over` in `content/balance/buildings/orcs.json`, with `sides` for left and right. Where the boulder leaves: `leaves` of `missile-flight.json`.

## Mines: the Ore Mine (T381)

A mine is found on the map, so it is drawn by `AWarMineSite` (`Game/Economy/WarMine.h`), which wears `BP_<Name>`:
`GoldMine`, `OreMine`, `CrystalMine`, `Quarry`, and with `2` or `3` behind it for a level of its own. A level without
a model shows the first one, as wide as its own plot; a kind without any keeps the plain shapes. Rebuild one:

1. `blender -b --factory-startup --python-exit-code 1 -P scripts/blender/export_mine.py -- OreMine ore-mine <work>
   <light.glb> <pictures> WarlordsSpike/SourceArt/OreMine`. `<work>` has `pieces.npz` and `tones-*.npy` of
   `run_coming_back.sh shade`, `<pictures>` those of `make_mine.py`, both in `art/models/common/ore-mine/`. Shapes to
   walk round, lamp and seconds of the return are in `unreal.json` there.
2. `scripts/headless.sh "scripts/ue/import_mine.py OreMine"` (`--look`: materials only).
3. `LOOK_CHECK=check_mine.py LOOK_PART=looks|stages|film|walk LOOK_MAP="/Game/Warlords/Maps/L_Match?Computers=3?Hero=none?Fog=none"
   scripts/capture_look.sh <out-dir> "" <frames>`.

- The pieces turn, swell and change shape, which the texture coordinates of the Citadel cannot tell. Their places are
  a table, `T_<Name>Move`: a column for each piece, or for each corner of what changes shape, and 257 moments. Between
  two moments the shader takes the straight way; hours of coming and going are exact. It is up to 29 cm off the approved
  way in flight and at most 3 mm where pieces rest. Half floats, 13 MB in memory.
- The normal is turned with the piece in the pixel shader, so these materials do not use tangent space normals.
- `Ruin` (0.30) is the progress of the ruin. A razed mine lies there and comes back in the last 60 of its 240 seconds
  (`returnSeconds`). `SetFire(false)` puts out glow and lamp: a dry mine is cold.
- `L_Match` and `L_Westeros` have no metal mine of level 1. `warlords.Mine metal 1 0 <x> <y>` puts one there, and
  `warlords.MineSet <x> <y> <side|raze> [seconds]` changes the nearest one.
- The Gold Mine (T384): `export_mine.py -- GoldMine gold-mine ...`, `import_mine.py GoldMine`, `MINE_KIND=gold`. Its shade
  comes as one `tones.npz`. A loose stone that swells or shrinks stays one column: its size is the length of its turn in
  the table. So 1,968 columns, 8 MB, and at most 14 cm off the approved way in flight. The maps have none of level 1, only 2 and 3.
- Kill an import that hangs, and import again before you look: a new table with an old mesh tears the pieces apart. The
  `timeout` of a shell does not end the editor under `headless.sh`; look with `pgrep -af UnrealEditor`.
- The Quarry (T386): `export_mine.py -- Quarry quarry <work> <light.glb> <pictures> .../SourceArt/Quarry`, then
  `import_mine.py Quarry`, `MINE_KIND=stone` for the pictures. No `mine_glow.png`: the material has no glow and no lamp.
  `middle` in `unreal.json` is the spot of the art on the middle of the plot; `turn` turns a shape. Rock that is `soft`
  in `coming_back.py` gets hard edges only over 62 degrees. Its hill changes corner by corner, so the table is 8,962 wide
  (limit of a texture: 16,384), 37 MB in memory; at most 8 cm off the approved way in flight.
- The Crystal Mine (T383): `export_mine.py -- CrystalMine crystal-mine ...`, `import_mine.py CrystalMine`, `MINE_KIND=crystal`.
  `dull` in `unreal.json` is shader code that tells the crystals by their colour: they turn grey when the mine is dry.
  A return that keeps the normals of the light model (`normal`) hands them on. `warlords.MineSet <x> <y> dry` empties a mine,
  and `warlords.PlainMines 1` makes new mines show the plain shapes.

- A mine of a higher level (T410): `export_mine.py -- OreMine3 ore-mine <work> <light.glb> <pictures> .../SourceArt/OreMine3
  level-3`, `import_mine.py OreMine3`, `MINE_LEVEL=3` for the pictures. With `level-3` it reads `coming_back_level.py` and
  `unreal-level-3.json`. The match finds `BP_OreMine3` by its name; a level without one wears the first.
- The Ore Mine of level 2 (T461): `OreMine2 ore-mine ... level-2`, `import_mine.py OreMine2`, `MINE_LEVEL=2`. Flames in the
  chimney and both low hoods, as at level 3. 3,704 columns, 15 MB; over the ground at most 11 cm off the approved way.
- The Gold Mine of level 3 (T417) is 13 m tall and 0.9 m wider than its round plot at the heap and the carts: units walk
  round its simple shapes there. 2,483 columns, 10 MB. `L_Match` and `L_Westeros` have gold mines of this level.
- The Gold Mine of level 2 (T447): `export_mine.py -- GoldMine2 gold-mine ... level-2`, `import_mine.py GoldMine2`, `MINE_KIND=gold
  MINE_LEVEL=2`. With `level-2` the export takes `coming_back_level_2.py` when the mine has one, else `coming_back_level.py`.
- The Crystal Mine of level 3 (T424): `CrystalMine3 crystal-mine`. Its `dull` also finds the orange and red crystals: they
  are purer in colour than wood. The stone stands 1.8 m of the art behind the middle, for the carts to fit. 2,857 columns, 12 MB.
- The Crystal Mine of level 2 (T463): `CrystalMine2 crystal-mine ... level-2`, `MINE_KIND=crystal MINE_LEVEL=2`. The shapes and
  middle of level 3 without the red cart and crystals. 2,278 columns, 9 MB. No map has one yet: `warlords.Mine crystal 2 0 <x> <y>`.
- The Quarry of level 3 (T425): `export_mine.py -- Quarry3 quarry ... level-3`, `import_mine.py Quarry3`, `MINE_KIND=stone
  MINE_LEVEL=3`. It stays inside its plot. 8,330 columns, 34 MB.
- The Quarry of level 2 (T466): `Quarry2 quarry ... level-2`, `import_mine.py Quarry2`, `MINE_KIND=stone MINE_LEVEL=2`. 8,713
  columns, 36 MB; at most 14 cm off the approved way in flight. A piece that went away used to slide up to 1.9 m in the last step
  before it: `export_mine.py` now keeps it where it left. The mines made before have the old table until they are exported again.
- `fires` in that file are flames: cards that turn to the camera, `M_<Name>Fire`, on the mesh of the smoke. They grow
  between 0.945 and 0.985 of the return, like the approved film, and go out when the mine is dry.

### Another building: the Dwarven Tower (T380, 2026-12-25)

`import_building.py <Name>` makes any building from `SourceArt/<Name>/`; without a name it makes the Citadel. The
name is that of `content/balance/` without spaces, because the match looks for `/Game/Warlords/<Name>/BP_<Name>`.

1. `blender -b --factory-startup --python-exit-code 1 -P scripts/blender/export_tower.py -- <tower-dwarf-light.glb>
   <tower-going-up.npz> <folder of tower_*.png> WarlordsSpike/SourceArt/DwarvenTower`. The first is `model/light` in
   `warlords-media`, the others come from `make_going_up.py mesh` and `make_light.py` of `art/models/dwarves/tower-dwarf/`.
2. `scripts/headless.sh "scripts/ue/import_building.py DwarvenTower"`.
3. `BUILD="tower W T" scripts/play_match.sh --build <out-dir>` takes it in hand by its keys, places it with a true click
   and leaves pictures of the stages, of the match and the frames of a film (20 a second of play, one in five kept).

- For a new building write an export like `export_tower.py`; `building_fbx.py` has what they share. A building brings its
  own movement as shader code in `building.json` (`move`), so the importer does not change. That of the tower is
  `site_move.py` beside its `going_up.py`; `verify_site_move.py` compiles it and compares every corner with it.
- Coordinates of the site: UV1 start and end, UV2 and UV3 the path and how long it takes (negative: it does not leave the
  way it came), UV4 kind and shade. Kind 7 is still and takes the colour of the side.
- `flags: false` in `building.json` leaves out the two stand-in flags of the match: the bands of the tower show its side.
- The Dwarf Armory (T402): `export_armory.py -- <armory-light.glb> <armory-going-up.npz> <folder of armory_*.png>
  .../SourceArt/Armory`, `import_building.py Armory`, then `BUILD="armory B A" BUILD_NAME=Armory BUILD_WIDE=46
  BUILD_NEEDS=citadel
  BUILD_RUNNER="-12 12" BUILD_HERO="560 620" BUILD_SPOT="1080 480" BUILD_OTHER="15 -13" BUILD_WIDE_BOTH=62 scripts/play_match.sh --build <out-dir>`. `fbx.finished` and `fbx.site` read what `make_light.py` and `make_going_up.py`
  leave, for the next clay building too. Its two weapon racks stand on cells that the footprint leaves free.
- The Dwarf Foundry (T450): `export_foundry.py -- <foundry-light.glb> <foundry-going-up.npz> <folder of foundry_*.png>
  .../SourceArt/Foundry`, `import_building.py Foundry`. Only its crane has a movement of its own, that of the clay Citadel with
  other numbers (`citadel.code(C=...)` in its `site_move.py`); boulders, axle, hoop and saw go in hops of copies with straight paths.
  Seen with `BUILD="foundry B F" BUILD_NAME=Foundry BUILD_WIDE=36 BUILD_NEEDS=citadel BUILD_HERO="560 620" BUILD_RUNNER="-12 12"
  BUILD_SPOT="1080 480" BUILD_OTHER="13 -8" BUILD_WIDE_BOTH=50 scripts/play_match.sh --build <out-dir>`.

- The Dwarf Workshop (T457): `export_workshop.py -- <workshop-light.glb> <workshop-going-up.npz> <folder of workshop_*.png>
  .../SourceArt/Workshop`, `make_rubble.py -- .../SourceArt/Workshop --no-rods`, `import_building.py Workshop`. Hoist and chimneys
  go in hops of copies, so its shader is that of the Foundry with other numbers. It needs a Citadel of level 2:
  `BUILD="workshop B W" BUILD_NAME=Workshop BUILD_WIDE=32 BUILD_NEEDS="citadel 2" BUILD_HERO="560 620" BUILD_RUNNER="-12 12"
  BUILD_SPOT="1080 480" BUILD_OTHER="11 -7" BUILD_WIDE_BOTH=46 scripts/play_match.sh --build <out-dir>`.

- The Dwarf Eyrie (T467), three levels: `export_eyrie.py -- <light> <work> .../SourceArt` (folders of `make_light.py` and
  `make_going_up.py` of `art/models/dwarves/eyrie/`), `make_rubble.py` for `Eyrie`, `Eyrie2` and `Eyrie3`, then `import_building.py`
  for the three in this order: an upgrade shows the pictures of the levels below. Its crane follows a list of places (`site_move.py`).
  `BUILD="eyrie B E" BUILD_NAME=Eyrie BUILD_WIDE=32 BUILD_NEEDS="citadel 3" BUILD_HERO="560 620" BUILD_RUNNER="-12 12"
  BUILD_SPOT="1080 480" BUILD_OTHER="11 -7" BUILD_WIDE_BOTH=46 scripts/play_match.sh --build <out-dir>`, and
  `RAISE_TYPE=eyrie RAISE_NAME=Eyrie BUILD_WIDE=28 scripts/play_match.sh --raise <out-dir>`.
  `Hud.Screen.EyrieUpgrade` tests the upgrade of a building with little memory; that of the Citadel takes over 20 GB.

- The Dwarf Mortar (T489): `export_mortar.py -- <mortar-light.glb> <mortar-going-up.npz> <folder of mortar_*.png>
  .../SourceArt/Mortar`, `make_rubble.py`, `import_building.py Mortar`. Its crane follows the table `ROWS` of `going_up.py`. The blue
  sheets in its slings are a load and of the side at once: kind 8 (`hung` in `building_fbx.site`, `also` in `building.json`). The four
  pictures can be taken out of the approved `mortar-light.glb`, so nothing is baked again. It is among the walls and needs a
  Citadel of level 3: `BUILD="mortar W M" BUILD_NAME=Mortar BUILD_WIDE=28 BUILD_NEEDS="citadel 3" BUILD_HERO="560 620"
  BUILD_RUNNER="-12 12" BUILD_SPOT="1080 480" BUILD_OTHER="9 -6" BUILD_WIDE_BOTH=40 scripts/play_match.sh --build <out-dir>`.

- The Dwarf Trading Post (T497): `export_trading_post.py -- <trading-post-light.glb> <trading-post-going-up.npz> <folder of
  trading-post_*.png> .../SourceArt/TradingPost`, `make_rubble.py -- .../SourceArt/TradingPost --no-rods`, `import_building.py
  TradingPost`. Its shader is that of the Workshop with other numbers: hoist, cart, door and slabs go in hops of copies. The whole
  plot is closed to units, its yard too. It needs a Citadel of level 2, and its key is P: `BUILD="trading-post B P" BUILD_NAME="Trading Post"
  BUILD_WIDE=46 BUILD_NEEDS="citadel 2" BUILD_HERO="560 620" BUILD_RUNNER="-12 12" BUILD_SPOT="1080 480" BUILD_OTHER="15 -13"
  BUILD_WIDE_BOTH=62 scripts/play_match.sh --build <out-dir>`.

- The Dwarf Brewery (T496): `export_brewery.py -- <brewery-light.glb> <brewery-going-up.npz> <folder of brewery_*.png>
  .../SourceArt/Brewery`, `make_rubble.py -- .../SourceArt/Brewery --no-rods` (its rail turns into lumps), `import_building.py Brewery`.
  Ring, ball and barrels go in hops of copies, so its shader is that of the Workshop with other numbers. What takes the colour of the side
  during the work is `r.TEAM` in `going_up.py`: a material with another name, as its `arch`, has to be added there. Citadel of level 3:
  `BUILD="brewery B B" BUILD_NAME=Brewery BUILD_WIDE=34 BUILD_NEEDS="citadel 3" BUILD_HERO="560 620" BUILD_RUNNER="-12 12"
  BUILD_SPOT="1080 480" BUILD_OTHER="12 -7" BUILD_WIDE_BOTH=48 scripts/play_match.sh --build <out-dir>`.

- The Dwarf College (T503): `export_college.py -- <college-light.glb> <college-going-up.npz> <folder of college_*.png>
  .../SourceArt/College`, `make_rubble.py -- .../SourceArt/College --no-rods`, `import_building.py College`. Its crane follows a table as
  that of the Mortar, whose `site_move.py` it uses, and its mast grows (`GROW`). The low rails at its door stop nobody. It needs a Citadel
  of level 4, and its key is O, because C is the Citadel: `BUILD="college B O" BUILD_NAME=College BUILD_WIDE=30 BUILD_NEEDS="citadel 4"
  BUILD_HERO="560 620" BUILD_RUNNER="-12 12" BUILD_SPOT="1080 480" BUILD_OTHER="9 -6" BUILD_WIDE_BOTH=40 scripts/play_match.sh --build <out-dir>`.

### The base in two styles: the clay Citadel (T419, 2026-12-25)

`gameStyle` in `content/art/<race>/style.json` says which of the `buildingStyles` the match shows: `wbc2` (the original, the
owner's choice) or `granite-iron`. Change that line and start the game again. `WarBuildingLook::ClassOf` looks for
`BP_<Name><level, from 2 on><Style>`, as `BP_Citadel3Wbc2`, then for a lower level of that style, then for the names without a
style. So `BP_Citadel` is the one of Granite and Iron, and the Armory and the Tower, with one style, are found in every base.

1. `blender -b --factory-startup --python-exit-code 1 -P scripts/blender/export_citadel_wbc2.py -- <light> <citadel-going-up.npz>
   WarlordsSpike/SourceArt`. `<light>` holds the approved GLB files and picture sets of `make_light.py`, the second comes from
   `make_going_up.py mesh 1`, both in `art/models/dwarves/citadel-wbc2/`. `verify_site_move.py` there checks the shader of the work.
2. `scripts/headless.sh "scripts/ue/import_building.py CitadelWbc2" "scripts/ue/import_building.py Citadel2Wbc2"`, and so on to
   `Citadel5Wbc2`. Levels 2 to 5 have `site: false`, and `raise` for their upgrade.

- The upgrades (T436): `SM_Citadel<N>Wbc2Raise` is the approved work of T413 from the level below, `FromBelow` in the Blueprint.
  `export_citadel_wbc2.py ... --raise` and `import_building.py Citadel<N>Wbc2 --raise` bring in only that, from the
  `citadel-level-<N>-upgrade.npz` beside the first file. It shows three picture sets, those of the level below, its own and
  that of level 1 for timber and crane, so it needs these buildings imported first; no picture is stored twice.
- `UWarBuilding::Show` tells `ARTSBuilding::SetRaising` how far the first work of the queue is. Cancelled, the pieces go back
  twice as fast as they came (`BackPace`); asked for again meanwhile, they go down until they meet the new work. Only the
  look goes back: the price is paid back at once. A building without `FromBelow` changes its look at the end, as before.
- Pictures: `scripts/play_match.sh --raise <out-dir>`; `RAISE_QUICK=1` skips the waiting, `RAISE_TO=3` stops at a level.

## Ground, light and team colour after War for Westeros (T230, 2026-12-24)

Measured on the middle of the official Steam screenshots (not kept in git) and
on ours, 0 to 1, same script:

| | saturation | darkest 5% | contrast of wide patches |
|---|---|---|---|
| Westeros, north | 0.14-0.24 | 0.04-0.09 | 0.06-0.09 |
| Westeros, south | 0.37 | 0.08 | 0.16 |
| ours before, start view | 0.37 | 0.03 | 0.12 |
| ours now, start view | 0.20 | 0.06 | 0.10 |

What makes their ground, and what we do:

- Grass is painted on the ground as blades lying down; few tufts stand up.
  `blender -b --factory-startup --python-exit-code 1 --python
  scripts/blender/laid_grass.py -- WarlordsSpike/SourceArt/TerrainLook/laid_grass`
  bakes ours (30 s, 8 m tile). The shader shows it in two sizes and angles.
- Neighbouring grounds are equally bright and differ in hue: olive, moss,
  straw, brown-grey mud. No black soil, so units never stand before a hole.
- Borders are wide and pass through worn grass. Trails are broad.
- A strong cool sky fills soft shadows (`light()` in `build_terrain_look.py`).
- PlaySide dresses its maps with procedural placement and little by hand
  (80.lv interview, 2026-09-04), as `make_terrain_look.py` does.

Also:

- No grass moves any more (owner). `M_GrassBlade` and the wind shader are kept
  but unused. No houses and no cherry trees; the Cherry assets stay unused.
- `light_unit_color.ush` finds the blue cloth of the pictures and dyes it, so
  textures keep the strong blue. The colour is that of the side (T278):
  `AWarSide::Cloth`, given by `UWarMatch::AddSide` (T292), reaches the material as custom data
  0-2 of the instance (nearly twice as light since T722, with a faint rim in the same hue), or as primitive data when a unit draws itself. `TEAM` in
  `import_light_unit.py` is for units outside a match; keep it as the first cloth.
  After a change: `scripts/headless.sh "scripts/ue/import_light_unit.py
  units/dwarf-runner.json --look"`. The flags of the Citadel are not dyed yet.
- A new unit needs a line in `ARMIES` of `build_terrain_look.py` and one in `art` of
  `content/art/unit-standard.json`. Its far version may need fewer triangles
  than the Infantry's: many texture seams make many vertices.
- Key 2 also works for units without `get_up`: they lie and then just stand.

## The match map (T257, 2026-12-24)

`/Game/Warlords/Maps/L_Match`: two starts 144 m apart, 17 mine places, woods,
one hill and two hollows with cliffs and ramps. Half a turn gives the same map.

- `python3 scripts/terrain/make_match_map.py WarlordsSpike/SourceArt/Match`
  (also writes `preview.png`), then `B=scripts/ue/build_match_map.py;
  scripts/headless.sh $B "$B --scene" "$B --nav-build" "$B --save"`: about 70 s.
  It needs the C++ built and the materials and trees of `L_TerrainLook`.
- `scripts/play_match.sh` plays it in a window; `scripts/play_match.sh --check
  <dir>` checks it without one and takes pictures.
- `scripts/play_match.sh --hands <dir>` places a building near each start with true
  clicks, wins and plays again; `--watch <dir>` lets two computers play to the end.
  Add `-nullrhi` when the graphics card is busy: no pictures, the same match.
- `L_Match?Computers=1`: the computer plays side 1 and up; 3: nobody does.
- The player is asked how strong the computer shall be; `?Level=knight` skips that.
  `scripts/play_match.sh --level <dir>` checks it with true clicks;
  `MATCH_LEVELS="emperor squire"` with `--watch`, `LEVELS=` with `play_matches.sh`.
- The ground has three heights, 3 m apart (z -300, 0, 300); the 34 m around a
  start are flat.
- Clearings in the woods and nooks between buildings are islands of the nav mesh:
  ask for the way there before sending somebody.
- Take a slot of the machine with `flock -o`: the zen and trace servers that an
  editor starts live on, and keep the lock without it.
- The nav mesh is built again at runtime (`Dynamic`) around whatever blocks: a
  Citadel closes its ground after 3 frames. The floor inside a hollow
  building stays walkable but cut off: test the way, not the point.
- An `AInfo` placed on a map has no place of its own; give it a root component.

## A map after War for Westeros (T269, 2026-12-24)

`/Game/Warlords/Maps/L_Westeros`, beside L_TerrainLook and L_Match, which it does
not change: north, snow, dry south, sand and coast on 252 m, and since T285 a
match on it: side 1 in the north, side 2 in the south, 17 mines, three ways.
Play it with `MATCH_MAP=L_Westeros scripts/play_match.sh`. Assets in `/Game/Warlords/Westeros`. From `unreal/`, with
`A=WarlordsSpike/SourceArt` and a Python that has scipy:

1. `scripts/assets/fetch_polyhaven.py` (CC0 scans), then
   `python scripts/assets/make_leaf_sprays.py $A/PolyHaven $A/Westeros`.
2. For each name in `PLANTS`, and Agave: `blender -b --python
   scripts/blender/westeros_plants.py -- $A/PolyHaven $A/Westeros <name>`.
3. `python scripts/terrain/make_westeros.py $A/Westeros/map`.
4. `B=scripts/ue/build_westeros.py; scripts/headless.sh scripts/ue/westeros_look.py
   "$B" "$B --scene" "$B --nav-build" "$B --save"`. It needs the C++ built and the
   content of L_TerrainLook.
5. `MATCH_MAP=L_Westeros` before `scripts/play_match.sh --check <dir>`, `--hands`
   and `--watch`, or `scripts/play_matches.sh`. Pictures only:
   `LOOK_MAP=/Game/Warlords/Maps/L_Westeros scripts/capture_look.sh <dir>`.

- Plants are cards with whole sprays, put where the scan had its leaves; normals
  and shade belong to the crown. Single leaves of a scan, thinned out, look bare.
- The firs' FBX has no uvs; their bark is laid round the trunk by the script.
- One post-process material grades each place by its environment (`biome.png`), so
  one map shows three kinds of weather.
- The flat top of a nav-cutting post is nav mesh too: test the way, not the point.
- Mean colour of a view, ours against a Steam picture: north 36 44 44 and 36 43 43,
  south 97 89 61 and 99 87 65, snow 103 114 130 and 76 92 110 (ours is lighter).
- Start view at 1080p: 8.4 to 10.1 ms a frame, with other work on the machine.
  Blinking of the leaves (`film_rest.py`, `film_pan.py`) is not measured yet.
- Starts, ways and mines mirror each other left and right (`make_westeros.py`);
  ground and plants do not. 34 m around a start are flat and free of trunks.
- The mud was so dark and wet that the darker dwarves vanished on it at the
  start of the north; it is now dry and grey brown. Look at units on each ground.
- The dwarves were too light beside this ground: cloth like washed denim, white
  beards and skin the brightest things in view. `light_unit_color.ush` now darkens
  them, shades folds and what faces down, and `TEAM` is a dark steel blue. All
  units share that material, so they change on every map. No new Blender work.


## Every ground on one map (T663, 2026-12-30)

`/Game/Warlords/Maps/L_Terrains`, "All terrains" in the start menu: 378 m, normal forest in the middle and around it grass (side 1), snow,
the golden forest of the High Elves, desert (side 2), burning ground, swamp and the dead forest of the Dark Elves. 19 mines, three ways
and two that cross them. It changes no other map; its own assets are in `/Game/Warlords/Terrains`. From `unreal/`, with the content of
L_TerrainLook, L_Westeros and `make_effects.py`, and the C++ built (about 2 minutes in all):

1. `python3 scripts/terrain/make_terrains.py WarlordsSpike/SourceArt/Terrains --preview map.png`; test: `scripts/terrain/test_make_terrains.py`.
2. `blender -b --python scripts/blender/dead_trees.py -- WarlordsSpike/SourceArt/Terrains/trees`.
3. `B=scripts/ue/build_terrains.py; scripts/headless.sh scripts/ue/terrains_look.py "$B" "$B --scene" "$B --nav-build" "$B --save"`.
4. `MATCH_MAP=L_Terrains scripts/play_match.sh --check <dir>`: also a picture of each land.

- `LANDS` in `make_terrains.py` says where each land lies, `GROWTH` how closed its woods are, `POOLS` where lava is. Lava and closed woods
  cut the nav mesh.
- Ground: `ue/terrains_ground.ush`. `zones.png` tells it desert, snow and fire (blue: a half is burning, over that lava); `Glow` in
  `M_TerrainsGround` is how bright the fire is.
- Fire, smoke, mist and sparks are cards that turn to the eye, moved by the material alone (`ue/terrains_air_*.ush`): no cost for the CPU.
- The leaves of `make_trees.py` cannot be made yellow in their own material, every tint comes back green or black; hence `M_GoldenLeaf`.
  Their picture is a virtual texture and needs that kind of sampler.
- "SingleLayerWater materials requires..." while `M_TerrainsMire` is made is only the half-built graph.

## Steady trees and frame times (T235, 2026-12-24)

Two causes:

- Shadows blinked, moving and at rest: with virtual shadow maps (VSM), for a
  single frame the shadow of the trees came from a coarser map, with the gaps of
  the crowns filled. Runs with the same settings fall by chance into a calm or
  a blinking state, so one good run proves nothing: repeat. Our first answer
  (async compute off and a larger page store) was such luck: only 463 of 8192
  pages were in use. No setting of VSM stopped it (Nanite streaming, HZB,
  dynamic resolution, forced sync in the driver).
  Now `r.Shadow.Virtual.Enable=0`: plain shadow maps, 4096, four rings over
  180 m (`light()` in `build_terrain_look.py`; `--light` only sets the light
  again). Same cost. Unit shadows are a little softer.
- Leaves blinked because the engine draws lots, every frame, for the direction
  of each leaf of a far (voxel) tree (`NaniteVertexFactory.ush`,
  `SGGX_DvisSample`). Our leaves take the direction from the shape of the crown
  (`crown_light.ush`, `tree_leaves.py`) and have no shine; TSR averages 32 frames.
  New trees need the same: `make_trees.py --tint`, `import_megaplants.py --look`.

Patches that jump, per frame (1080p):

| | VSM | plain shadow maps |
|---|---|---|
| desert, at rest (`rest_blinks.py`) | 0 or 40 to 57, by chance | 0 in 8 runs |
| lake side, at rest | 7 to 17 | 0 in 8 runs |
| woods, moving (`shadow_pops.py`) | 0.2 to 9 | 0 |
| desert, moving | 2 to 51 | 4.5, tall trees passing |

`LOOK_FPS=60 LOOK_CHECK=film_rest.py scripts/capture_look.sh <dir>` films go and
stop. At the start view the idle units themselves count.

Leaves with the camera at rest, change from frame to frame: 0.58 to 0.27.

Frame time in ms (taken with VSM; plain maps cost the same), 3840x2160 (drawn at 1080p and enlarged, the engine's
default), RX 9060 XT, 120 units, some load from other programs:

| | before | now |
|---|---|---|
| start view | 14.4 | 11 |
| whole base (70 m) | 15.7 | 12 |
| closed woods | 24.3 | 19.5 |
| 500 units walking | not measured | 11 to 13 |

- At 2560x1440 everything is under 14.5. Drawing at full 4K
  (`r.ScreenPercentage 100`) is not playable: 32 in the base, 59 in the woods.
- What pays for it: TSR history at 100% (Epic averages at 8K, 3 ms) and the
  bounced light of the High level. No difference to the eye.
- `bSmoothFrameRate`: at most 60 a second, evenly spaced.
- What costs most in the woods now: leaf material 3.4 (still the engine's
  sample; a small one of our own is the next step), shadow drawing 3.5, trees
  2.6, sun shadow lookup 1.6, TSR 2.4, bounced light 1.9.
- `LOOK_RES=3840x2160 LOOK_CHECK=time_views.py scripts/capture_look.sh <dir>`
  times all places. Blender renders of other chats double the times of a
  walking army: look at `uptime` first.
- Never put `sg.*` in `LOOK_CVARS`: the engine saves it for every later run.
- Tried without gain: larger Nanite buffers, HZB off, receiver mask off,
  `MaxPixelsPerEdge` 1.5 (yellow dots in the leaves).

## Battle timing (T260)

`scripts/time_battle.sh <out-dir> [units a side ...]` (default 50 100 200 400)
plays the real match without a window on `L_TerrainLook`: two armies of
`warlords.Battle` meet and fight, with the match screen, while the engine's CSV
profiler records every frame. It prints mean and 95th-percentile milliseconds
for frame, game thread, render thread and GPU, and the heaviest game-thread
parts. `LOOK_WIDTH` is the ground seen in cm (6000), `LOOK_CVARS` adds console
variables, `LOOK_PLACE` moves the battle. Close other editors first: a second
one changes the numbers by 3 ms.

On 2026-12-24 (Ryzen 9 5900XT, RX 9060 XT, 1080p, machine shared): 400 units
11 to 15 ms a frame while walking, 800 units 18 ms, 1,600 units 32 ms. The
game thread is the limit, mostly the Character Movement Component; the GPU
stays near 12 ms. Spawning costs 0.3 to 0.6 ms a unit. The full reading, the
faults found and the order of work are in
`content/knowledge/unreal-engine-dossier.md`.

T264 added to it:

- A column for each of our systems. `WAR_TIME(Name)` (`Game/WarTiming.h`) at
  the top of a function adds `War/Name` to the CSV; the table prints them as
  "ours in the fight". `Step` holds the phases that follow it.
- A last part, `still`: the script switches off every engine tick of every
  unit. What is left is the floor for a movement of our own: a third of the
  game thread.
- The marks say how many units walk: one in eight in these battles. A march
  of everybody is not timed yet.
- Do not run it while other sessions run several editors: on 2026-12-24 five
  at once made the graphics driver reset twice, which ends every editor. And
  with a busy processor only ratios mean something (compare a column with
  `CharacterMovement` of the same run).
- `-WarSeed=N` on the command line gives the dice of a match that seed; the
  log names the seed of every match.
- The combat step alone, without a graphics card:
  `Automation RunTests Warlords.Game.Combat.Crowd` logs "400 units in battle:
  x ms a step".

## Sleeping units (T271)

`URTSUnitMovement` puts a unit to sleep after half a second at rest: no tick
for the unit, its movement component, its controller and its path follower.
It wakes in the next frame when its controller has a way to follow, a
neighbour pushes it, its place or its way of moving changed from outside, or
it has a speed. `warlords.SleepingUnits 0` keeps all awake, to compare.
`time_battle.sh` prints "asleep n of m" for each part. A unit of a player's
own pawn never sleeps. With 1,600 units fighting, 1,486 slept and the frame
took 14.7 ms (2026-12-24, one run with a nearly free processor).

Anything new that moves a unit without its controller (a spell that throws,
a lift) wakes it only if it changes the place, the speed or the movement
mode; setting only an acceleration on a sleeping unit does too.

## Our own walking and rows by kind (T276)

- On a nav mesh `UWarUnit::Walk` asks `URTSUnitMovement::Walk`: the nav mesh
  gives the way (partial ways allowed) and each frame takes one step along
  it: place, speed (`MaxWalkSpeed`, as before), facing, and the height of the
  ground (nav mesh and a line trace every 0.15 s). The engine sleeps for the
  unit all the way. It gives up after 5 s without getting 10 cm on.
  `warlords.OwnWalking 0` gives walking back to the engine, to compare.
- The engine still walks a unit where there is no nav mesh (test worlds), one
  in the air, and one without `RTSUnitClips`.
- A standing unit pushed by a neighbour on a nav mesh steps aside in its
  sleep. `GetVelocity()` of a unit that walks here is its real speed.
- Read the way of a unit with `URTSUnitMovement::Way` (the order trail does),
  not from the path following component.
- `WarFormation::Block` places a group: fighters by hand in front, strongest
  first, shooters, then casters, siege and builders, riders on the wings,
  fliers apart. Kinds: `WarFormation::RankOf` (tags and range of the sheet).
- `time_battle.sh` with `LOOK_MARCH="0 4000"` times a march instead of a
  fight; `warlords.March <x> <y>` sends every unit walking. Columns `Walking`
  (the steps), `Apart` (the push) and `Moves` (writing places to the actors).
- Measured 2026-12-24 with 1,600 units, about 1,500 of them walking, on a
  machine made about twice as slow by other sessions: game thread 153 ms a
  frame with the engine's walking, 66 to 80 ms with ours. Of our 66 ms, the
  steps are 3.3 and the push 0.7; writing the new place to 1,500 actors is
  18.4, and the engine's work that follows from it (`EndPhysics`,
  `EndOfFrameUpdates`, `SyncBodies`) another 16. So the next gain is not to
  move the actor every frame (dossier, step 3b).
- `Warlords.Game.Computer.Match` (two computers play to the end within 5,400 s)
  depends on small things: with the same code and a group spacing of 120, 130
  or 140 cm, or another order of the units in a group, it ended between 2,270
  and 5,093 s, and twice not at all. The match is the same on every run of one
  build. When it fails after a change that only moves units differently, look
  at the computer player first (both sides lose soldiers in defence and never
  gather a wave).

## Units step aside (T325)

- `UWarMatch::TeachWay` tells `URTSUnitMovement` the side of a unit and
  whether it is idle: no order, no victim, not on Stand Ground. Numbers:
  `content/mechanics/step-aside.json`.
- Ten times a second `LookForWalkers` finds idle units in the way of a walking
  one of their side. They go beside its way; where neither side has room, to
  the first free ground along it, past the end of the lane. They walk back when
  nobody comes, and turn as they stood. An army at rest skips all of it.
- A new order, a fight or any other walk ends it. While a unit is aside,
  `UWarUnit::Walk` answers "walking" to a wish to go to its old place, so that
  the post of `UWarCombat` does not call it back too early.
- Other standing units are solid (`FBody::Side`, `bStands`, `bIdle`): the push
  moves only the walker, and a walker that touches one stays on the nav mesh.
- `warlords.StepAside 0` and `warlords.SolidUnits 0` give back what was before:
  everybody squeezed past everybody, in a lane down to 48 of 84 cm.
- Only on a nav mesh, and only units with `RTSUnitClips` (stand-ins are not in
  the army). A test wall must be low or in layers: the floor inside a tall
  hollow box counts as ground.
- `Warlords.Game.Computer.Match` is not the same on every run of one build,
  unlike what the note under T276 says: with seed 7 and the old rule four runs took 2,099,
  2,401, 2,515 and 5,188 s, near the limit of 5,400. Probably because other
  threads build the nav mesh in real time. Run it several times before blaming
  a change.
- `-TestSeed=N` gives the test worlds other dice; `-dpcvars=name=0` switches a
  console variable off for a whole test run.

## Fog of war (T327)

- Its look: `scripts/headless.sh scripts/ue/make_fog.py`, once in each checkout. Without
  it the game runs with a warning: enemies hide, but the land stays clear.
- `scripts/play_match.sh --fog <dir>` tries it with true clicks and takes pictures, on
  L_Westeros too; `FOG_WAY="x y"` is where the enemy stands, in metres from the first builder.
- `?Fog=none|known|hidden` in the address of the map. `play_match.sh --check` uses
  `none`, as its pictures are of the map; maps without `WarStart` have none.
- Its cost with 800 a side: `LOOK_OPTIONS="?Fog=hidden" scripts/time_battle.sh <dir> 800`,
  columns `Sight` (who sees what) and `Fog` (the picture of it).

## The actor of a walking unit follows a few times a second (T333)

- A unit that walks by `URTSUnitMovement` keeps its true place and facing in
  `FRTSUnitPlace`. Its actor is put there every `warlords.ActorEvery` seconds
  (0.25; 0 = in every frame, to compare), not all units in one frame, and at
  once when it stops, dies or is taken over by the engine.
- **Do not read `GetActorLocation()` or `GetActorRotation()` of a unit for
  anything that must be right in every frame.** Read `UWarBody::Place()` and
  `Facing()` in the match, `URTSUnitMovement::Where` and `Facing` below it.
  The picture (`URTSUnitRenderer::Move`, through `Ahead`) and the selection
  rings already do. The capsule of a walking unit is up to 0.25 s behind:
  nothing traces against it today (selection is done on the screen from
  `Place()`); a trace that must hit walking units needs the true place.
- Moving the actor from outside (`SetActorLocation`, `AddActorWorldOffset`,
  `SetActorRotation`) still works: the unit is there at once for every reader
  and walks on from there.
- A unit drawn by its own meshes (`warlords.GpuUnits 0`, or a mesh without a
  batch) has its actor moved in every frame: the renderer tells the movement
  (`ShowsItself`).
- Not done: a client of a network match would get the actor's place four
  times a second; nobody plays over a network yet.
- Measured 2026-12-25, 1,600 units, about 1,500 walking, other sessions using
  the machine (load 16 to 42), `LOOK_MARCH="0 4000"`, two pairs of runs: game
  thread in the march 80.3 and 43.8 ms a frame with the actor moved in every
  frame, 33.5 and 34.4 ms with it following. `Moves` 20.3 and 11.9 ms against
  4.6 and 4.4; `EndPhysics` 11.2 and 4.7 against 3.1 and 3.2;
  `EndOfFrameUpdates` 6.7 and 3.8 against 1.7 and 1.6. A march now costs what
  the same army costs standing (29 to 34 ms in those runs), so what is left is
  not walking. `LOOK_MARCH` must stay on the map: with "0 30000" nobody walks.

## Work only for what changed, and a step over three frames (T368)

Steps 4 and 5 of the dossier. Three things no longer run for every unit in
every frame, and the combat of a step no longer lands on one frame.

- **Drawing** (`URTSUnitRenderer::Move`): a unit whose place, turn, size and
  visibility are as they were is skipped; its pieces are looked at one by one
  only when one of these changed, and once in eight frames for a mesh that
  something moved on a standing unit. The place is read from `FRTSUnitPlace`,
  which the unit shares with `URTSUnitMovement`, not looked up in a map. The
  mark "was rendered" (`MarkSeen`) is set ten times a second; the engine keeps
  it for 0.2 s. `Looked()` says how many units the last frame looked at.
- **The map on the screen** (`SWarMap`): it made two Slate boxes for every
  body in every frame. `WarHud::MapDots` lists the dots; the widget asks for
  them every 0.1 s and draws them as one element (`MakeCustomVerts`).
- **Rules** (`UWarMatch::Tick`, `OnPart`): a step is 50 ms, three frames at 60
  a second. The step itself (orders, all phases) is part 0; `OnPart` calls its
  listeners for parts 1 and 2, a sixtieth of a second apart and always before
  the next step. `UWarCombat::Turn` gives every third body of the step its
  turn in each part, so each body still has exactly one turn a step. A frame
  as long as a step plays all parts (the tests run so).
  `warlords.SpreadRules 0` plays the whole step in one frame, to compare.
  A system with work for every unit can listen to `OnPart` the same way.
- **The test battle** (`warlords.Battle`): past sixty rows it starts a second
  block beside the first. Before, the last rows of 800 a side stood past the
  edge of the ground of L_TerrainLook and fell for ever: 110 of 1,600 units
  that the engine's movement ticked in every frame of every measurement, about
  1.1 ms in a fight and 1.8 in a march. Numbers of 800 a side from before
  T368 include them.

Measured with 1,600 units on a quiet machine (load 2 to 4), 2026-12-25, mean
and worst 5% of frames:

| | Frame, ms | Game thread, ms |
|---|---|---|
| Fight, main before T368 | 10.0 / 12.8 | 9.6 / 12.4 |
| Fight, drawing and map done | 9.2 / 11.9 | 8.8 / 11.5 |
| March, main before T368 | 17.1 / 20.6 | 16.7 / 20.2 |
| March, drawing and map done | 16.1 / 19.5 | 15.8 / 19.1 |

Those four runs have the falling units. With all units on the ground, the same
build with the spread off and on:

| | Frame, ms | Game thread, ms |
|---|---|---|
| Fight, `SpreadRules 0` | 9.2 / 12.9 | 8.5 / 12.6 |
| Fight, `SpreadRules 1` | 10.6 / 13.6 (the GPU took 9.9 in this run, 8.1 in the other) | 8.0 / 10.8 |
| March, `SpreadRules 0` | 17.6 / 25.8 | 17.2 / 25.4 |
| March, `SpreadRules 1` | 16.6 / 21.7 | 16.2 / 21.3 |

So a fight of 1,600 runs at about 100 frames a second, and a march of all
1,600 at once at 60 on average with its worst frames at 46. In the march the
game thread is the limit and the GPU, at 12.5 ms, is not far behind.

What the march still spends, in ms a frame: writing places 2.4 (`Moves`),
looking for walkers 1.2 (`StepAside`), the steps 1.1 (`Walking`), conditions
of units 1.1 (`Condition`), the engine's physics after actors moved 1.6
(`EndPhysics`), drawing 1.2, the screen 1.1. Half of `Moves` does not shrink
when the actor follows less often (`warlords.ActorEvery 1`: 2.1 to 1.45 ms):
by the code, it is standing units that are pushed, which still move their
actor and ask the nav mesh in every frame they are pushed. That was not
timed by itself.

## Effects (T280)

- Materials: `scripts/headless.sh scripts/ue/make_effects.py`, once in each checkout
  (`Content/` is not in git). Without them the game runs, with a warning and no effects.
- Films: `scripts/film_effects.sh <folder> <scene> [frames] [cm across]`; scenes `blood`,
  `colours`, `death`, `arrows`, `bolts`, `fireball`, `mages`, `stone`, `troll`, `gobshooter`, `runelord`, `doomstones`, `stonecall`, `level`, `breath`, `dragon` (a real one), `titan` and `titan-death` (3400 cm across). `FX_AT="x y"` is the place,
  `LOOK_CVARS="warlords.Blood 2"` the setting.
- Two pools of instances, no Niagara: a puff is started by the processor and flies in the
  vertex shader (`fx_puff_place.ush`); a stain is a box that reads the scene depth and
  multiplies the colour of the ground, so it keeps the light. It also colours what lies in the
  box, such as the hand of a body.
- Breath of the Dragon (T525, new fire T586): missile kind `breath` in `missile-flight.json`; `UWarEffects::Pour` draws it. Fire is films of
  burning gas, simulated by `scripts/blender/make_fire.py` and laid on sheets by `pack_fire.py`; the sheets hold light, heat and cover, the
  colour comes from the heat in `fx_puff_look.ush`. They never stream, or they are blurred. Three kinds:
  - Jet (`content/effects/fire-jet.png`): one card from the throat to the target. The shader moves its front and, when the mouth stops, its
    end, both at 2600 cm/s as the missile.
  - Billow (`fire-billow.png`): one ball that boils and burns out, taken from the angle of the game camera. Some 18 make the burst.
  - Lick (`fire-lick.png`): a flame that turns for ever, for bodies and ground (T536).

  Seconds, widths and light: `breath` in `content/effects/settings.json`. The bones move only on the graphics card, so the mouth is a number
  (`leaves` in `missile-flight.json`), and the clip holds the head there while it breathes (`art/models/dwarves/aadr/animation/README.md`).
  A quicker Dragon breathes shorter, as its clip. `FX_LOOK="-650 -190" film_effects.sh <dir> dragon 70 1100` with `LOOK_RES=2560x1440` films the mouth; much nearer the camera stands inside it.
- Lightning (T582), the Titan of the Dwarves: puffs Orb (a ball with a web of veins), Bolt (one flash on a card from end to end) and Glow, blue
  sparks (Strength 2), and `M_FxShock` (`fx_shock.ush`), which shines on the ground as a stain darkens it: kind Ring opens, kind Creep crawls.
  Missile kinds `lightning` (his attack) and `lightning-ball` (what flies out of him as he dies). The attack is no ball: it flies so fast that it
  strikes at once, and `Beam` draws one straight puff of kind Beam from the hammer to the target for half a second (a card as long as the way,
  four strands that tremble). Of `lightning-ball` one Orb puff flies the whole arc on the graphics card; `Crackle` adds its arcs and tail. `Grow` is the orb round him: `lightning` in `content/effects/settings.json` has its sizes, that of the flying balls (`ball`, radius in cm) and
  start, `bursts` in `content/mechanics/death-explosion.json` the second it bursts, which must be the burst frame of the clip.
- Magic (T607), the missile `magic` of the White and the Black Mage: puffs of kind Magic, a soft light with a bright heart. `Weave` draws the
  heart and two strands that wind round its way, `Flare` the burst on the target. The colour goes by who throws it: `magic` in
  `content/effects/settings.json` lists the units of the white and of the black one, any other is blue. Scene `mages`: all three mages by the rules.
- Fog: an effect in the fog is not drawn (`Hidden`), but what began in the player's sight is shown to its end (`Witnessed`). His own Titan's
  sight ends as he dies, and that hid the whole burst from his player (T582).
- Arrows and bolts (T611): `UWarShafts` (`Effects/WarShafts.h`); shapes from `scripts/blender/make_arrows.py` (`content/effects/*.fbx`),
  brought in by `make_effects.py`. One instance for a whole flight, written at its start and end; `M_FxFlight` (`fx_flight_place.ush`)
  carries it by the clock. Moved by the processor, the thin shaft vanished in the average over frames. What misses is `M_FxShaft`.
  Which shape and length, by missile or by shooter, how many stay and how long: `shafts` in `content/effects/settings.json`, without a build.
  They stick in the true shape of a building (complex trace): the plain ones are wider, and arrows hung in the air before them.
  Keep these pools out of distance fields and indirect light: that cost 280 draws and 4 ms a frame.
- The air behind them (T290, T611): one instance of `M_FxTrail` for a whole flight; `fx_trail_place.ush` lays the
  band over the last piece of the way, `fx_trail_look.ush` tears it. The CPU writes it at the start and at the end.
- Stones of the RuneLord (T640, plain since T656): `UWarStones` (`Effects/WarStones.h`), one pool of rocks (`M_FxStone`, shape from
  `scripts/blender/make_rocks.py`, `content/effects/rock.fbx`). The processor writes a piece at its birth, `fx_stone_place.ush` moves it.
  `UWarCombat::OnWindUp` raises the rock of his shot, `OnLift` each of those of Doomstones, `OnCast` stages Stonecall. The missile
  `runestone` carries off the one that hangs where it starts. A rock nobody throws falls back. Who throws stones sets nobody alight (`ByFire`).
- Boulder of the Troll (T679): `UWarBoulders` (`Effects/WarBoulders.h`), one pool of `SM_FxBoulder` (`scripts/blender/make_boulder.py`,
  `content/effects/boulder.fbx` and `.png`, light material `M_FxBoulder`), moved by the processor: it flies with the shot, drops, rolls, lies and sinks.
  Who throws one, and how big: `boulders` in `content/effects/settings.json`, without a build. The Orc Tower throws the same one from its top (T690). `rims` there: what a boulder from a
  building has to clear, past, over and under what sticks out, and how close it may come to the wall; only the drawn way, test `Orcs.TowerRim`. Scenes `troll` and `orc-tower`.
- The goblin of the Gobshooter (T675): `UWarThrown` (`Effects/WarThrown.h`), one pool of goblins (`M_FxThrown`, `fx_thrown_place.ush`; shape and picture
  from `scripts/blender/make_goblin.py` out of the rigged model, `content/effects/goblin.fbx`, `goblin-color.png`). One instance for the whole way,
  written as he leaves and as it ends: he leaves upright, flies head over heels, drops back from whom he hits, and
  0.24 s later (`FallSeconds` and `Falls` in the shader, the same number) `Plunge` throws up jets of dark earth round him (puff `Dust` with `Strength` above 3; 2.5 to 3 is torn dust) and `UWarStones::Clods` lit clods; he lies there and sinks. One in eight lives (`bRiderLives`): then no body
  lies there. `Kick` raises dust under both wheels (`wheels`: cm in front of where he leaves, and to the side), and he carries a little off. Which missiles look so, how many stay and how long: `thrown` in `content/effects/settings.json`. Scene `gobshooter`.
- Spells of the mages (T662): rules in `UWarCombat::Cast` from `content/mechanics/spellcaster.json`; looks in `UWarSpells` (`Effects/WarSpells.h`), which hears
  `OnCast` (who, where), `OnTouch` (each body a spell works on), `OnLift` and the missile `ice`. Shards are one pool of `SM_FxIce` (`scripts/blender/make_ice.py`)
  moved by `M_FxIce`. New puffs: `Ribbon` (a thread of light, one piece a frame), `Veil` (light that rises round a body), `Frost`. Use the first two for the next
  spells: rows of `Magic` wisps look like beads. Scenes `heal-group`, `cure`, `ring-of-fire`, `resist-fire`, `hand-of-ice`, `drain-mana`.
- Magic of the Goblin Shaman (T680): his shot is the blue `magic`, drawn out of the head of his staff (`UWarEffects::SeenAt`; cm ahead of him and over the ground
  under `magic`, `staffs` in `content/effects/settings.json`); the rules still fly it from his hands. In `UWarSpells`: Lightning (`Smite`, a bent bolt from the sky on
  each enemy), Berserker (`Enrage`, a column of embers, then a few on him while `Berserk` holds), Light/Darkness (a column, gold or violet as the sky turned).
  Scenes `shaman`, `lightning`, `berserker`, `light-darkness`.
- The gaze that turns to stone (T676): `UWarGaze` (`Effects/WarGaze.h`), for the units in `gaze` of `content/effects/settings.json` (size, how far each eye is
  from the middle, where the eyes are while the head is drawn back). For the rules it is plain `magic`; `UWarEffects` leaves out its wisps for them. Red eyes
  from `OnWindUp`, a streak of `Ribbon` from the eyes to the shot. `UWarStones::Petrify` hides who dies of the rule `petrify` and drops his stones. Scene `gaze`.
- New level (T657): `UWarExperience::OnLevel`, `UWarEffects::Ascend`: stain `GoldLight` (kind 5 of `fx_stain.ush`) and motes. Scene `level`.
- `arrows-slow` and `arrows-wall` are scenes too. `LOOK_FPS=60` films what is fast.
- Cost: 0.02 ms a frame of the game thread with 400 units fighting (`time_battle.sh`, column
  `Effects`). 200 dead cost 3 to 8 ms while the engine ticked them; asleep, nothing that shows
  (`LOOK_CHECK=time_bodies.py scripts/capture_look.sh <folder>`). Both on a busy machine.

## Unit voices (T282, 2026-12-24)

- `UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_voices.py` brings the
  lines of the Hub (`voice/lines`: the approved version, else the newest) into
  `/Game/Warlords/Voices`. `Content/` is not in git: run it once in each
  checkout, and again after a voice changes; only what changed is imported.
  The folder is the id of the unit in `content/balance`, also when its art is filed under a code of WBC2 (T709: before,
  Harpy, Dragon, Eagle, Griffon, Firebat, Daemon, Titan, Battering Ram and Catapult were silent).
- `scripts/check_voices.sh <dir>` plays with true clicks, records the sound of
  the game and looks for each line in it (about a minute). It proves that the
  right wave comes out, not that it sounds good.
- On Linux the game opens the default output by its name: `PULSE_SINK` does
  nothing. The check moves the stream to an output of its own.
- A game without focus is silent (`UnfocusedVolumeMultiplier=0`), so also one
  played with `-RenderOffscreen`.

## Day, night and rain (T537)

- Materials: `scripts/headless.sh scripts/ue/make_weather.py`, once in each checkout and after a change of
  `fx_rain_*.ush`. Without them it gets dark, but no drops fall.
- The sun keeps its direction at night: turning it made all shadows crawl. Only its light and colour change.
- Less is more (owner, T555): the first rain was white and made the whole ground move. How much it covers is `drops`,
  `opacity` and `rings` in `content/effects/weather.json`, without a build; from one picture to the next a storm now
  changes 6% of the pixels and no longer 19%. Look at it near and far: thin drops vanish in a wide view.
- The drops are 9,000 instances placed by their material around the view; the ground is a post process before the
  average over frames. No cost could be measured: 7.4 to 7.6 ms a frame in a storm, 7.7 by day, on L_Match.
- Sounds of rain and thunder (T547), once in each checkout: `python3 scripts/make_weather_sounds.py`, then
  `UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_weather_sounds.py`. Without them the weather is silent.
  To hear a match without a person, record it as `scripts/check_voices.sh` does. Unit voices are near -18 dB;
  the music near -26, the storm 5 dB or more under it (T573) (`sound` in `content/effects/weather.json`).
  Measure as the owner hears: a television gives hardly anything below 180 Hz, and thunder that was loud in a full
  recording was not heard at all (T573). `make_weather_sounds.py` measures that way and stops when the mix does not fit.
  Never hold the peaks of thunder with a quick gain: it crackles (T577); `eased()` changes slowly.
  They are free recordings since T558 (`content/effects/weather-sounds.json`); noise of our own looped after 17 s and
  tired the ear. Freesound, BigSoundBank and OpenGameArt forbid agents in robots.txt: the Internet Archive
  (radio aporee, public domain mark), Wikimedia Commons and nps.gov do not.
- Sounds of attacks (T589: those of WBC2), once in each checkout: `python3 scripts/make_attack_sounds.py`, then
  `UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_attack_sounds.py`. Without them a fight is silent. Which sound
  whom, how loud and how many at once: `content/effects/attack-sounds.json`, without a build.
  `scripts/check_voices.sh --attack <out-dir>` records a battle and measures it (`ARMY=500`; `ATTACK_ONLY=1` without
  music and voices): 500 against 500 near -26 dB, music near -31, no sample cut.
- Music (T557: the recordings of WBC2, from `game-files/wbc2/Music/`), once in each checkout: `UE_ARGS=-nullrhi scripts/headless.sh scripts/ue/import_music.py`.
  Without it the game has no music. F2 and F3 no longer change the
  view mode of the engine: in the panel of F9 (T584, volumes) they are the next piece, and music on or off.
- Two editors of one checkout at once can fail a test with "Error moving file ... CachedAssetRegistry"; run it again alone.
