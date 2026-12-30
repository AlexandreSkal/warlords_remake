#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The club of the Goblin lands on the frame his clip shows it, 18 of 39 (T669). */
WAR_TEST(FWarGoblinBlowTest, "Goblin.Blow")
bool FWarGoblinBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("goblin"), 1, 0.f, 0.f));
	TestTrue(TEXT("strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 17.f / 38.f, 0.001f));
	TestTrue(TEXT("a club is not thrown"), Now.Arms->Missile == nullptr);
	return true;
}

#endif
