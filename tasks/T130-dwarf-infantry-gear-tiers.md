---
id: T130
title: Assemble Dwarf Infantry with swappable gear on sockets and switch gear by upgrade tier
status: todo
implementer: claude
reviewer: claude
branch: claude/T130-dwarf-gear-tiers
depends_on: [T128]
area: [art, docs]
scope: [art/models/dwarves/**, art/concepts/dwarves/dwarf-infantry/**, art/pipeline/**, tasks/T130-dwarf-infantry-gear-tiers.md, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: [critic-architecture, game-critic]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the Tripo credit budget for the tier-2 helmet and axe (about 60 reference credits) and review the tier-2 concept images before the 3D runs.
---

## Goal

Owner request (2026-12-22): one Dwarf Infantry body that shares its
animations with every gear set. Helmet, axe and shield sit on sockets
on the skeleton's bones and follow every animation. Changing a piece means
swapping the mesh on the same socket, with no new rig or animation work. An
upgrade tier picks the gear: "armor upgrade → better helmet", "weapon
upgrade → better axe". This task proves the flow in Blender and leaves data
and conventions that the engine (Unreal after T126, or Godot) can read to
swap gear while the game runs.

## Context

- Standard: `art/pipeline/README.md` (T128). Gear is separate per piece;
  rigid gear is parented to bones in Blender and becomes static meshes on
  sockets in Unreal (`hand_r_weapon`, `lowerarm_l_shield`, `head_helmet`).
  Deforming armour is skinned to the same skeleton. Same body per race;
  upgrades change gear, not the body.
- Pilot: `art/pipeline/pilot-dwarf-infantry.md`. Inputs in
  `art/concepts/dwarves/dwarf-infantry/v001/`. Heavy files outside git in
  `~/Projects/warlords-media/dwarves/dwarf-infantry/tripo/`:
  `body-p2-rig-walk.fbx` (Smart Mesh P2 body, Tripo rig with 87 bones and
  UE5 Mannequin names `hand_r`, `lowerarm_l`, `head`, and a Walk clip),
  `axe-hd31.glb`, `helmet-hd31.glb`, shield GLB (the shield's back is a
  mirror of its front). Tripo GLBs need
  `npx @gltf-transform/cli copy in.glb out.glb` before Blender imports them.
- The v001 gear was generated independently of the body, so its style only
  roughly matches. It is good enough for tier 1 in this task.
- Pattern to follow: `art/models/undead/skeleton/` (T125), which has a
  `.blend` with gear parented to bones, a `README.md` and `verify.py` run with
  `blender -b <file> --python-exit-code 1 -P verify.py`. Blender 5.3.1.
- The simulation stays independent of models. It only knows upgrade levels;
  the presentation layer maps levels to gear meshes.
- `content/` has no Dwarves race and no gear data yet. Do not add a
  `content/` schema in this task; the mapping file lives with the model and
  moves to `content/` once the Hub can edit it (follow-up).
- The engine decision is open (T126 waits for the UE 5.9 zip). Engine
  integration is a follow-up task, not part of this one.

## Scope

`art/models/dwarves/dwarf-infantry/` (blend, gear tier file, verify script,
previews, README), `art/concepts/dwarves/dwarf-infantry/` (tier-2 gear
concepts), `art/pipeline/` (socket and pivot conventions), this file,
`PROGRESS.md`, `AGENTS.md` (structure line). Nothing in `game/`, `bridge/`,
`simulation/`, `content/` or `unreal/`.

## Requirements

1. **Socket convention** in `art/pipeline/README.md`: socket names per
   slot (`head_helmet`, `hand_r_weapon`, `lowerarm_l_shield`; reserve
   `spine_03_back` and a skinned `body_armor` slot), the parent bone of each,
   and the pivot rule per gear type (weapon: grip centre, blade up along
   +Z; helmet: head centre at the skull base; shield: grip centre with the
   face towards −Y). Every gear mesh of a slot uses the same pivot, scale
   (metres) and orientation, so tiers swap without offsets.
2. **Blender assembly** `art/models/dwarves/dwarf-infantry/dwarf-infantry.blend`:
   P2 body with the Tripo rig scaled to the dwarf's game height (state the
   value and its source in the README), apply transforms, front −Y, Z up.
   Sockets as empties parented to their bones. Each gear mesh is parented to
   its socket empty with an identity local transform. Gear collections per
   slot and tier (`helmet_t1`, `helmet_t2`, `axe_t1`, `axe_t2`,
   `shield_t1`).
3. **Animations** on the body rig only: Walk in place (remove the Tripo root
   motion), Attack (Tripo `preset:biped:slash`), Idle. Gear has no
   keyframes of its own.
4. **Tier-2 gear**: a better helmet and a better axe. Make the concepts from
   the v001 pieces attached as reference (same strict front, white
   background, 2048 PNG; T128 image rules), record a verdict per image,
   show them to the owner, then make the 3D models in Tripo
   (HD v3.1, PBR 2K, delight), and decimate for the game budget. Record
   task IDs, settings and credits in the README.
5. **Gear tier file** `art/models/dwarves/dwarf-infantry/gear-tiers.json`:
   a map from the upgrade track and level to the mesh per slot, for example
   `{"armor": {"1": {"head_helmet": "helmet_t1"}, "2": {"head_helmet": "helmet_t2"}},
   "weapon": {"1": {"hand_r_weapon": "axe_t1"}, "2": {"hand_r_weapon": "axe_t2"}}}`.
   No engine paths; mesh IDs only.
6. **Tier switch script** `apply_tier.py`: reads `gear-tiers.json` and, given
   `--armor N --weapon N`, shows the matching collections and hides the
   others. It changes visibility only and never moves or re-parents gear.
7. **Verification** `verify.py` (headless Blender, non-zero exit on failure).
   Write it first and see it fail on the empty file:
   - every socket exists and is parented to the bone named in the convention;
   - every gear object is parented to its slot's socket with an identity
     local transform;
   - for every tier combination in `gear-tiers.json`, exactly one mesh is
     visible per slot and it is the one the file names;
   - on sampled frames of Walk, Attack and Idle the axe grip stays on the
     `hand_r` bone and the helmet on `head` (distance from the socket's
     rest offset within 1 mm);
   - swapping tier 1 → 2 → 1 leaves the rig, actions and socket transforms
     unchanged (compare before and after);
   - Walk ends where it started (in place), and the feet touch the floor.
8. **Previews** with `art/pipeline/tools/render_views.py` and
   `render_clip.py`: tier 1 and tier 2 side by side in the RTS 3/4 view, and
   the Attack clip with each tier (MP4).
9. **README** for the model: how to open, switch tier, play the actions, run
   `verify.py`, and the follow-up for the engine.

## Acceptance checks

- [ ] `verify.py` fails before the assembly exists and passes after it
      (output in the report).
- [ ] `apply_tier.py --armor 2 --weapon 2` then `--armor 1 --weapon 1`
      shows the right gear, and `verify.py` still passes.
- [ ] Tier previews and Attack clips render; the axe stays in the hand and
      the helmet on the head in every frame (inspected at full size).
- [ ] Socket and pivot conventions documented in `art/pipeline/README.md`.
- [ ] Owner approved the tier-2 concepts before the 3D runs, and the final
      previews.

## Follow-ups (not in this task)

- Engine integration: read `gear-tiers.json`, put the meshes on sockets and
  swap them on the upgrade event during play (Unreal after T126, otherwise
  Godot `BoneAttachment3D`). Test the swap through the upgrade button and its
  shortcut, as the `AGENTS.md` rule requires.
- Crowds: bake one mesh per tier combination for distant units (merged
  mesh or vertex-animation texture), since per-socket gear costs draw calls.
- Skinned armour tier (chest, legs) on the same skeleton, hiding the body
  parts it covers.
- Move the gear map into `content/` with a Hub schema.

## Implementer report

(Changed files, failing and passing `verify.py` output, Tripo runs and
credits, previews, blockers.)

## Review

(No independent reviewer runs in a manual Claude session unless the owner
asks for one.)
