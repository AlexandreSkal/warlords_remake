#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The sword of the Wolfrider lands on the frame its clip shows it, 15 of 36 (T677). */
WAR_TEST(FWarWolfriderBlowTest, "Wolfrider.Blow")
bool FWarWolfriderBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("wolfrider"), 1, 0.f, 0.f));
	TestTrue(TEXT("strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 14.f / 35.f, 0.001f));
	TestTrue(TEXT("a sword is not thrown"), Now.Arms->Missile == nullptr);
	return true;
}

#endif
