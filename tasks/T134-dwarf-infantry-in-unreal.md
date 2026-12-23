---
id: T134
title: Put controllable Dwarf Infantry units in the Unreal spike map
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T134-dwarf-unreal
depends_on: [T126, T132]
area: [art, infra]
scope: [unreal/scripts/blender/export_dwarf_infantry.py, unreal/scripts/ue/setup_dwarf_infantry.py, unreal/scripts/ue/add_dwarf_units.py, unreal/scripts/ue/dsl/BP_DwarfUnit.dsl, unreal/scripts/test_export_dwarf.sh, unreal/NOTES.md, art/pipeline/README.md, tasks/T134-dwarf-infantry-in-unreal.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-22): put the Dwarf Infantry in the game so it can
be controlled like the Skeletons. "The game" here is the Unreal spike
(T126): the Strategy sample's RTS controls on the Dark Plains map, where 5
Skeleton units can be selected and ordered to move. The dwarves join them
with their T130 gear and the T132 attack.

## Context

- Skeleton path (T126, branch `claude/T126-unreal-spike`):
  `scripts/blender/fbx_for_unreal.py` re-exports in centimetres;
  `scripts/ue/setup_skeleton2.py` imports, auto-generates IK Rigs and an
  IK Retargeter from Manny and retargets `ABP_Unarmed` (idle, walk, jog);
  `scripts/ue/add_skeleton_units.py` makes `BP_SkeletonUnit` (child of
  `BP_StrategyUnit`) and places 5 at the player start;
  `scripts/ue/dsl/BP_SkeletonUnit.dsl` overrides the construction script,
  because the sample swaps the mesh for Manny or Quinn.
- `BP_StrategyUnit` plays its `Response Animation` when it interacts with
  the unit it was sent to (read through the Blueprint DSL toolset). The
  dwarf's Attack can be that animation.
- Dwarf model: `art/models/dwarves/dwarf-infantry/dwarf-infantry.blend`
  (1.35 m, faces −Y, Tripo rig with Unreal Mannequin bone names; actions
  Walk, Attack 1–29 with hit 14, Idle; gear on sockets, tiers in
  `gear-tiers.json`).
- Unreal has no per-object sockets from Blender empties. Gear goes in as
  separate skeletal meshes on the dwarf skeleton, each skinned fully to
  its socket's bone, and follows the body with Set Leader Pose. A tier
  swap is then a change of the gear component's mesh.
- Another session works on T126 in the same editor (2026-12-22). Owner
  decision: prepare everything now, import into the editor and place
  units on the map once that session is done or the owner frees it.
- `Content/` and `SourceArt/` are outside git; exported FBX files go to
  `unreal/WarlordsSpike/SourceArt/DwarfInfantry/`.

## Scope

New export, setup and placement scripts in `unreal/scripts/`, a DSL file,
notes. No change to `game/`, `simulation/`, `bridge/` or `content/`.

## Requirements

1. `export_dwarf_infantry.py` (Blender, headless): from the dwarf blend,
   write `SK_DwarfInfantry.fbx` (rig, body, Idle, Walk, Attack) and one
   FBX per gear id (rig + piece skinned 100 % to its socket bone, no
   animation), in centimetres with bone scale 1, location keys scaled to
   match. Print a JSON summary (files, actions, frame ranges, height).
2. A test that runs the export into a temporary folder and checks it by
   re-importing: files exist, height 135 cm ± 2, bones at scale 1, the
   three actions with their frame ranges, each gear file has only its
   piece weighted to the right bone, and a gear vertex stays on its bone
   in a posed frame.
3. `setup_dwarf_infantry.py` (editor, via `scripts/run_py.sh`): import
   body and gear to `/Game/Warlords/DwarfInfantry`, gear on the dwarf
   skeleton; IK Rigs and retargeter from Manny; retarget `ABP_Unarmed`.
4. `BP_DwarfUnit` (child of `BP_StrategyUnit`) with gear components
   Helmet, Weapon, Shield (tier 1); construction script in
   `dsl/BP_DwarfUnit.dsl` sets the dwarf mesh and the leader pose; the
   Response Animation is the dwarf Attack.
5. `add_dwarf_units.py` places 5 dwarves beside the Skeletons on Dark
   Plains (after the T126 session releases the editor).
6. Notes in `unreal/NOTES.md`; Blender → Unreal gear rule in
   `art/pipeline/README.md`.

## Acceptance checks

- [ ] Export test fails before the export script exists and passes after.
- [ ] In Play: the dwarves stand at the right size next to the Skeletons,
      with helmet, axe and shield in place, can be selected and moved,
      walk with the retargeted locomotion and play Attack when sent onto
      another unit. Capture from `CaptureGameViewport`.
- [ ] Owner approved.

## Implementer report

(Changed files, test output, captures, blockers.)

## Review

(No independent reviewer runs in a manual Claude session unless the owner
asks for one.)
