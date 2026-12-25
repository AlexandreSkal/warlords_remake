#include "Game/Buildings/WarBuildings.h"
#include "Game/Economy/WarTrade.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/Hud/WarHudTest.h"

#if WITH_DEV_AUTOMATION_TESTS

// Numbers: WBC2 (reverse-engineering/notes/gameplay.md, program 0x566d20) and T248, 45.

namespace
{
	struct FTradeWorld : FWarHudWorld
	{
		UWarBuilding* Post = Building(TEXT("trading-post"), 1, 0.f, 0.f);
		AWarSide& Side = *Match->Side(1);

		FString Trade(UWarBody* Subject, const TCHAR* From, const TCHAR* For, int32 Amount, int32 By = 1)
		{
			FWarCommand Command;
			Command.Verb = TEXT("trade");
			Command.Subject = Subject;
			Command.What = From;
			Command.For = For;
			Command.Number = Amount;
			return Match->Command(By, Command);
		}
	};
}

WAR_TEST(FWarTradeRuleTest, "Economy.Trade.Rule")
bool FWarTradeRuleTest::RunTest(const FString&)
{
	FTradeWorld Test;
	Test.Side.Stock = {0, 0, 300, 0};
	TestEqual(TEXT("100 crystal can be traded"), Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 100), FString());
	TestTrue(TEXT("for 50 gold"), Test.Side.Stock == FWarCost{50, 0, 200, 0});
	Test.Trade(Test.Post, TEXT("crystal"), TEXT("stone"), 51);
	TestTrue(TEXT("51 for 25 stone, and the odd one stays"), Test.Side.Stock == FWarCost{50, 0, 150, 25});
	Test.Trade(Test.Post, TEXT("crystal"), TEXT("metal"), 500);
	TestTrue(TEXT("no more than there is"), Test.Side.Stock == FWarCost{50, 75, 0, 25});

	Test.Side.Stock = {980, 1200, 500, 1}; // the limit is 1000
	TestEqual(TEXT("with room for 20"), Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 200), FString());
	TestTrue(TEXT("only 40 are taken, nothing is lost"), Test.Side.Stock == FWarCost{1000, 1200, 460, 1});
	const auto Refused = [&](const TCHAR* What, UWarBody* Subject, const TCHAR* From, const TCHAR* For, int32 Amount, const TCHAR* Why, int32 By = 1)
	{
		const FWarCost Before = Test.Side.Stock;
		TestEqual(What, Test.Trade(Subject, From, For, Amount, By), FString(Why));
		TestTrue(TEXT("and nothing changes"), Test.Side.Stock == Before);
	};
	Refused(TEXT("no room at the limit"), Test.Post, TEXT("crystal"), TEXT("gold"), 100, TEXT("No room for more gold"));
	Refused(TEXT("nor above it"), Test.Post, TEXT("crystal"), TEXT("metal"), 100, TEXT("No room for more metal"));
	Refused(TEXT("one stone brings nothing"), Test.Post, TEXT("stone"), TEXT("crystal"), 100, TEXT("Too little stone to trade"));
	Refused(TEXT("not for itself"), Test.Post, TEXT("crystal"), TEXT("crystal"), 100, TEXT("Choose two different resources"));
	Refused(TEXT("not backwards"), Test.Post, TEXT("crystal"), TEXT("stone"), -100, TEXT("Choose an amount"));
	Refused(TEXT("no wood"), Test.Post, TEXT("wood"), TEXT("stone"), 100, TEXT("There is no such resource"));
	Refused(TEXT("not in the one of another"), Test.Post, TEXT("crystal"), TEXT("stone"), 100, TEXT("Not your building"), 2);
	Refused(TEXT("nor without one"), nullptr, TEXT("crystal"), TEXT("stone"), 100, TEXT("Not your building"));
	Refused(TEXT("not in an Armory"), Test.Building(TEXT("armory"), 1, 4000.f, 0.f), TEXT("crystal"), TEXT("stone"), 100, TEXT("Nothing is traded here"));
	Refused(TEXT("not in a site"), Test.Building(TEXT("trading-post"), 1, 8000.f, 0.f, 0.5f), TEXT("crystal"), TEXT("stone"), 100, TEXT("It is not finished"));
	return true;
}

WAR_TEST(FWarTradeRaceTest, "Economy.Trade.Race")
bool FWarTradeRaceTest::RunTest(const FString&)
{
	FTradeWorld Test;
	const UWarBuildings& Works = *Test.World->GetSubsystem<UWarBuildings>();
	const auto Offered = [&] { return WarHud::Products(*Test.Match, *Test.Post).ContainsByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("trade"); }); };
	Test.Building(TEXT("citadel"), 1, 4000.f, 0.f)->Level = 2;
	Test.Side.StockLimit = 1500;
	Test.Side.Stock = {600, 600, 600, 600};
	TestEqual(TEXT("Dwarves need no research"), Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 100), FString());
	TestFalse(TEXT("so it is not offered to them"), Offered());
	TestEqual(TEXT("nor taken from them for 500 of everything"), Works.WhyNotResearch(*Test.Post, TEXT("trade")), FString(TEXT("Your people trade here without it")));

	Test.Side.Race = TEXT("undead"); // one that has taken the building
	TestEqual(TEXT("others do need it"), Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 100), FString(TEXT("Needs the Trade research")));
	TestTrue(TEXT("and get it offered"), Offered());
	TestEqual(TEXT("and can research it"), Works.WhyNotResearch(*Test.Post, TEXT("trade")), FString());
	Test.Side.Known.Add(TEXT("trade"));
	TestEqual(TEXT("then they trade too"), Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 100), FString());
	return true;
}

WAR_TEST(FWarTradeAbilityTest, "Economy.Trade.Ability")
bool FWarTradeAbilityTest::RunTest(const FString&)
{
	FTradeWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 3000.f, 0.f);
	Test.Side.Stock = {0, 0, 500, 0};
	Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 100);
	TestEqual(TEXT("a hero without the ability changes nothing"), Test.Side.Stock.Gold, 50);
	Test.World->GetSubsystem<UWarTrade>()->HasAbility = [&](const UWarUnit& Unit) { return &Unit == Hero; };
	Test.Trade(Test.Post, TEXT("crystal"), TEXT("stone"), 100);
	TestEqual(TEXT("with Trading 66%"), Test.Side.Stock.Stone, 66);
	Test.Side.Stock = {980, 0, 500, 0};
	Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 200);
	TestTrue(TEXT("20 gold cost 31 crystal, the least that brings them"), Test.Side.Stock == FWarCost{1000, 0, 469, 0});
	Hero->Hurt(100000.f, nullptr);
	Test.Side.Stock = {0, 0, 500, 0};
	Test.Trade(Test.Post, TEXT("crystal"), TEXT("gold"), 100);
	TestEqual(TEXT("not when he is dead"), Test.Side.Stock.Gold, 50);
	return true;
}

#endif
