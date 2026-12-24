#include "Game/Arena/WarArena.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Game/WarSide.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	struct FArenaWorld : FWarTestWorld
	{
		UWarArena& Arena = *World->GetSubsystem<UWarArena>();
		TArray<UWarBody*> Of(int32 Side) const
		{
			TArray<UWarBody*> Found;
			for (UWarBody* Body : Match->Bodies())
			{
				if (IsValid(Body) && Body->IsAlive() && Body->GetSide() == Side) { Found.Add(Body); }
			}
			return Found;
		}
	};
}

WAR_TEST(FWarArenaBattlesTest, "Arena.Battles")
bool FWarArenaBattlesTest::RunTest(const FString&)
{
	const FWarCatalog& Catalog = FWarCatalog::Get();
	TestTrue(TEXT("there are battles"), UWarArena::Battles().Num() >= 5);
	for (const FWarBattle& Each : UWarArena::Battles())
	{
		bool bSides[3] = {}, bGoes = false;
		for (const FWarBattleLine& Line : Each.Lines)
		{
			TestTrue(FString::Printf(TEXT("%s: %s is known"), *Each.Id.ToString(), *Line.Type.ToString()), Catalog.Unit(Line.Type) || Catalog.Building(Line.Type));
			if (TestTrue(TEXT("a side is 1 or 2"), Line.Side == 1 || Line.Side == 2)) { bSides[Line.Side] = true; }
			bGoes |= Line.bGoes;
		}
		TestTrue(Each.Id.ToString() + TEXT(" has two sides, a mover and an end"), bSides[1] && bSides[2] && bGoes && Each.Seconds > 0.f);
	}
	return true;
}

WAR_TEST(FWarArenaFightTest, "Arena.Fight")
bool FWarArenaFightTest::RunTest(const FString&)
{
	FArenaWorld Test;
	const int32 Siege = UWarArena::Find(TEXT("ballista-tower-siegecraft")), Plain = UWarArena::Find(TEXT("infantry-crossbow"));
	if (!TestTrue(TEXT("the battles are there"), Siege != INDEX_NONE && Plain != INDEX_NONE))
	{
		return false;
	}
	Test.Arena.SetUp(Siege);
	TestEqual(TEXT("three Ballistas"), Test.Of(1).Num(), 3);
	TestTrue(TEXT("against a finished Tower"), Test.Of(2).Num() == 1 && Test.Of(2)[0]->Type == TEXT("tower") && Cast<UWarBuilding>(Test.Of(2)[0])->IsFinished());
	TestTrue(TEXT("with their research"), Test.Match->Side(1)->Known.Contains(TEXT("siegecraft")));
	TestEqual(TEXT("which cost 600"), Test.Arena.Standing(1).Cost, 600.f);
	TestEqual(TEXT("as the Tower"), Test.Arena.Standing(2).Cost, 600.f);

	Test.Arena.SetUp(Plain);
	TestTrue(TEXT("another battle clears the map"), Test.Of(1).Num() == 8 && Test.Of(2).Num() == 7 && Test.Match->Bodies().Num() == 15);
	TestTrue(TEXT("and forgets the research"), Test.Match->Side(1)->Known.IsEmpty());
	Test.Run(5.f);
	TestTrue(TEXT("nobody fights before the word"), Test.Arena.Standing(1).Share() == 1.f && Test.Arena.Standing(2).Share() == 1.f && !Test.Arena.IsOver());
	Test.Arena.Fight();
	TestTrue(TEXT("then to the end"), Test.Until([&] { return Test.Arena.IsOver(); }, 130.f) > 0.f);
	const int32 Winner = Test.Arena.Winner();
	if (TestTrue(TEXT("one side wins"), Winner == 1 || Winner == 2))
	{
		TestTrue(TEXT("with somebody left"), Test.Arena.Standing(Winner).Left > 0 && Test.Arena.Standing(3 - Winner).Left == 0);
		TestTrue(TEXT("whose worth is a part of what it was"), Test.Arena.Standing(Winner).Share() > 0.f && Test.Arena.Standing(Winner).Share() < 1.f);
		TestEqual(TEXT("it is counted"), Test.Arena.Count(Plain, Winner), 1);
	}
	const float Took = Test.Arena.Took();
	Test.Run(3.f);
	TestEqual(TEXT("the clock stands"), Test.Arena.Took(), Took);

	// Time runs out when nobody goes.
	Test.Arena.SetUp(Siege);
	Test.Arena.Fight(2);
	Test.Run(UWarArena::Battles()[Siege].Seconds + 1.f);
	TestTrue(TEXT("without a winner in the end"), Test.Arena.IsOver() && Test.Arena.Winner() == 0 && Test.Arena.Count(Siege, 0) == 1);
	return true;
}

/**
 * Measures the balance: every battle some times with other dice, a line for each
 * in the log. unreal/scripts/measure_battles.sh makes a table of it.
 * -WarBattle=<id> takes one battle, -WarRuns=<n> sets how often, -WarFirst=<n> the first dice.
 */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWarBalanceTest, "Warlords.Balance.Battles", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FWarBalanceTest::RunTest(const FString&)
{
	int32 Runs = 1, First = 1;
	FString Only;
	FParse::Value(FCommandLine::Get(), TEXT("WarRuns="), Runs);
	FParse::Value(FCommandLine::Get(), TEXT("WarFirst="), First);
	FParse::Value(FCommandLine::Get(), TEXT("WarBattle="), Only);
	int32 Done = 0;
	for (int32 Index = 0; Index < UWarArena::Battles().Num(); ++Index)
	{
		const FWarBattle& Battle = UWarArena::Battles()[Index];
		if (!Only.IsEmpty() && Battle.Id != FName(*Only))
		{
			continue;
		}
		for (int32 Run = 0; Run < Runs; ++Run)
		{
			FArenaWorld Test;
			Test.Match->Dice.Initialize(First + Run);
			Test.Arena.SetUp(Index);
			Test.Arena.Fight();
			Test.Until([&] { return Test.Arena.IsOver(); }, Battle.Seconds + 5.f);
			TestTrue(Battle.Id.ToString() + TEXT(" ends"), Test.Arena.IsOver());
			const FWarStanding One = Test.Arena.Standing(1), Two = Test.Arena.Standing(2);
			UE_LOG(LogWar, Display, TEXT("BATTLE\t%s\t%s\t%d\t%.1f\t%.3f\t%.3f\t%.0f\t%.0f"), *Battle.Id.ToString(), *Battle.Name, Test.Arena.Winner(), Test.Arena.Took(), One.Share(), Two.Share(), One.Cost, Two.Cost);
			++Done;
		}
	}
	return TestTrue(TEXT("a battle was fought"), Done > 0);
}

#endif
