#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Economy/WarTrade.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarGameMode.h"
#include "Game/WarPlayerController.h"

#if WITH_DEV_AUTOMATION_TESTS

// The second race (T607). Numbers: content/balance/buildings/humans.json.

namespace
{
	const FName Humans(TEXT("humans"));

	struct FHumanWorld : FWarHudWorld
	{
		AWarSide& Side;
		UWarBuildings& Works;
		AWarPlayerController* Player;
		AWarScreen* Screen;
		TArray<FWarCommand> Asked;

		explicit FHumanWorld(bool bWriteDown = false) : Side(*Match->Side(1)), Works(*World->GetSubsystem<UWarBuildings>())
		{
			Side.Race = Humans;
			Side.StockLimit = 5000;
			Side.Stock = {5000, 5000, 5000, 5000};
			Side.ArmyLimit = 50;
			Player = World->SpawnActor<AWarPlayerController>();
			Player->Possess(World->SpawnActor<AWarCameraPawn>());
			FActorSpawnParameters How;
			How.Owner = Player;
			Screen = World->SpawnActor<AWarScreen>(How);
			if (bWriteDown)
			{
				for (const TCHAR* Verb : {TEXT("place"), TEXT("train"), TEXT("research"), TEXT("upgrade"), TEXT("wall")})
				{
					Match->TeachCommand(Verb, [this](AWarSide&, const FWarCommand& Command) { Asked.Add(Command); return FString(); });
				}
			}
		}

		bool Last(FName Verb, FName What) const { return !Asked.IsEmpty() && Asked.Last().Verb == Verb && Asked.Last().What == What; }

		static TArray<const FWarBuildingType*> All()
		{
			TArray<const FWarBuildingType*> Made;
			for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
			{
				if (Each.Value.Race == Humans) { Made.Add(&Each.Value); }
			}
			return Made;
		}
	};
}

WAR_TEST(FWarHumansRulesTest, "Humans.Rules")
bool FWarHumansRulesTest::RunTest(const FString&)
{
	const FWarBuildingPlan& Palace = FWarBuildingPlan::Of(TEXT("palace"));
	if (!TestEqual(TEXT("the Palace has five levels"), Palace.Levels.Num(), 5) || !TestEqual(TEXT("nine buildings, the Eyrie, a tower and four walls"), FHumanWorld::All().Num(), 14))
	{
		return false;
	}
	TestTrue(TEXT("it is a base of 9 x 8 cells"), Palace.bBase && Palace.Size == FIntPoint(8, 9));
	FHumanWorld Test;
	TestEqual(TEXT("without one it is named"), Test.Works.WhyNotBuild(1, TEXT("barracks")), FString(TEXT("Needs a Palace")));
	TestEqual(TEXT("a Citadel is of others"), Test.Works.WhyNotBuild(1, TEXT("citadel")), FString(TEXT("Your race does not build this")));
	UWarBuilding* Base = Test.Works.SpawnBuilding(TEXT("palace"), 1, FVector::ZeroVector, 0, true);
	Test.Run(War::StepSeconds);
	TestEqual(TEXT("with one it goes"), Test.Works.WhyNotBuild(1, TEXT("barracks")), FString());
	TestEqual(TEXT("the Stable needs more of it"), Test.Works.WhyNotBuild(1, TEXT("stable")), FString(TEXT("Needs a level 2 Palace")));
	const UWarEconomy& Economy = *Test.World->GetSubsystem<UWarEconomy>();
	const int32 First = Economy.StockLimit(1);
	Base->Level = 2;
	TestEqual(TEXT("a higher Palace holds 500 more"), Economy.StockLimit(1), First + 500);
	TestTrue(TEXT("and it converts mines"), Economy.CanConvert(*Base));

	TestTrue(TEXT("a Barracks keeps a side in the match"), Test.World->GetSubsystem<UWarVictory>()->IsSignificant(*Test.Building(TEXT("barracks"), 1, 9000.f, 0.f)));
	TestFalse(TEXT("a Market does not"), Test.World->GetSubsystem<UWarVictory>()->IsSignificant(*Test.Building(TEXT("market"), 1, 12000.f, 0.f)));
	return true;
}

