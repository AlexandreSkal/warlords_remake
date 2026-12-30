#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The Kobold, worker of the Orcs, in the game (T673): his claw lands when it does in his clip, frame 28 of 44, and nothing flies from it. */
WAR_TEST(FWarKoboldBlowTest, "Orcs.KoboldBlow")
bool FWarKoboldBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("kobold"), 1, 0.f, 0.f));
	TestTrue(TEXT("strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 27.f / 43.f, 0.001f));
	TestTrue(TEXT("throws nothing"), Now.Arms->Missile == nullptr);
	return true;
}

#endif
