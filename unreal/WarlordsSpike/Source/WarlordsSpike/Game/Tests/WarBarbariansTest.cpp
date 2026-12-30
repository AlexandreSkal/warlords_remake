#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The first units of the Barbarians in the game (T658): blows after their clips, and a spear that looks like his. */
WAR_TEST(FWarBarbariansBlowsTest, "Barbarians.Blows")
bool FWarBarbariansBlowsTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	struct FBlow { const TCHAR* Unit; float Frame, Frames; };
	for (const FBlow& Each : {FBlow{TEXT("barbarian"), 23, 43}, {TEXT("reaver"), 28, 55}, {TEXT("thrall"), 21, 44}})
	{
		const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(Each.Unit, 1, 0.f, 0.f));
		TestTrue(FString(Each.Unit) + TEXT(" strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, (Each.Frame - 1.f) / (Each.Frames - 1.f), 0.001f));
		TestEqual(FString(Each.Unit) + TEXT(" throws or not"), Now.Arms->Missile != nullptr, FCString::Strcmp(Each.Unit, TEXT("barbarian")) == 0);
	}
	// His spear flies as long as the one in his hand, 1.93 m, not as the bolt of a machine.
	FWarMissileKind Bolt;
	Bolt.Id = TEXT("bolt");
	FWarShot Spear;
	Spear.Kind = &Bolt;
	Spear.By = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("barbarian")));
	TestEqual(TEXT("his own spear flies"), Test.World->GetSubsystem<UWarShafts>()->LengthOf(Spear), 193.f);
	return true;
}

#endif