WAR_TEST(FWarHumansMakeTest, "Humans.Make")
bool FWarHumansMakeTest::RunTest(const FString&)
{
	// Every building and what it makes, with all rules off and nothing else on the map.
	for (const FWarBuildingType* Each : FHumanWorld::All())
	{
		FHumanWorld Test;
		UWarStartMenu::Apply(TEXT("?Free=1?Instant=1?Unlocked=1?NoLimit=1"), Test.Side);
		const FString Name = Each->Id.ToString();
		TestEqual(Name + TEXT(" may be built"), Test.Works.WhyNotBuild(1, Each->Id), FString());
		UWarBuilding* Made = Test.Works.SpawnBuilding(Each->Id, 1, FVector::ZeroVector, 0, true);
		Test.Run(War::StepSeconds);
		const auto Do = [&](FName Verb, FName What)
		{
			FWarCommand Command;
			Command.Verb = Verb;
			Command.What = What;
			Command.Subject = Made;
			TestEqual(Name + TEXT(": ") + Verb.ToString() + TEXT(" ") + What.ToString(), Test.Match->Command(1, Command), FString());
			Test.Run(0.2f);
		};
		const auto Count = [&](FName Type) { return Test.Match->Bodies().FilterByPredicate([&](const UWarBody* Body) { return Body->Type == Type; }).Num(); };
		for (const FWarOffer& Offer : Made->Plan().Trains)
		{
			Do(TEXT("train"), Offer.Id);
			TestEqual(Offer.Id.ToString() + TEXT(" is there"), Count(Offer.Id), 1);
		}
		for (const FWarOffer& Offer : Made->Plan().Researches)
		{
			Do(TEXT("research"), Offer.Id);
			TestTrue(Offer.Id.ToString() + TEXT(" is known"), Test.Side.Known.Contains(Offer.Id));
		}
		for (int32 Level = 2; Level <= Made->Plan().Levels.Num(); ++Level)
		{
			Do(TEXT("upgrade"), NAME_None);
			TestEqual(Name + TEXT(" is raised"), Made->Level, Level);
		}
	}
	return true;
}

WAR_TEST(FWarHumansResearchTest, "Humans.Research")
bool FWarHumansResearchTest::RunTest(const FString&)
{
	FHumanWorld Test;
	const UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	const auto Now = [&](FName Type) { return Combat.Fighter(*Test.Unit(Type, 1, 0.f, 0.f)); };
	const FWarFighter Pike = Now(TEXT("pikeman")), Bow = Now(TEXT("squire")), Horse = Now(TEXT("mercenary")), Knight = Now(TEXT("knight")), Lord = Now(TEXT("knight-lord"));
	Test.Side.Known = {TEXT("palace-guard")};
	TestEqual(TEXT("Palace Guard: Pikemen +4 combat"), Now(TEXT("pikeman")).Combat, Pike.Combat + 4);
	TestEqual(TEXT("nobody else"), Now(TEXT("squire")).Combat, Bow.Combat);
	Test.Side.Known.Append({TEXT("royal-guard"), TEXT("fletcher"), TEXT("bowyer"), TEXT("warhorse"), TEXT("knightly-order")});
	TestEqual(TEXT("Royal Guard: +9 in all"), Now(TEXT("pikeman")).Combat, Pike.Combat + 9);
	TestTrue(TEXT("Fletcher and Bowyer: arrows +5, 2 farther"), Now(TEXT("squire")).Damage == Bow.Damage + 5 && Now(TEXT("squire")).Range == Bow.Range + 2);
	TestEqual(TEXT("Warhorse: a rider +2"), Now(TEXT("mercenary")).Combat, Horse.Combat + 2);
	TestTrue(TEXT("Knightly Order: Knights +2 more"), Now(TEXT("knight")).Combat == Knight.Combat + 4 && Now(TEXT("knight-lord")).Combat == Lord.Combat + 4);
	TestEqual(TEXT("and 2 faster"), Test.Works.Learned(1, TEXT("speed"), Test.Unit(TEXT("knight"), 1, 0.f, 0.f)), 2.0);
	TestNull(TEXT("what has no effect yet is not sold"), FWarBuildingPlan::Of(TEXT("cathedral")).Research(TEXT("holy-word")));

	const UWarTrade& Trade = *Test.World->GetSubsystem<UWarTrade>();
	const UWarBuilding& Market = *Test.Building(TEXT("market"), 1, 9000.f, 0.f);
	TestEqual(TEXT("Humans learn to trade first"), Trade.WhyNot(Market), FString(TEXT("Needs the Trade research")));
	TestFalse(TEXT("so it is offered"), UWarTrade::IsNeedless(TEXT("market"), Humans, TEXT("trade")));
	Test.Side.Known.Add(TEXT("trade"));
	TestEqual(TEXT("then they do"), Trade.WhyNot(Market), FString());
	return true;
}

