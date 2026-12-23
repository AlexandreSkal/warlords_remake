# Pilot: Dwarf Infantry through Tripo (T128, 2026-12-22)

Inputs: `art/concepts/dwarves/dwarf-infantry/v001/`. Heavy outputs (GLB, FBX,
full renders) are outside git in
`~/Projects/warlords-media/dwarves/dwarf-infantry/tripo/` on pc-gamer.

## Inputs

| File | How it was made |
|---|---|
| `body-tpose-front.png` | Canva image generation, prompt below; 4× upscale, white border, 2048 px. |
| `gear-axe.png`, `gear-helmet.png`, `gear-shield.png` | Same, one piece per image. |
| `tripo-views/{front,left,back,right}.jpg` | Tripo *Generate multiview images* from the body (no credits). Reviewed: consistent pose and scale; Tripo invented a belt strap and back slit. |

Body prompt (gear prompts follow the same pattern):

> Character model sheet for a 3D game asset: a single stocky fantasy dwarf
> infantryman, full body, front view only, standing in a strict T-pose (arms
> straight out horizontally at shoulder height, palms facing down, fingers
> together and slightly spread, legs straight with feet shoulder-width apart,
> facing camera). Orthographic, camera at chest height, no perspective
> distortion. Base body only: NO helmet, NO weapon, NO shield, no cape. [...]
> Even flat studio lighting, no cast shadows, no rim light, no dramatic
> highlights. Plain pure white background, no floor, no text, no labels, no
> frame. Whole figure centered with margin around it, arms fully visible to
> the fingertips.

## Runs

| Run | Tripo task | Settings | Result | Ref. credits |
|---|---|---|---|---|
| Multiview images | `01a2a04b-2398-7a78-9566-d957a27e86a3` | default | 4 views, 1024 px, consistent | 0 |
| Body, single image | `01a2a04b-3176-7e6c-a765-c1be5f694ffa` | HD v3.1, PBR 2K, delight | Clean; ~996k tris; plain back | ~30 |
| Body, multi-view | `01a2a04c-f40f-7506-ac43-1ee99f0cad4b` | HD v3.1, PBR 2K, delight | Clean; ~973k tris; back detail from views | ~30 |
| Body, multi-view Smart Mesh | `01a2a04d-0018-7943-a2aa-3fbc74ff584c` | Nexus v2 (P2), quads, 8k limit, symmetry | **7,380 quads / 16.5k tris**, textured, near-HD look | ~100 |
| Axe | `01a2a04b-3df3-73fd-b099-512d39d14d12` | HD v3.1, PBR 2K | Clean, both sides consistent; ~987k tris | ~30 |
| Helmet | `01a2a04b-4c3f-73e6-94e0-61efa946b63e` | HD v3.1, PBR 2K | Clean, hollow inside; ~999k tris | ~30 |
| Shield | `01a2a04b-5aa4-781b-a9fd-82651ad5c7a4` | HD v3.1, PBR 2K | Front good; **back is a mirror of the front** (no grip or straps) | ~30 |
| Rig | `01a2a04f-ff2e-726d-ac48-5a2c09f80b1e` | biped, spec `unreal` | 87 bones, UE5 Mannequin names (`hand_r`, `lowerarm_l`, `head`, `ik_*`) | ~20 |
| Walk | `01a2a051-00e9-7afe-84c3-f0385ea22bc9` | preset `preset:biped:walk` | 57 frames at 24 fps; clean arms and legs | ~10 |

Total about 310 reference credits (check the real charge in Studio).

Previews in `art/concepts/dwarves/dwarf-infantry/v001/results/`.

## Findings

1. **T-pose body without gear works.** No fused limbs, fingers readable,
   gaps at armpits and legs kept. The rule "nothing in hands" holds.
2. **Separate gear works** and costs one generation per piece. Pieces with
   a hidden side need that side drawn: the shield's back was invented as a
   copy of its front. Add `gear-<piece>-back.png` and use multi-view for
   shields, cloaks and anything with an inside.
3. **Multi-view from Tripo's own views** gives a richer back than a single
   image, but Tripo invents details (strap, slit). Review the views before
   paying for the 3D run; regenerate or paint over wrong views.
4. **Smart Mesh P2 (quads) is the game candidate**: 16.5k triangles, clean
   quads, textured, rigs directly. Still above the 3–6k RTS LOD0 target, so
   Blender adds LODs (decimate) or the P2 face limit goes lower (test 3–4k).
   HD runs (~1M tris) are only reference/bake sources.
5. **Tripo GLB uses `EXT_meshopt_compression`**; the distro Blender 5.3 has no
   decoder. Use **FBX** for Blender (opens directly) or decode GLB with
   `npx @gltf-transform/cli copy in.glb out.glb`.
6. **Orientation and scale:** GLB faces +X after Blender's glTF import; FBX
   rigs also face +X (toes along +X; corrected in T130, which turns them to −Y). Tripo normalises the longest side to 1 (body 0.94 m tall).
   Scale every unit to its game height in Blender before export.
7. **Rig preset `unreal`** gives UE5 Mannequin bone names, so UE5 IK
   Retargeter and Mannequin animations should map directly (to verify in
   T126). Walk preset has **root motion** (the unit leaves the frame); RTS
   clips should be in place or the root extracted in Unreal.
8. Canva image generation returns 200 px previews; the 4× upscale gives an
   8192 px JPEG that we downsize to 2048 PNG.

## Next steps

- Redo with the updated standard: approve a full `character-front.png`
  first, then derive body and gear from it with the image attached (the
  pilot generated gear independently, so its style only roughly matches).

- Shield back view and a second shield run with multi-view.
- P2 at 3–4k faces to find the lowest acceptable LOD0.
- Blender: attach axe (hand_r), shield (lowerarm_l), helmet (head), scale to
  game height — done in T130 (`art/models/dwarves/dwarf-infantry/`); export
  FBX and import in UE5 (T126) remain.
- Attack (`preset:biped:slash`) and idle clips for the Hub animation slots.
