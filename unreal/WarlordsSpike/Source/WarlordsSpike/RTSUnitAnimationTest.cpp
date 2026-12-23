#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"
#include "Misc/AutomationTest.h"
#include "RTSUnitAnimation.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitAnimationTest, "Warlords.RTSUnit.Animation",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitAnimationTest::RunTest(const FString&)
{
	AActor* Unit = NewObject<AActor>(GetTransientPackage());
	USkeletalMeshComponent* Body = NewObject<USkeletalMeshComponent>(Unit);
	RTSUnitAnimation::MakeCheap(*Unit);
	TestTrue(TEXT("skips poses"), Body->bEnableUpdateRateOptimizations);

	// The engine hands the settings over when the mesh enters the world.
	FAnimUpdateRateParameters Rate;
	Body->OnAnimUpdateRateParamsCreated.ExecuteIfBound(&Rate);
	TestTrue(TEXT("by level of detail"), Rate.bShouldUseLodMap);
	for (int32 Lod = 0; Lod < 4; ++Lod)
	{
		TestEqual(TEXT("frames skipped"), Rate.LODToFrameSkipMap.FindRef(Lod), RTSUnitAnimation::PoseEveryFrames - 1);
	}
	TestTrue(TEXT("does not blend"), Rate.MaxEvalRateForInterpolation <= RTSUnitAnimation::PoseEveryFrames);
	return true;
}

#endif
