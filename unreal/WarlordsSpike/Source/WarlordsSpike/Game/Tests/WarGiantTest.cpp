#include "Game/Combat/WarCombat.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The mace of the Giant lands on the frame his clip shows it, 29 of 52 (T674). */
WAR_TEST(FWarGiantBlowTest, "Giant.Blow")
bool FWarGiantBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("giant"), 1, 0.f, 0.f));
	TestTrue(TEXT("strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 28.f / 51.f, 0.001f));
	TestTrue(TEXT("the mace is not thrown"), Now.Arms->Missile == nullptr);
	return true;
}

/** His blow hurts all around the one it hits, so the ground shows it: dust and a dent (T674). */
WAR_TEST(FWarGiantDustTest, "Giant.Dust")
bool FWarGiantDustTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarEffects& Effects = *Test.World->GetSubsystem<UWarEffects>();
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	const UWarUnit* Giant = Test.Unit(TEXT("giant"), 1, 0.f, 0.f);
	const UWarUnit* Orc = Test.Unit(TEXT("orc"), 1, 0.f, 400.f);
	const UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 150.f, 0.f);
	Combat.OnBlow.Broadcast(*Orc, *Foe);
	TestEqual(TEXT("a sword leaves the ground alone"), Effects.Stains(EWarStain::Dent), 0);
	const int32 Before = Effects.NextPlace();
	Combat.OnBlow.Broadcast(*Giant, *Foe);
	TestEqual(TEXT("the mace dents it"), Effects.Stains(EWarStain::Dent), 1);
	TestTrue(TEXT("and throws up dust"), Effects.NextPlace() > Before);
	return true;
}

#endif
