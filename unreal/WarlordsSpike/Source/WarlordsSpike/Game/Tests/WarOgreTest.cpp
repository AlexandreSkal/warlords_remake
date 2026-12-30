#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The club of the Ogre lands on the frame his clip shows it, 25 of 43 (T678). */
WAR_TEST(FWarOgreBlowTest, "Ogre.Blow")
bool FWarOgreBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("ogre"), 1, 0.f, 0.f));
	TestTrue(TEXT("strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 24.f / 42.f, 0.001f));
	TestTrue(TEXT("a club is not thrown"), Now.Arms->Missile == nullptr);
	return true;
}

#endif
