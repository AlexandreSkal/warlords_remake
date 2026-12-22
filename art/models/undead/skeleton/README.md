# Skeleton V3

Open `skeleton.blend` in Blender 5.3.1. The camera frames the posed model. Use F12 for the Cycles portrait or switch to rendered shading to see the procedural wear. The scene needs no external textures.

- Select the pivot empty in Helmet, Sword or Shield to move the whole item. The mesh parts have individual origins for editing.
- Skeleton contains the bones rigidly parented to the armature. Studio contains the camera, lights, floor and backdrop. Hide Studio when inspecting the meshes.
- The vertical axis is Z and the front faces negative Y. The working height is about 1.80 m including the helmet. The original 46 px measurement is a projected sprite reference only.
- This is a modeling asset. Retopology, UV baking and engine integration are separate steps.

[Concept](../../../concepts/undead/skeleton.png) · [Projected scale](../../../concepts/undead/scale.md)

## Anatomy pass

[Table 3, Forensic Sciences Research](https://academic.oup.com/view-large/408184393) reports sample means of 47.4 cm for the left femur, 38.7 cm for the tibia, 33.7 cm for the humerus and 25.1 cm for the radius. These are sample references, not universal proportions. The modeled vertical extents in the neutral pose changed from 41.3 to 47.8 cm for the femur and 43.8 to 38.9 cm for the tibia. Mesh extents and osteometric landmarks are approximate counterparts. Both upper arms now span about 32 cm between joints, both forearms about 25 cm. The narrower thorax has twelve rib pairs. Foot length and stance were adjusted for balance.

## Playback

Select **Skeleton Rig** in the Outliner. In the bottom area, choose Action Editor from the Dope Sheet mode menu if needed. Choose the action, set the playback range below and press Space. The file opens on Attack at the neutral pose. Use Alt+A in the 3D viewport to deselect if the outline obscures a detail. Enable overlays to see the 20 armature bones in Pose Mode. The procedural materials need no external maps.

| Action | Frames at 24 fps | Notes |
| --- | --- | --- |
| Walk | 1–24 | In place. Frame 25 repeats frame 1. Approximate travel speed for playback is 1.08 m/s. |
| Attack | 1–33 | Raise at 11, cut through 15–17, return to guard. |
| Death | 1–44 | Recoil, fall backward, settle and hold. Do not loop. |

Each action is saved independently. The FK poses are keyed on every frame. Equipment pivots follow the hands and head. The three actions are authored in Blender only. Movement, damage and death logic in the game are unchanged.

Run `blender -b skeleton.blend --python-exit-code 1 -P verify.py` here to check proportions, equipment parenting, floor contact, stride closure, sword reach and final pose.
