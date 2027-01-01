#include "Game/Computer/WarComputerLevel.h"

#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	const TCHAR* Levels[] = {TEXT("squire"), TEXT("knight"), TEXT("lord"), TEXT("prince"), TEXT("warlord"), TEXT("emperor")};
}

WAR_TEST(FWarComputerLevelTest, "Computer.Level.Values")
bool FWarComputerLevelTest::RunTest(const FString&)
{
	if (!TestEqual(TEXT("six levels"), FWarComputerLevel::All().Num(), 6))
	{
		return false;
	}
	// Of WBC2: percent of the price, points of the army limit (2, 4, 6, 8, 10 and 12 there; ours are half more), seconds of a research of 100, Combat of a tower (0x520520).
	struct FRow { int32 Price, Army, Research, Combat; };
	const FRow Rows[] = {{150, 3, 100, -2}, {100, 6, 100, 0}, {83, 9, 100, 1}, {83, 12, 90, 2}, {78, 15, 80, 3}, {78, 18, 70, 5}};

	FWarHudWorld Test;
	AWarSide& Side = *Test.Match->Side(2);
	Side.bComputer = true;
	Side.Stock = {900, 900, 900, 900};
	Side.StockLimit = 10000;
	UWarBuildings& Works = *Test.World->GetSubsystem<UWarBuildings>();
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	const UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 2, 0.f, 3000.f);
	const UWarBuilding* Tower = Test.Building(TEXT("tower"), 2, 0.f, 0.f);
	UWarBuilding* Foundry = Test.Building(TEXT("foundry"), 2, 3000.f, 0.f);
	Test.Building(TEXT("citadel"), 2, -3000.f, 0.f)->Level = 5;
	const UWarUnit* Caster = Test.Unit(TEXT("runelord"), 2, 0.f, -3000.f);
	const FWarOffer* Offer = Foundry->Plan().Research(TEXT("weaponsmith-1"));
	if (!TestTrue(TEXT("there is a hero, a tower and a research"), Hero && Tower && Offer))
	{
		return false;
	}
	Test.Run(0.5f);
	const int32 PlainArmy = Side.ArmyLimit, PlainDamage = Combat.Fighter(*Tower).Damage, PlainCombat = Combat.Fighter(*Tower).Combat;
	TestTrue(TEXT("a tower strikes"), PlainDamage > 0);
	const FWarCost Hundred = {100, 100, 100, 100};
	TestEqual(TEXT("without a level it pays by its hero"), Works.Price(2, Hundred).Gold, 100);

	for (int32 Index = 0; Index < 6; ++Index)
	{
		Side.Level = Levels[Index];
		const FRow& Row = Rows[Index];
		const auto Say = [&](const TCHAR* What) { return FString::Printf(TEXT("%s: %s"), Levels[Index], What); };
		const float Before = Combat.Mana(*Caster);
		Test.Run(4.f);
		TestEqual(Say(TEXT("mana in 4 s")), Combat.Mana(*Caster) - Before, 4.f / (2.f - FWarComputerLevel::Of(&Side).ManaSeconds), 0.06f);
		TestEqual(Say(TEXT("price")), Works.Price(2, Hundred).Gold, Row.Price);
		TestEqual(Say(TEXT("army limit")), Side.ArmyLimit, PlainArmy + Row.Army);
		TestEqual(Say(TEXT("tower")), Combat.Fighter(*Tower).Combat, PlainCombat + Row.Combat);
		TestEqual(Say(TEXT("its damage stays")), Combat.Fighter(*Tower).Damage, PlainDamage);
		FWarCommand Command;
		Command.Verb = TEXT("research");
		Command.What = Offer->Id;
		Command.Subject = Foundry;
		TestEqual(Say(TEXT("may research")), Test.Match->Command(2, Command), FString());
		if (Foundry->Queue.Num() == 1)
		{
			TestEqual(Say(TEXT("research")), Foundry->Queue[0].Seconds, Offer->Seconds * Row.Research / 100.f, 0.01f);
		}
		Foundry->Queue.Reset();
		Side.Stock = {900, 900, 900, 900};
	}
	TestTrue(TEXT("mana comes faster from Lord up"), FWarComputerLevel::All()[2].ManaSeconds > 0.f && FWarComputerLevel::All()[5].ManaSeconds == 0.6f);
	Side.bComputer = false;
	TestEqual(TEXT("a player has none of it"), Works.Price(2, Hundred).Gold, 100);
	return true;
}

