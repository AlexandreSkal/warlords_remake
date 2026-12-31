#include "Game/Tests/WarTestWorld.h"
#include "HAL/IConsoleManager.h"

#if WITH_DEV_AUTOMATION_TESTS
WAR_TEST(FWarLabTest, "Battle.Lab")
bool FWarLabTest::RunTest(const FString&)
{
	struct FCase { const TCHAR* Name; int32 Blue, Red; };
	for (const FCase& Scenario : TArray<FCase>{{TEXT("line"),20,20},{TEXT("ranks"),50,50},{TEXT("giant"),12,1},
		{TEXT("flank"),18,14},{TEXT("siege"),30,12},{TEXT("retreat"),16,16}})
	{
		FWarTestWorld Test;
		const FString Command = FString::Printf(TEXT("War.Lab %s"), Scenario.Name);
		if (!TestTrue(Command, IConsoleManager::Get().ProcessUserConsoleInput(*Command, *GLog, Test.World))) { return false; }
		int32 Blue = 0, Red = 0;
		double Closest = MAX_dbl;
		for (UWarBody* Body : Test.Match->Bodies())
		{
			if (!Body->IsA<UWarUnit>()) { continue; }
			if (Body->GetSide() == 2) { ++Red; continue; }
			++Blue;
			for (UWarBody* Other : Test.Match->Bodies())
			{
				if (Other->GetSide() == 2) { Closest = FMath::Min(Closest, FVector::Dist2D(Body->Place(), Other->Place())); }
			}
		}
		TestEqual(Command + TEXT(" blue"), Blue, Scenario.Blue);
		TestEqual(Command + TEXT(" red"), Red, Scenario.Red);
		if (Command == TEXT("War.Lab line")) { TestTrue(TEXT("50 metres between front ranks"), FMath::IsNearlyEqual(Closest, 5000.0, 1.0)); }
	}
	return true;
}
#endif
