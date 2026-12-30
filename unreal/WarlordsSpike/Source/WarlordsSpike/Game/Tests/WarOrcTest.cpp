#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The broad sword of the Orc lands on the frame his clip shows it, 42 of 62 (T668). */
WAR_TEST(FWarOrcBlowTest, "Orc.Blow")
bool FWarOrcBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("orc"), 1, 0.f, 0.f));
	TestTrue(TEXT("strikes with his clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 41.f / 61.f, 0.001f));
	TestTrue(TEXT("a sword is not thrown"), Now.Arms->Missile == nullptr);
	return true;
}

#endif
