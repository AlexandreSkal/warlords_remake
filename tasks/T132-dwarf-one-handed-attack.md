---
id: T132
title: Animate a one-handed axe attack for Dwarf Infantry
status: review
implementer: claude
reviewer: claude
branch: claude/T132-dwarf-axe-attack
depends_on: [T130]
area: [art]
scope: [art/models/dwarves/**, art/pipeline/**, .mcp.json, AGENTS.md, tasks/T132-dwarf-one-handed-attack.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-gameplay, game-critic]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: watch previews/attack-tier1.mp4, attack-sheet.png and chain-tier1.mp4 and approve the motion
---

## Goal

Owner request (2026-12-22): replace the Dwarf Infantry `Attack` with a
one-handed axe strike that reads well from the RTS camera. The T130 Attack
is Tripo's generic `slash`: 6.6 s long and both arms rise, the shield arm
included. The new clip is short, uses the right arm only, keeps the shield
up in front, has a marked hit moment the game can use for damage and sound,
and starts and ends in the Idle guard so it chains with Idle and repeats
cleanly in combat.

## Context

- Model: `art/models/dwarves/dwarf-infantry/` (T130). `dwarf-infantry.blend`
  is rebuilt by `build_assembly.py` from the Tripo files in
  `~/Projects/warlords-media/dwarves/dwarf-infantry/tripo/` (outside git).
  Rig `DwarfRig` (87 bones, UE Mannequin names: `upperarm_r`, `lowerarm_r`,
  `hand_r`, `spine_01`–`spine_05`, `pelvis`, `clavicle_r`, `lowerarm_l`),
  faces −Y, 1.35 m, 24 fps. Actions `Walk`, `Attack` (slash, 1–159), `Idle`.
- Gear rides on sockets; the axe pivot is the grip, haft +Z, blade edge +X
  (`art/pipeline/README.md`, "Sockets and gear tiers"). Gear never has keys.
- `verify.py` already checks that gear stays on its bone, the floor and
  that tier swaps leave the actions unchanged. Extend it; do not weaken it.
- Reference timing for RTS melee: wind-up, fast strike, short recovery; the
  silhouette of the raised axe must read at game zoom (about 40–60 px tall).
- Tripo offers `tripo_text_to_motion` (~20 reference credits) and
  `tripo_retarget_model` (~10) on the rigged model
  `01a2a050-6642-7f0c-b7ff-a5c148f50e24`. Generated motion is a starting
  take, not a guarantee; the result is judged on renders.
- Blender runs headless by script (`blender -b`). The Blender MCP add-on is
  installed but not used; scripts stay the source of truth.

## Scope

`art/models/dwarves/dwarf-infantry/` (build script, new `clips.json`,
verify, previews, README) and `art/pipeline/` (clip timing and event
convention). No engine or `content/` changes.

## Requirements

1. **Motion design first**, written in the model README before keying:
   phases with frame numbers at 24 fps. Target 1.2 s (29 frames):
   ready (Idle guard, frame 1) → wind-up, axe raised behind the right
   shoulder (about frames 2–11) → strike, diagonal downward chop forward
   (frames 12–15, hit at about frame 14) → follow-through and recovery to
   the ready pose (frames 16–29). Final timing may change after review,
   within 1.0–1.4 s.
2. **Two takes, pick one** (record both in the README):
   - a. Hand-keyed in Blender by a script (`make_attack.py`): FK keys on
     spine, clavicle, upper arm, forearm and hand on the right side, a small
     torso twist and weight shift. Start from the Idle first frame pose.
   - b. Optional Tripo `text_to_motion` take ("dwarf warrior, one-handed
     overhead axe chop with the right arm, shield held in front with the
     left arm, feet planted, returns to guard"), retargeted to the rig.
     Skip if a. is accepted first.
3. **Shield arm**: the left arm holds the shield in front of the body for
   the whole clip (small reaction to the swing allowed).
4. **Feet planted**: no sliding; in place, no root travel.
5. **Loop-ready**: first and last frames match the Idle first frame within
   tolerance, so Idle → Attack → Attack → Idle has no pop.
6. **Clip data** `clips.json` next to the model: per action the frame
   range, fps, loop flag and events, e.g.
   `{"Attack": {"frames": [1, 29], "fps": 24, "loop": false,
   "events": {"hit": 14}}}`. Engine-neutral; the game will use `hit` for
   damage and the impact sound. Document the format in
   `art/pipeline/README.md`.
7. **Keep the slash** as `AttackSlash` (reference), the new clip is `Attack`.
8. **Previews**: Attack per tier in the RTS view at normal speed (MP4), a
   contact sheet with wind-up, hit and recovery frames, and an Idle →
   Attack → Attack → Idle chain clip.

## Acceptance checks

- [x] New `verify.py` checks fail on the current blend and pass after:
      - `Attack` lasts 1.0–1.4 s and `clips.json` has a `hit` event inside it;
      - the axe head (tip of `axe_t1`/`axe_t2`) reaches its highest point
        before `hit` and its highest speed within ±2 frames of `hit`;
      - at the top of the wind-up the axe head is above the head bone;
      - `hand_l` stays in front of the chest (y < chest y) and moves less
        than 15 cm over the clip;
      - `ball_l`/`ball_r` move less than 2 cm (no foot sliding);
      - first and last frames match the Idle first frame (bone rotations
        within 3°, pelvis within 1 cm);
      - existing checks still pass (gear on bone, floor, tier swaps).
- [x] Previews inspected at full size: the strike reads at RTS zoom, the
      axe does not cut through the head, helmet or shield.
- [ ] Owner approved the motion.

## Added 2026-12-22 (owner)

- Owner approved the Tripo credits for take b.
- Configure the Blender MCP for this project (`.mcp.json`) so an agent can
  drive a Blender the owner has open; scripts remain the source of truth.
  Document the start steps and update the Blender MCP milestone in
  `AGENTS.md`.

## Implementer report

Claude, 2026-12-22.

- Motion design table and both takes: `art/models/dwarves/dwarf-infantry/README.md`,
  "One-handed attack". 29 frames (1.21 s), hit on frame 14.
- Take b (Tripo `text_to_motion` 01a2a081-2821-7507-9b36-1b2f7cfc2d9f,
  retarget 01a2a083-30a4-7492-b85e-8389a2edadf1, about 30 reference
  credits): rejected. 2 s, wide stance, torso spins almost half a turn,
  two swings, does not start or end in Idle. Kept as `AttackTripo`.
- Take a (`make_attack.py`): chosen. Keys from the Idle frame-1 pose with
  world-space rotations about bone heads; built by `build_assembly.py`.
- `clips.json` added and its format documented (`art/pipeline/README.md`,
  "Clip data"). Slash kept as `AttackSlash`.
- verify.py: on the T130 blend the new checks failed (`action AttackSlash
  exists`, `clips.json exists`); after: 108 PASS, 0 failures. First tuning
  passes failed on the shield hand (25.9 cm, then 17.1 cm) and placed the
  hit above the head; fixed in `KEYS`.
- Inspection: first sheet showed the right forearm crossing the front of
  the helmet at the top of the wind-up; added 18° of abduction. Chain clip
  checked around the Idle → Attack join: no pop.
- Previews: `previews/attack-tier1.mp4`, `attack-tier2.mp4`,
  `attack-sheet.png`, `attacktripo-sheet.png`, `chain-tier1.mp4`.
  `render_tiers.py` got `sheet` and `chain` modes and a `side` view.
- Blender MCP: `.mcp.json` (blender-mcp 2.0.0 via `uvx`, telemetry off).
  The Blender add-on was updated from v2.9 (protocol 22) to the v2.11 add-on
  bundled with server 2.0.0 (protocol 23); old file backed up. Server
  smoke-tested over stdio (14 tools). The live link to a GUI Blender is not
  tested: it needs the owner to open Blender and a new session. Steps in
  `art/pipeline/README.md`, "Blender MCP"; milestone updated in AGENTS.md.
- Not run: `bridge/build.sh` and `game/verify.sh` (no simulation, bridge,
  game or content changes).

## Review

No independent reviewer ran (manual Claude session; the owner did not ask
for critics). Pending: owner approval of the motion.
