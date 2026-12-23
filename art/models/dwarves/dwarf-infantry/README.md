# Dwarf Infantry: one body, swappable gear by upgrade tier

`dwarf-infantry.blend` (Blender 5.3.1) holds one rigged body with its
actions and five gear pieces on sockets. An armor or weapon upgrade swaps
the helmet or the axe on the same socket; the rig and the animations never
change. Built by T130 from the T128 pilot (`art/pipeline/pilot-dwarf-infantry.md`).

| Tier 1 | Tier 2 |
|---|---|
| ![Tier 1](previews/tier1-front.png) | ![Tier 2](previews/tier2-front.png) |

Game camera view: [previews/tiers-rts.png](previews/tiers-rts.png).
Attack per tier: [attack-tier1.mp4](previews/attack-tier1.mp4),
[attack-tier2.mp4](previews/attack-tier2.mp4); key frames
[attack-sheet.png](previews/attack-sheet.png); Idle → Attack → Attack → Idle
[chain-tier1.mp4](previews/chain-tier1.mp4). All five attacks in a row:
[mix-tier1.mp4](previews/mix-tier1.mp4).

## Contents

| Object | What it is |
|---|---|
| `DwarfRig` | Tripo biped rig (87 bones, Unreal Mannequin names), faces −Y, Z up |
| `DwarfBody` | Smart Mesh P2 body, 16.5k triangles, skinned to `DwarfRig` |
| `socket_head_helmet`, `socket_hand_r_weapon`, `socket_lowerarm_l_shield` | Empties parented to `head`, `hand_r`, `lowerarm_l` |
| Collections `gear/helmet_t1`, `helmet_t2`, `axe_t1`, `axe_t2`, `shield_t1` | One gear object each (about 2.9k triangles), parented to its socket with an identity transform |

Actions (24 fps, in place, feet on the floor):

| Action | Frames | Source |
|---|---|---|
| `Walk` | 1–57 | Tripo preset `walk`, travel removed. The preset sways about 20 cm side to side. |
| `Attack` | 1–29 | One-handed axe chop keyed by `make_attack.py` (T132), hit on frame 14. Timing and events in `clips.json`. |
| `AttackDiagonal`, `AttackBackhand`, `AttackLeap`, `AttackShieldBash` | 1–29 | Attack variants keyed by `make_attack_variants.py` (T141), hit on frame 14. |
| `Idle` | 1–369 | Tripo preset `idle`, with a weight shift in the middle. |
| `AttackSlash` | 1–159 | Tripo preset `slash` (the T130 Attack), kept as reference. 6.6 s, both arms rise. |
| `AttackTripo` | 1–48 | T132 take b, Tripo `text_to_motion`. Rejected (see below); kept for comparison. |

Height: **1.35 m** without helmet. Provisional: three quarters of the
Skeleton's 1.80 m working height (T124); confirm with a scale test against
the other races before engine import.

## Switch gear tier

`gear-tiers.json` maps each upgrade level to the gear per socket:

```json
"tracks": {
  "armor":  { "1": { "head_helmet": "helmet_t1" }, "2": { "head_helmet": "helmet_t2" } },
  "weapon": { "1": { "hand_r_weapon": "axe_t1" },  "2": { "hand_r_weapon": "axe_t2" } }
}
```

```sh
blender dwarf-infantry.blend -P apply_tier.py -- --armor 2 --weapon 2          # show
blender -b dwarf-infantry.blend -P apply_tier.py -- --armor 2 --weapon 1 --save # show and save
```

`apply_tier.py` only changes visibility. In the game the same file drives
the swap: when an upgrade completes, put the listed mesh on the socket.

To play an action: select `DwarfRig`, open the Action Editor, pick
`Walk`, `Attack` or `Idle`, set the frame range above and press Space.

## Hold (T137)

`make_hold.py` works on the posed mesh, not on bone positions:

- The wrapped part of both axes is slimmed to 4 cm across so the short
  fingers close around it; the rest of the axe is unchanged.
- The haft lies against the palm at the knuckles. Fingers and thumb bend joint
  by joint until they ride on it. That pose is one constant key per action.
- The shield back sits on the left bracer, 0.92 of the way from elbow to
  wrist, emblem upright.
- Idle and Walk swing the arms out by a constant 12° (right) and 10° (left).
- A hidden cap inside each hand followed the forearm and pierced the hand
  when the wrist bent; it now follows the hand.

`render_tiers.py ... closeup Idle,Walk@15,Attack@14` renders hand and shield
from four sides (`previews/closeup-*.png`).

## One-handed attack (T132)

Motion design (24 fps, 29 frames = 1.21 s). The game reads the frame range
and the `hit` event from `clips.json` (format: `art/pipeline/README.md`,
"Clip data").

