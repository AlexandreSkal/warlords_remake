#include "RTSUnitAnimation.h"

#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"

namespace RTSUnitAnimation
{
	static void Apply(FAnimUpdateRateParameters* Rate)
	{
		Rate->bShouldUseLodMap = true;
		for (int32 Lod = 0; Lod < 8; ++Lod)
		{
			Rate->LODToFrameSkipMap.Add(Lod, PoseEveryFrames - 1);
		}
		Rate->MaxEvalRateForInterpolation = PoseEveryFrames; // the engine blends only below this rate
	}

	void MakeCheap(AActor& Unit)
	{
		Unit.ForEachComponent<USkeletalMeshComponent>(false, [](USkeletalMeshComponent* Mesh)
		{
			Mesh->bEnableUpdateRateOptimizations = true;
			Mesh->OnAnimUpdateRateParamsCreated.BindStatic(&Apply);
			if (Mesh->AnimUpdateRateParams) // already in the world
			{
				Apply(Mesh->AnimUpdateRateParams);
			}
		});
	}
}
