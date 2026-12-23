# Dwarf Infantry: one body, swappable gear by upgrade tier

`dwarf-infantry.blend` (Blender 5.3.1) holds one rigged body with three
actions and five gear pieces on sockets. An armor or weapon upgrade swaps
the helmet or the axe on the same socket; the rig and the animations never
change. Built by T130 from the T128 pilot (`art/pipeline/pilot-dwarf-infantry.md`).

| Tier 1 | Tier 2 |
|---|---|
| ![Tier 1](previews/tier1-front.png) | ![Tier 2](previews/tier2-front.png) |

Game camera view: [previews/tiers-rts.png](previews/tiers-rts.png).
Attack per tier: [attack-tier1.mp4](previews/attack-tier1.mp4),
[attack-tier2.mp4](previews/attack-tier2.mp4).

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
| `Attack` | 1–159 | Tripo preset `slash`. The strike is around frames 40–60; the clip is long and lifts both arms. |
| `Idle` | 1–369 | Tripo preset `idle`, with a weight shift in the middle. |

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

## Checks

```sh
blender -b dwarf-infantry.blend --python-exit-code 1 -P verify.py
```

85 checks: rig and body present, skinned, 1.35 m, facing −Y, on the floor;
each socket on its bone; each gear piece on its socket with an identity
transform, no keys, pivot inside the piece, at most 4000 triangles; every
tier combination shows exactly one piece per socket; swapping 1 → 2 → 1
changes nothing in the rig, actions, sockets or gear transforms; in Walk,
Attack and Idle every piece stays on its bone (under 1 mm), feet touch the
floor and Walk stays in place.

## Rebuild

The sources are outside git on pc-gamer in
`~/Projects/warlords-media/dwarves/dwarf-infantry/tripo/` (FBX, GLB).

```sh
blender -b --python-exit-code 1 -P build_assembly.py -- ~/Projects/warlords-media/dwarves/dwarf-infantry/tripo
blender -b dwarf-infantry.blend -P render_tiers.py -- previews stills Idle
blender -b dwarf-infantry.blend -P render_tiers.py -- previews clips Attack
```

`build_assembly.py` turns the rig to −Y, scales it, removes walk travel,
lifts each clip to the floor, places the sockets, orients and decimates the
gear, fits each helmet over the cranium (ray test), makes gear materials
double-sided and opaque, shrinks textures to 1K JPEG and packs them.
Socket and pivot rules: `art/pipeline/README.md`, "Sockets and gear tiers".

## Sources and Tripo runs

| Piece | Concept | Tripo task | Settings |
|---|---|---|---|
| Body, rig, Walk | `art/concepts/dwarves/dwarf-infantry/v001/` | see the pilot notes | P2 quads, biped rig spec `unreal` |
| Attack | — | `01a2a05d-da64-7bb2-932e-0fca374647d2` | retarget `preset:biped:slash` |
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

- Attack is Tripo's generic slash: 6.6 s and both arms rise, shield arm
  included. A one-handed axe strike of about 1.2 s is the next motion task.
- The right hand keeps Tripo's finger pose; it reads as closed in Idle but
  is not a modelled fist.
- No LODs yet; gear is about 2.9k triangles per piece, the body 16.5k.
- Engine integration (Unreal after T126, or Godot `BoneAttachment3D`):
  read `gear-tiers.json`, put the meshes on sockets and swap them when an
  upgrade completes, tested through the upgrade button and its shortcut.
