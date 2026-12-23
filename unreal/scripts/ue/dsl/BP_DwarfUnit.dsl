(fn `UserConstructionScript`
  (set `SkeletalMeshComponent.SkeletalMeshAsset` (`self.Mesh`) "/Game/Warlords/DwarfInfantry/SK_DwarfInfantry.SK_DwarfInfantry")
  (`SkinnedMeshComponent.SetLeaderPoseComponent` (`self.Helmet`) (`self.Mesh`) false false)
  (`SkinnedMeshComponent.SetLeaderPoseComponent` (`self.Weapon`) (`self.Mesh`) false false)
  (`SkinnedMeshComponent.SetLeaderPoseComponent` (`self.Shield`) (`self.Mesh`) false false))