WAR_TEST(FWarComputerLevelStartTest, "Computer.Level.Start")
bool FWarComputerLevelStartTest::RunTest(const FString&)
{
	// Against a hero of level 20: a third for the Squire, two thirds for the Knight.
	struct FRow { const TCHAR* Level; int32 Least, Most, Experience; };
	for (const FRow& Row : {FRow{TEXT("squire"), 6, 7, 1}, {TEXT("knight"), 12, 14, 1}, {TEXT("lord"), 18, 22, 2}, {TEXT("emperor"), 18, 22, 5}, {TEXT(""), 18, 22, 1}})
	{
		for (int32 Seed = 1; Seed < 6; ++Seed)
		{
			FWarTestWorld Test;
			Test.Match->Dice.Initialize(Seed);
			UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
			Heroes.Open(1, TEXT("dwarf-hero"), FString());
			Heroes.Learn(1800);
			AWarGameMode::Found(*Test.Match, 1, FVector(-3000.f, 0.f, 0.f), false, Heroes.Own());
			AWarGameMode::Found(*Test.Match, 2, FVector(3000.f, 0.f, 0.f), true, nullptr, FName(Row.Level));
			const int32 His = Test.Match->Hero(2)->Learned().Level;
			TestTrue(FString::Printf(TEXT("a '%s' has a hero of level %d to %d: %d"), Row.Level, Row.Least, Row.Most, His), His >= Row.Least && His <= Row.Most);
			if (Seed > 1)
			{
				continue;
			}
			Test.World->GetSubsystem<UWarVictory>()->Watch();
			const int32 Had = Heroes.Own()->Experience;
			Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(2));
			Test.Run(0.5f);
			// 8 for the win and 1 for the side; Training adds a part, so compare with what a player's rules give.
			const int32 Training = FWarCatalog::Get().Table(TEXT("training"), TEXT("training"))->At(double(Heroes.Own()->Grown(*FWarCatalog::Get().Unit(TEXT("dwarf-hero"))).Skill(EWarSkill::Training)));
			const int32 Points = 9 + Row.Experience;
			TestEqual(FString::Printf(TEXT("experience for a '%s'"), Row.Level), Heroes.Own()->Experience - Had, Points + Points * Training / 100);
		}
	}
	return true;
}

WAR_TEST(FWarLevelChoiceTest, "Computer.Level.Choice")
bool FWarLevelChoiceTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarLevelChoice& Choice = *Test.World->GetSubsystem<UWarLevelChoice>();
	TestFalse(TEXT("nothing is asked by itself"), Choice.IsAsking());
	TArray<FName> Got;
	Choice.Ask(false, [&](FName Level) { Got.Add(Level); });
	TestTrue(TEXT("it asks"), Choice.IsAsking() && Got.IsEmpty());
	TestEqual(TEXT("a Knight is offered"), Choice.Last(), FName(TEXT("knight")));
	Choice.Answer(TEXT("king"));
	TestTrue(TEXT("there is no king"), Choice.IsAsking() && Got.IsEmpty());
	Choice.Answer(TEXT("prince"));
	TestTrue(TEXT("a Prince it is"), !Choice.IsAsking() && Got.Num() == 1 && Got[0] == TEXT("prince"));
	Choice.Answer(TEXT("squire"));
	TestEqual(TEXT("one answer is enough"), Got.Num(), 1);
	return true;
}

#endif
