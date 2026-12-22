# Skeleton V3

Open `skeleton.blend` in Blender 5.3.1. The camera frames the posed model. Use F12 for the Cycles portrait or switch to rendered shading to see the procedural wear. The scene needs no external textures.

- Select the pivot empty in Helmet, Sword or Shield to move the whole item. The mesh parts have individual origins for editing.
- Skeleton contains the bones in a fixed presentation pose. Studio contains the camera, lights, floor and backdrop. Hide Studio when inspecting the meshes.
- The vertical axis is Z and the front faces negative Y. The working height is about 1.80 m including the helmet. The original 46 px measurement is a projected sprite reference only.
- This is a modeling asset. Rigging, retopology, UV baking and engine integration are separate steps.

[Concept](../../../concepts/undead/skeleton.png) · [Projected scale](../../../concepts/undead/scale.md)

## Anatomy pass

[Table 3, Forensic Sciences Research](https://academic.oup.com/view-large/408184393) reports sample means of 47.4 cm for the left femur, 38.7 cm for the tibia, 33.7 cm for the humerus and 25.1 cm for the radius. These are sample references, not universal proportions. The modeled vertical extents in the neutral pose changed from 41.3 to 47.8 cm for the femur and 43.8 to 38.9 cm for the tibia. Mesh extents and osteometric landmarks are approximate counterparts. Both upper arms now span about 32 cm between joints, both forearms about 25 cm. The narrower thorax has twelve rib pairs. Foot length and stance were adjusted for balance.