WAR_TEST(FWarHumansStartTest, "Humans.Start")
bool FWarHumansStartTest::RunTest(const FString&)
{
	FHumanWorld Test;
	AWarGameMode::Found(*Test.Match, 3, FVector(20000.f, 0.f, 0.f), false, nullptr, NAME_None, Humans);
	const auto Has = [&](int32 Side, FName Type) { return Test.Match->Bodies().ContainsByPredicate([&](const UWarBody* Each) { return Each->GetSide() == Side && Each->Type == Type; }); };
	TestTrue(TEXT("they begin with their Hero and a Peasant"), Test.Match->Side(3)->Race == Humans && Has(3, TEXT("human-hero")) && Has(3, TEXT("peasant")));
	TestFalse(TEXT("and no Smith"), Has(3, TEXT("dwarven-smith")));
	AWarGameMode::PlaceTowers(*Test.Match, 3, FVector(20000.f, 0.f, 0.f));
	TestTrue(TEXT("their towers are their own"), Has(3, TEXT("human-tower")) && !Has(3, TEXT("tower")));
	AWarGameMode::Found(*Test.Match, 4, FVector(-20000.f, 0.f, 0.f), false);
	TestTrue(TEXT("without a word it is the Dwarves"), Has(4, TEXT("dwarf-hero")) && Has(4, TEXT("dwarven-smith")));
	AWarGameMode::Found(*Test.Match, 5, FVector(-30000.f, 0.f, 0.f), true, nullptr, NAME_None, Humans);
	TestTrue(TEXT("a computer plays only a race it knows"), Test.Match->Side(5)->Race == TEXT("dwarves"));

	FWarLayout Layout;
	Layout.Race = Humans;
	TestTrue(TEXT("a layout names the race, and keeps the saved hero out"), Layout.Options().Contains(TEXT("Race=humans")) && Layout.Options().Contains(TEXT("Hero=none")));
	return true;
}

/** The blow of each unit lands on the frame its clip shows it (content/mechanics/attack-rate.json). */
WAR_TEST(FWarHumansBlowsTest, "Humans.Blows")
bool FWarHumansBlowsTest::RunTest(const FString&)
{
	FHumanWorld Test;
	struct FBlow { const TCHAR* Unit; float Frame, Frames; };
	for (const FBlow& Each : {FBlow{TEXT("human-hero"), 15, 34}, {TEXT("titan-human"), 22, 42}, {TEXT("pegasus"), 17, 32}, {TEXT("mercenary"), 15, 36}, {TEXT("knight"), 15, 36},
		{TEXT("knight-lord"), 15, 36}, {TEXT("pikeman"), 18, 36}, {TEXT("squire"), 25, 42}, {TEXT("white-mage"), 21, 42}, {TEXT("red-mage"), 21, 42}, {TEXT("black-mage"), 21, 42}})
	{
		const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(Each.Unit, 1, 0.f, 0.f));
		TestTrue(FString(Each.Unit) + TEXT(" strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, (Each.Frame - 1.f) / (Each.Frames - 1.f), 0.001f));
	}
	const FWarFighter Titan = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("titan-human"), 1, 0.f, 0.f));
	TestTrue(TEXT("their Titan strikes with his sword"), !Titan.Arms->Missile);

	// His end: ten blasts around him, also for his own; one lands 1 cell and 4 cells away.
	UWarUnit* Dies = Test.Unit(TEXT("titan-human"), 1, 0.f, 9000.f);
	UWarUnit* Near = Test.Unit(TEXT("knight"), 1, 200.f, 8200.f);
	const float Before = Near->Hits;
	Dies->Hurt(100000.f, nullptr);
	Test.Run(1.f);
	TestEqual(TEXT("nothing before he bursts"), Near->Hits, Before);
	Test.Run(4.f);
	TestTrue(TEXT("then his blasts strike"), !Near->IsAlive() || Near->Hits < Before);
	return true;
}