| Frames | Phase | Pose |
|---|---|---|
| 1 | Ready | Idle frame 1 (guard). |
| 2–5 | Anticipation | Axe lifts in front, torso starts to turn the right shoulder back, shield comes up a little. |
| 6–11 | Wind-up | Elbow high and out from the helmet, axe head cocked back over the right shoulder, torso turned 12° and leaning back 5°. |
| 12–14 | Strike | Elbow drops (12), then the axe snaps over the top and down; torso turns forward and leans 12° into the blow. |
| **14** | **Hit** | Arm forward, wrist snapped so the haft extends the arm; axe head 0.7 m in front at 0.9 m height. |
| 15–16 | Follow-through | Axe keeps going down to about 0.6 m. |
| 17–29 | Recovery | Back to the Idle guard; frame 29 equals frame 1. |

Measured (verify.py): highest axe point on frame 13, fastest between frames
13 and 14, shield hand moves 14 cm and stays in front of the chest, feet
move 0.0 cm, first and last frames equal Idle frame 1.

`make_attack.py` keys every bone at the key frames above, starting from
the pose of Idle frame 1 and adding world-space rotations about each bone's
head (spine twist and lean, right arm flex and abduction, left arm small
raise). The legs and pelvis are never touched, so the feet stay planted
and the clip stands on the floor like Idle. To change the motion, edit
`KEYS` and run:

```sh
blender -b dwarf-infantry.blend --python-exit-code 1 -P make_attack.py -- --save
blender -b dwarf-infantry.blend --python-exit-code 1 -P verify.py
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews sheet Attack
```

Takes compared:

- **a. Hand-keyed (`make_attack.py`) — chosen.** Passes every check; reads
  at RTS zoom as raise, overhead chop, recover.
- **b. Tripo `text_to_motion` → retarget (`AttackTripo`) — rejected.**
  Prompt: guard stance, right arm raises the axe over the right shoulder,
  diagonal chop, shield in front, feet planted. Result: 2 s, a wide stance
  (feet 0.6 m apart against 0.2 m in Idle), the torso spins almost half a
  turn and the axe swings twice; it does not start or end in the Idle
  pose. Sheet: [attacktripo-sheet.png](previews/attacktripo-sheet.png).

## Attack variants (T141)

Four more attacks to mix with `Attack` so a long fight does not repeat one
chop. All five have the same length (29 frames) and hit frame (14) and start
and end on Idle frame 1, so any order plays without a pop and the choice
never changes combat timing.

| Clip | Body | Weapon | Weight |
|---|---|---|---|
| `Attack` | feet planted, slight twist | overhead chop | 3 |
| `AttackDiagonal` | step forward, shoulders turn right to left | high right to low left | 3 |
| `AttackBackhand` | coils to the left, uncoils to the right | sweep out to the right | 2 |
| `AttackLeap` | crouch, hop forward, land low | axe raised in the air, slam on landing | 1 |
| `AttackShieldBash` | step in behind the shield | shield punch, axe held back | 1 |

`clips.json` lists them in `sets.melee` with these weights. The game does not
draw from the set yet.

`make_attack_variants.py` keys every frame. `CLIPS` holds the key poses
(pelvis, hips, chest, each hand from its shoulder, haft and blade direction,
elbow side) and `STEPS` the footsteps; two-bone IK solves arms and legs. To
change a motion edit those tables and run:

```sh
blender -b dwarf-infantry.blend --python-exit-code 1 -P make_attack_variants.py -- --save
blender -b dwarf-infantry.blend --python-exit-code 1 -P verify.py
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews sheet AttackLeap
```

If the elbow flips when the hand passes near the shoulder, move the hand
further out and give `pole_r` on the keys before and after.

Contact sheets: [diagonal](previews/attackdiagonal-sheet.png),
[backhand](previews/attackbackhand-sheet.png),
[leap](previews/attackleap-sheet.png),
[shield bash](previews/attackshieldbash-sheet.png). One video per clip and tier in
`previews/`.

## Checks

```sh
blender -b dwarf-infantry.blend --python-exit-code 1 -P verify.py
```

