---
title: Art and animation pipeline (Blender)
area: Content and production
order: 1
status: draft
---

## Summary

The first decision is **real-time 3D vs. 3D-rendered sprites**. Both start in Blender. Pre-rendered sprites (the Age of Empires II DE route) give a painterly look and cheap runtime cost, but multiply asset size by directions x frames x zoom levels and lock the camera angle. Real-time 3D allows camera rotation/zoom, lighting and physics, but needs LODs, instancing and GPU animation to show hundreds of units. Either way, RTS art is judged at a small on-screen size, so **readability** (silhouette, team colour, value contrast) beats detail. The pipeline must be automated and reproducible: one-click export from Blender with validation, because an RTS has hundreds of assets per race.

## Good practices

- **Readability rules first**: test every unit at default gameplay zoom in greyscale; slightly exaggerated silhouettes and weapons; a dedicated team-colour mask channel; each race with a distinct shape language and palette; reserve saturated/emissive colours for gameplay (spells, selection).
- **Blender conventions**: 1 unit = 1 m, apply transforms before export, consistent forward axis per engine, origin at ground contact point, naming scheme (`race_unit_variant_LODn`), one collection per exportable asset.
- **Format**: glTF 2.0 for Godot (recommended by its docs); FBX for Unreal/Unity. Unreal skeletal meshes are a known scale trap (cm vs. m); validate one rigged unit end to end before scaling production.
- **Animation**: one action per clip, pushed to NLA tracks or exported as named actions; a shared rig per body type (humanoid, beast, large monster) so clips are reused across races; root motion off for RTS units (the sim moves them, animation follows speed); standard clip set: idle, walk, run, attack (variants), cast, hit, death, work/gather.
- **Crowds**: skinned meshes do not scale to thousands of units; use GPU instancing with vertex animation textures or bone-matrix textures for common units, full skeletal for heroes and close-ups.
- **LODs and texture budget** per unit class, generated or authored, with the lowest LOD near silhouette-only.
- **Automation**: export scripts (Blender Python) that apply naming, LODs, validation (tri count, missing team mask, scale, backface culling) and write metadata; CI check on import.
- **Version art like code**: Git LFS or Perforce, clear ownership and live/working states.
- **Decouple visuals from simulation**: hit boxes and footprints are data in the sim, not derived from meshes; animation is presentation only and never affects deterministic gameplay.

## Lessons from reference games

- **Age of Empires II DE**: units and buildings modelled in 3D and rendered to sprites; 32 facing directions (up from 8) and three renders per asset for different resolutions, pushing the install from ~300 MB to ~17 GB. Sprite pipelines scale storage, not runtime cost.
- **Age of Empires III DE**: ~6,000 assets remodelled and retextured over ~24 months; slightly exaggerated silhouettes inspired by tabletop miniatures; bloom reduced for readability; a colour-blind mode; custom tools automated repetitive tasks such as building destruction and export.
- **Age of Empires II (original)**: the postmortem cites missing art asset management (no clear ownership, live versions or history across tens of thousands of frames) as a major problem, while a GUI art tool that replaced DOS utilities was a big win.
- **Age of Empires IV**: the creative director put readability and playability at the top of the visual direction, using accent colours so units and weapons read at low fidelity; players still debate whether team colours are too loud.
- **GPU Gems 3 (NVIDIA crowd demo)**: bone matrices in textures plus instancing rendered ~10,000 animated characters, the standard reference for large crowds.

## Common risks

- Choosing sprite vs. 3D late, after assets are made.
- Scale/axis/rig problems discovered only when hundreds of assets exist.
- Beautiful models that are unreadable at gameplay zoom.
- Animation timing coupled to gameplay (attack damage tied to animation frames) causing desyncs or balance drift.
- No asset tracking; lost or duplicated work.

## Open questions for Warlords

1. Real-time 3D or pre-rendered sprites? Is camera rotation required?
2. Which engine (Godot glTF route, Unreal FBX route, Unity, custom)? The export pipeline depends on it.
3. Target units on screen and minimum GPU, which decide instancing/VAT needs.
4. How many shared skeletons across races, and do heroes get unique rigs?
5. Art style: stylised (easier readability, longer life) or realistic?
6. Who maintains the Blender export scripts, and what validation blocks a broken asset?
7. Is building destruction modelled (fracture, stages) or a generic effect?

## Sources

- [Age of Empires: Definitive Edition, is it a 3D or 2D game? (official news)](https://www.ageofempires.com/news/age-empires-definitive-edition-3d-2d-game/)
- [The art of Age of Empires III: Definitive Edition (official news)](https://www.ageofempires.com/news/the-art-of-aoe3de/)
- [Postmortem: Age of Empires II: Age of Kings (Game Developer)](https://gamedeveloper.com/design/postmortem-ensemble-studio-s-age-of-empires-ii-age-of-kings)
- [Windows Central: Age of Empires 4 developer interview](https://windowscentral.com/age-empires-4-preview-event-interview)
- [Godot docs: available 3D formats](https://docs.godotengine.org/en/4.6/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html)
- [Godot docs: animating thousands of fish with MultiMeshInstance3D](https://docs.godotengine.org/de/4.5/tutorials/performance/vertex_animation/animating_thousands_of_fish.html)
- [NVIDIA GPU Gems 3, ch. 2: Animated Crowd Rendering](https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch02.html)
- [Unreal Engine docs: FBX import options reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-import-options-reference-in-unreal-engine)
- [Blender bug report: FBX scale problems when exporting to Unreal](https://developer.blender.org/T99075)
- [Unreal forums: rendering 10,000+ soldiers efficiently](https://forums.unrealengine.com/t/how-to-efficiently-render-10-000-or-more-soldiers/2130550)