/** Each building, unit, research and level by its key and by its button. */
WAR_TEST(FWarHumansScreenTest, "Humans.Screen")
bool FWarHumansScreenTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		const TCHAR* By = bKeys ? TEXT(" by its key") : TEXT(" by its button");
		FHumanWorld Test(true);
		AWarScreen& Screen = *Test.Screen;
		UWarUnit* Peasant = Test.Unit(TEXT("peasant"), 1, 0.f, 0.f);
		UWarBuilding* Base = Test.Building(TEXT("palace"), 1, 20000.f, 0.f);
		Base->Level = 5;
		int32 Built = 0;
		for (const TCHAR* Page : {TEXT("build"), TEXT("walls")})
		{
			Test.Player->Select({Peasant});
			const auto Open = [&]
			{
				if (Screen.Dialog() == EWarDialog::None) { bKeys ? (void)Screen.PressKey(FString(Page) == TEXT("build") ? EKeys::B : EKeys::W) : Screen.Press(Page); }
			};
			Open();
			const TArray<FWarButton> Cards = Screen.Cards();
			for (const FWarButton& Card : Cards)
			{
				Open();
				bKeys ? (void)Screen.PressKey(Card.Key) : Screen.Pick(Card.Id);
				TestTrue(Card.Name + TEXT(" is in hand") + By, Screen.Placing().Type == Card.Id);
				Test.Asked.Reset();
				if (!FWarBuildingPlan::Of(Card.Id).Wall.IsNone())
				{
					Test.Player->EndMode(); // drawn as a line: Hud.Screen.Walls
				}
				else
				{
					Screen.Click(nullptr, FVector(6000.f, 0.f, 0.f), false);
					TestTrue(Card.Name + TEXT(" is asked for") + By, Test.Last(TEXT("place"), Card.Id));
				}
				++Built;
			}
		}
		TestEqual(TEXT("all their buildings"), Built, FHumanWorld::All().Num());

		TArray<UWarBuilding*> Town = {Base};
		float Along = -20000.f;
		for (const FWarBuildingType* Each : FHumanWorld::All())
		{
			if (Each->Id != TEXT("palace"))
			{
				Town.Add(Test.Building(Each->Id, 1, Along, 8000.f));
				Along += 3000.f;
			}
		}
		for (UWarBuilding* House : Town)
		{
			const FWarBuildingPlan& Plan = House->Plan();
			if (Plan.Trains.IsEmpty() && Plan.Researches.IsEmpty() && Plan.Levels.Num() < 2)
			{
				continue;
			}
			for (const bool bTop : {false, true})
			{
				House->Level = bTop ? Plan.Levels.Num() : 1;
				Test.Side.Known.Reset();
				for (const FWarOffer& Offer : Plan.Researches)
				{
					Test.Side.Known.Append(bTop ? Offer.Requires.FilterByPredicate([&](FName Id) { return Plan.Research(Id) != nullptr; }) : TArray<FName>());
				}
				Base->Level = House == Base ? House->Level : 5;
				Test.Player->Select({House});
				bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
				const TArray<FWarButton> Cards = Screen.Cards();
				TestTrue(House->Type.ToString() + TEXT(" has a page"), Screen.Dialog() == EWarDialog::Produce && !Cards.IsEmpty());
				for (const FWarButton& Card : Cards)
				{
					if (!Card.Why.IsEmpty())
					{
						continue; // of a higher level, which comes too
					}
					Test.Asked.Reset();
					bKeys ? (void)Screen.PressKey(Card.Key) : Screen.Pick(Card.Id);
					const bool bLevel = Card.Id == TEXT("upgrade");
					const FName Verb = bLevel ? TEXT("upgrade") : Plan.Training(Card.Id) ? TEXT("train") : TEXT("research");
					TestTrue(Card.Name + TEXT(" of ") + House->Type.ToString() + By, Test.Last(Verb, bLevel ? FName() : Card.Id) && Test.Asked.Last().Subject == House);
				}
				if (bTop)
				{
					for (const FWarOffer& Offer : Plan.Trains)
					{
						TestTrue(Offer.Name + TEXT(" can be had"), Cards.ContainsByPredicate([&](const FWarButton& Card) { return Card.Id == Offer.Id && Card.Why.IsEmpty(); }));
					}
				}
				Screen.PressKey(EKeys::Escape);
			}
		}
	}
	return true;
}

#endif