265 checks: rig and body present, skinned, 1.35 m, facing −Y, on the floor;
each socket on its bone; each gear piece on its socket with an identity
transform, no keys, pivot inside the piece, at most 4000 triangles; every
tier combination shows exactly one piece per socket; swapping 1 → 2 → 1
changes nothing in the rig, actions, sockets or gear transforms; in Walk,
Attack, AttackSlash and Idle every piece stays on its bone (under 1 mm),
feet touch the floor and Walk stays in place; Attack matches `clips.json`,
lasts 1.0–1.4 s, the axe head peaks before the hit and above the head and
is fastest within 2 frames of the hit, the shield hand stays in front of
the chest and moves under 15 cm, the feet move under 2 cm, and the first
and last frames match Idle frame 1 (3°, 1 cm). The hold (T137): the haft
lies against the palm, each finger and the thumb close around it, the hand
pose is the same in every action, the shield centre is near the wrist and its
back on the bracer, and axe and shield stay out of the body and of each other
in Idle, Walk and Attack (sampled frames, gear vertices; the holding arm is
left out of that check). The variants (T141): same frames and hit as Attack,
fastest near the hit, reach at the hit, the blade leads the cut, the wrist bends
at most 65°, planted feet do not slide, first and last frames equal Idle
frame 1, no joint turns more than 32° per frame outside the strike (75° in it),
and any two attacks follow paths at least 15 cm apart.

## Rebuild

The sources are outside git on pc-gamer in
`~/Projects/warlords-media/dwarves/dwarf-infantry/tripo/` (FBX, GLB).

```sh
blender -b --python-exit-code 1 -P build_assembly.py -- ~/Projects/warlords-media/dwarves/dwarf-infantry/tripo
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews stills Idle
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews clips Attack
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews sheet Attack,AttackTripo
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews chain
V=AttackDiagonal,AttackBackhand,AttackLeap,AttackShieldBash
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews clips $V
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews sheet $V
blender -b dwarf-infantry.blend -P render_tiers.py -- $PWD/previews chain Attack,$V   # mix-tier1.mp4
```

Give `render_tiers.py` an absolute output folder.

`build_assembly.py` turns the rig to −Y, scales it, removes walk travel,
lifts each clip to the floor, orients and decimates the gear, closes the
right hand on the axe and seats the shield (`make_hold.py`), keys Attack
(`make_attack.py`) and its variants (`make_attack_variants.py`), fits each helmet over the cranium (ray test), makes gear materials
double-sided and opaque, shrinks textures to 1K JPEG and packs them.
Socket and pivot rules: `art/pipeline/README.md`, "Sockets and gear tiers".

## Sources and Tripo runs

| Piece | Concept | Tripo task | Settings |
|---|---|---|---|
| Body, rig, Walk | `art/concepts/dwarves/dwarf-infantry/v001/` | see the pilot notes | P2 quads, biped rig spec `unreal` |
| AttackSlash | — | `01a2a05d-da64-7bb2-932e-0fca374647d2` | retarget `preset:biped:slash` |
| AttackTripo | — | motion `01a2a081-2821-7507-9b36-1b2f7cfc2d9f`, retarget `01a2a083-30a4-7492-b85e-8389a2edadf1` | `text_to_motion` 2 s, retarget `user_generated`; file `clips/chop-ttm.fbx` |
| Idle | — | `01a2a061-66c5-7268-9d00-5fc15b1a1f98` | retarget `preset:biped:idle` |
| `helmet_t1`, `axe_t1`, `shield_t1` | `v001/gear-*.png` | see the pilot notes | HD v3.1, PBR 2K, delight |
| `helmet_t2` | `v001/tier2/gear-helmet-t2.png` | `01a2a063-dfb7-7dd5-9bc2-7a4647847c49` | HD v3.1, PBR 2K, delight |
| `axe_t2` | `v001/tier2/gear-axe-t2.png` | `01a2a064-12fe-70e0-a8c1-9a679258e709` | HD v3.1, PBR 2K, delight |

T130 Tripo use: two HD models (~30 reference credits each) and two
retargets (~10 each), about 80 reference credits; check the real charge
in Studio.

Tier-2 concepts: Canva image generation with the tier-1 piece attached as
reference, Canva 4× upscale, background removed locally (rembg,
`birefnet-general`) because the upscale turned the transparent background
black with a glow, then placed on white at 2048 px. Verdicts: helmet
`pass` (strict front, same shape and cheek guards, brass rune band, short
horns, no head inside); axe `pass` (flat side view, same haft and grip,
larger blade, brass runes and pommel). The first axe prompt was refused by
Canva's safety filter; the second, worded as a game item, passed. The owner
approved both before the 3D runs.

## Known limits and next steps

- The engine must draw the clip from `sets.melee`; nothing does yet.
- The left hand hangs open beside the shield: there is no strap or handle to
  hold on the shield model.
- `AttackSlash` and `AttackTripo` are kept for reference only; they have the
  closed hand but the gear may touch the body there.
- No LODs yet; gear is about 2.9k triangles per piece, the body 16.5k.
- Engine integration (Unreal after T126, or Godot `BoneAttachment3D`):
  read `gear-tiers.json`, put the meshes on sockets and swap them when an
  upgrade completes, tested through the upgrade button and its shortcut.
