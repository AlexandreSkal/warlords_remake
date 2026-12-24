"""Keep the retargeted Dwarf clips in place (T146).

The dwarf was exported with its armature object as an extra top bone
("DwarfRig" above "root"). Unreal's root lock holds the top bone only, so the
travel in "root" stayed in the pose: the body walked 2 m ahead of the unit
and jumped back every cycle. Without a track, "root" stays in its rest pose.
Run through headless.sh; safe to run again."""
import unreal

ANIMS = "/Game/Warlords/DwarfInfantry/Anims"
A = unreal.AnimationLibrary
fixed = 0
for path in unreal.EditorAssetLibrary.list_assets(ANIMS, recursive=True):
    clip = unreal.load_asset(path)
    if not isinstance(clip, unreal.AnimSequence):
        continue
    if "root" in [str(n) for n in A.get_animation_track_names(clip)]:
        A.remove_bone_animation(clip, "root", False, True)
        unreal.EditorAssetLibrary.save_loaded_asset(clip)
        fixed += 1
    start, end = (A.get_bone_pose_for_time(clip, "root", A.get_sequence_length(clip) * f, False).translation
                  for f in (0, 0.99))
    if (end - start).length() > 0.1:
        raise RuntimeError(f"{clip.get_name()} still travels {end - start}")
print(f"root track removed from {fixed} dwarf clips")
