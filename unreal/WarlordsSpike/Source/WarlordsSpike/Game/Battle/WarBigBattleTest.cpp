#include "Game/Battle/WarBigBattle.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Tests/WarTestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	TArray<UWarUnit*> Army(const FWarTestWorld& Test, int32 Side)
	{
		TArray<UWarUnit*> Found;
		for (UWarBody* Body : Test.Match->Bodies())
		{
			if (UWarUnit* Unit = Cast<UWarUnit>(Body); Unit && Unit->IsAlive() && Unit->GetSide() == Side)
			{
				Found.Add(Unit);
			}
		}
		return Found;
	}
}

WAR_TEST(FWarBigBattleTest, "Battle.Big")
bool FWarBigBattleTest::RunTest(const FString&)
{
	{
		FWarTestWorld Test;
		TestEqual(TEXT("four armies of 30 stand"), WarBigBattle::SetUp(*Test.Match, 30, 4, FVector::ZeroVector), 120);
		TSet<FLinearColor> Colours;
		float Nearest = MAX_flt;
		for (int32 Side = 1; Side <= 4; ++Side)
		{
			TestEqual(FString::Printf(TEXT("side %d has its 30"), Side), Army(Test, Side).Num(), 30);
			Colours.Add(Test.Match->Side(Side)->Colour);
			for (int32 Other = Side + 1; Other <= 4; ++Other)
			{
				for (const UWarUnit* Unit : Army(Test, Side))
				{
					for (const UWarUnit* Enemy : Army(Test, Other))
					{
						Nearest = FMath::Min(Nearest, float(FVector::Dist2D(Unit->Place(), Enemy->Place())));
					}
				}
			}
		}
		TestEqual(TEXT("each in its own colour"), Colours.Num(), 4);
		TestTrue(FString::Printf(TEXT("the armies stand apart, %.0f cm"), Nearest), Nearest > 1000.f);
	}
	{
		FWarTestWorld Test;
		WarBigBattle::SetUp(*Test.Match, 12, 3, FVector::ZeroVector);
		Test.World->GetSubsystem<UWarVictory>()->Watch();
		const float Took = Test.Until([&] { return !Test.Match->IsRunning(); }, 400.f);
		TestTrue(FString::Printf(TEXT("they fight until one is left, in %.0f s"), Took), Took > 0.f);
	}
	return true;
}

#endif
