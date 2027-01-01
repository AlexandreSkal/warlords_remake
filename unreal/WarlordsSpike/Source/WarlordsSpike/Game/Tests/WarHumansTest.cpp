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
#include "Game/Weather/WarWeather.h"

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
	TestTrue(TEXT("both researches of magic are sold"), FWarBuildingPlan::Of(TEXT("library")).Research(TEXT("spell-research")) && FWarBuildingPlan::Of(TEXT("library")).Research(TEXT("arcane-research")));

	const UWarTrade& Trade = *Test.World->GetSubsystem<UWarTrade>();
	const UWarBuilding& Market = *Test.Building(TEXT("market"), 1, 9000.f, 0.f);
	TestEqual(TEXT("Humans learn to trade first"), Trade.WhyNot(Market), FString(TEXT("Needs the Trade research")));
	TestFalse(TEXT("so it is offered"), UWarTrade::IsNeedless(TEXT("market"), Humans, TEXT("trade")));
	Test.Side.Known.Add(TEXT("trade"));
	TestEqual(TEXT("then they do"), Trade.WhyNot(Market), FString());
	return true;
}

/** The researches of the Cathedral and the last one of the Archery Range (T647). Numbers: content/mechanics-map/combat.json. */
WAR_TEST(FWarHumansFaithTest, "Humans.Faith")
bool FWarHumansFaithTest::RunTest(const FString&)
{
	FHumanWorld Test;
	const UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	const auto Blow = [&](FName By, FName Against)
	{
		return WarRules::BlowDamage(Combat.Fighter(*Test.Unit(By, 1, 0.f, 0.f)), Combat.Fighter(*Test.Unit(Against, 2, 0.f, 9000.f)), EWarBlow::Good);
	};
	const auto House = [&](FName By)
	{
		return WarRules::BlowDamage(Combat.Fighter(*Test.Unit(By, 1, 0.f, 0.f)), WarRules::OnPaper(*FWarCatalog::Get().Building(TEXT("citadel")), true), EWarBlow::Good);
	};
	Test.Unit(TEXT("dwarf-infantry"), 2, 0.f, 9000.f);
	const int32 Knight = Blow(TEXT("knight"), TEXT("dwarf-infantry")), Lord = Blow(TEXT("knight-lord"), TEXT("dwarf-infantry")), Pike = Blow(TEXT("pikeman"), TEXT("dwarf-infantry"));
	const int32 Bones = Blow(TEXT("knight"), TEXT("skeleton")), Wall = House(TEXT("knight"));
	Test.Side.Known = {TEXT("paladin")};
	TestTrue(TEXT("Paladin: Knights do double damage"), FMath::Abs(Blow(TEXT("knight"), TEXT("dwarf-infantry")) - 2 * Knight) <= 1 && FMath::Abs(Blow(TEXT("knight-lord"), TEXT("dwarf-infantry")) - 2 * Lord) <= 1);
	TestTrue(TEXT("to the Undead too"), FMath::Abs(Blow(TEXT("knight"), TEXT("skeleton")) - 2 * Bones) <= 1);
	TestEqual(TEXT("not to buildings"), House(TEXT("knight")), Wall);
	TestEqual(TEXT("and nobody else does"), Blow(TEXT("pikeman"), TEXT("dwarf-infantry")), Pike);
	Test.Side.Known.Add(TEXT("grand-paladin"));
	TestTrue(TEXT("Grand Paladin: three times to the Undead, not six"), FMath::Abs(Blow(TEXT("knight"), TEXT("skeleton")) - 3 * Bones) <= 2);
	Test.Side.Known.Reset();
	const int32 Shade = Blow(TEXT("knight"), TEXT("shadow")), Wings = Blow(TEXT("knight"), TEXT("harpy"));
	Test.Side.Known = {TEXT("paladin"), TEXT("grand-paladin")};
	TestTrue(TEXT("a Shadow counts as Undead"), FMath::Abs(Blow(TEXT("knight"), TEXT("shadow")) - 3 * Shade) <= 2);
	TestTrue(TEXT("a Harpy, whom the Undead train, does not"), FMath::Abs(Blow(TEXT("knight"), TEXT("harpy")) - 2 * Wings) <= 2);
	TestTrue(TEXT("still double to the rest"), FMath::Abs(Blow(TEXT("knight"), TEXT("dwarf-infantry")) - 2 * Knight) <= 1);

	const UWarEconomy& Economy = *Test.World->GetSubsystem<UWarEconomy>();
	UWarUnit* Hero = Test.Unit(TEXT("human-hero"), 1, 0.f, 3000.f);
	UWarBuilding* Palace = Test.Building(TEXT("palace"), 1, 20000.f, 0.f);
	const float ByHero = Economy.ConvertSeconds(*Hero), ByPalace = Economy.ConvertSeconds(*Palace);
	Test.Side.Known = {TEXT("holy-relic")};
	TestTrue(TEXT("Holy Relic: a quarter faster"), Economy.ConvertSeconds(*Hero) == FMath::FloorToFloat(ByHero * 0.75f) && Economy.ConvertSeconds(*Hero) < ByHero);
	TestEqual(TEXT("only for who walks: the Palace asks nobody (program 0x51a250)"), Economy.ConvertSeconds(*Palace), ByPalace);
	return true;
}

WAR_TEST(FWarHumansFireTest, "Humans.FlamingArrows")
bool FWarHumansFireTest::RunTest(const FString&)
{
	FHumanWorld Test;
	const UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	UWarUnit* Bow = Test.Unit(TEXT("squire"), 1, 0.f, 0.f);
	UWarUnit* Victim = Test.Unit(TEXT("dwarf-infantry"), 2, 600.f, 0.f);
	FWarFighter Target = Combat.Fighter(*Victim);
	const auto Shot = [&](int32 Piercing, int32 Fire)
	{
		Target.Armor[int32(EWarDamage::Piercing)] = Piercing;
		Target.Armor[int32(EWarDamage::Fire)] = Fire;
		return WarRules::ShotDamage(Combat.Fighter(*Bow), Target);
	};
	const int32 Plain = Shot(2, 2), Hard = Shot(6, 6);
	Test.Side.Known = {TEXT("flaming-arrows")};
	TestEqual(TEXT("5 more, less half the fire armor"), Shot(2, 2), Plain - 1 + 5);
	TestEqual(TEXT("rounded up"), Shot(6, 5), Hard - 3 + 5);
	TestTrue(TEXT("arrows alone do nothing to armor 9, fire does"), Shot(9, 2) > 0);
	TestEqual(TEXT("only who is immune to both feels nothing"), Shot(9, 9), 0);
	const FWarFighter Engine = Combat.Fighter(*Test.Unit(TEXT("ballista"), 1, 0.f, 9000.f));
	Target = Combat.Fighter(*Victim);
	const int32 Bolt = WarRules::ShotDamage(Engine, Target);
	Test.Side.Known.Reset();
	TestEqual(TEXT("a Ballista shoots as before"), Bolt, WarRules::ShotDamage(Combat.Fighter(*Test.Unit(TEXT("ballista"), 1, 0.f, 9000.f)), Target));

	// One hit sets it alight: 2 hits a second for 15 seconds, whoever stands by.
	for (const bool bLearned : {false, true})
	{
		FHumanWorld Fight;
		UWarUnit* Archer = Fight.Unit(TEXT("squire"), 1, 0.f, 0.f);
		UWarUnit* Struck = Fight.Unit(TEXT("dwarf-infantry"), 2, 600.f, 0.f);
		Struck->MaxHits = Struck->Hits = 1000.f;
		Fight.Side.Known = bLearned ? TArray<FName>{TEXT("flaming-arrows")} : TArray<FName>{};
		FWarOrder Order;
		Order.Kind = EWarOrder::Attack;
		Order.Target = Struck;
		Fight.Match->Order(1, {Archer}, Order, false);
		TestTrue(TEXT("an arrow hits"), Fight.Until([&] { return Struck->Hits < 1000.f; }, 60.f) >= 0.f);
		Archer->Hurt(100000.f, nullptr);
		Fight.Run(1.f); // what is still in the air
		const float Now = Struck->Hits;
		Fight.Run(4.f);
		TestTrue(bLearned ? TEXT("it burns, 2 hits a second") : TEXT("a plain arrow does not burn"), bLearned ? FMath::Abs(Now - Struck->Hits - 8.f) <= 2.5f : Struck->Hits >= Now);
		Fight.Run(12.f);
		const float Out = Struck->Hits;
		Fight.Run(4.f);
		TestTrue(TEXT("and goes out"), Struck->Hits >= Out);
	}

	// Nobody dies inside a building, nor of that fire once he is out again.
	FHumanWorld House;
	UWarUnit* Archer = House.Unit(TEXT("squire"), 1, 0.f, 0.f);
	UWarUnit* Hidden = House.Unit(TEXT("dwarf-infantry"), 2, 600.f, 0.f);
	Hidden->MaxHits = Hidden->Hits = 1000.f;
	House.Side.Known = {TEXT("flaming-arrows")};
	FWarOrder Order;
	Order.Kind = EWarOrder::Attack;
	Order.Target = Hidden;
	House.Match->Order(1, {Archer}, Order, false);
	const UWarCombat& Fire = *House.World->GetSubsystem<UWarCombat>();
	TestTrue(TEXT("alight"), House.Until([&] { return Fire.Alight(*Hidden); }, 60.f) >= 0.f);
	Archer->Hurt(100000.f, nullptr);
	House.Run(1.f);
	Hidden->Enter(*House.Building(TEXT("tower"), 2, 3000.f, 0.f));
	Hidden->Hits = 2.f;
	House.Run(20.f);
	TestTrue(TEXT("the fire is out and he lives"), !Fire.Alight(*Hidden) && Hidden->IsAlive());
	Hidden->Leave(FVector(5000.f, 0.f, 0.f));
	Hidden->Hits = 2.f;
	House.Run(3.f);
	TestTrue(TEXT("outside too"), Hidden->IsAlive());
	return true;
}

/** What the Cathedral does itself once it knows how: Holy Word and Rites of Dawn, by command, key and button. */
WAR_TEST(FWarHumansPowersTest, "Humans.Powers")
bool FWarHumansPowersTest::RunTest(const FString&)
{
	const FName Word(TEXT("holy-word")), Dawn(TEXT("rites-of-dawn"));
	for (const int32 By : {0, 1, 2}) // a command, the key, the button
	{
		FHumanWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
		UWarBuilding* Church = Test.Building(TEXT("cathedral"), 1, 0.f, 0.f);
		Test.Player->Select({Church});
		const auto Ask = [&](FName What, FKey Key)
		{
			FWarCommand Command;
			Command.Verb = TEXT("power");
			Command.What = What;
			Command.Subject = Church;
			const int32 Had = Test.Side.Stock.Crystal;
			By == 0 ? (void)Test.Match->Command(1, Command) : By == 1 ? (void)Screen.PressKey(Key) : Screen.Press(What);
			return Had - Test.Side.Stock.Crystal;
		};
		UWarUnit* Orc = Test.Unit(TEXT("orc"), 2, 1000.f, 0.f);
		UWarUnit* Far = Test.Unit(TEXT("orc"), 2, 3200.f, 0.f);
		UWarUnit* Dwarf = Test.Unit(TEXT("dwarf-infantry"), 2, 0.f, 1000.f);
		UWarUnit* Own = Test.Unit(TEXT("orc"), 1, 0.f, -1000.f);
		for (UWarUnit* Each : {Orc, Far, Dwarf, Own}) { Each->MaxHits = Each->Hits = 1000.f; }
		TestEqual(TEXT("unknown, it costs nothing and does nothing"), Ask(Word, EKeys::L), 0);
		TestEqual(TEXT("nobody is struck"), Orc->Hits, 1000.f);
		Test.Side.Known = {Word, Dawn};
		TestEqual(TEXT("Holy Word costs 200 crystal"), Ask(Word, EKeys::L), 200);
		const int32 Takes = WarRules::Through(50, Test.World->GetSubsystem<UWarCombat>()->Fighter(*Orc).Armor[int32(EWarDamage::Magic)]);
		TestEqual(TEXT("lightning strikes an evil enemy, his armor counts"), Orc->Hits, 1000.f - Takes);
		TestTrue(TEXT("not one farther than 15 cells, one who is not evil, nor an own one"), Far->Hits == 1000.f && Dwarf->Hits == 1000.f && Own->Hits == 1000.f);
		TestEqual(TEXT("and again at once"), Ask(Word, EKeys::L), 200);
		Orc->Hurt(100000.f, nullptr);
		TestEqual(TEXT("with nobody to strike it is refused"), Ask(Word, EKeys::L), 0);

		TestEqual(TEXT("by day no Rites of Dawn"), Ask(Dawn, EKeys::N), 0);
		Test.Run(362.f);
		TestTrue(TEXT("night falls"), Weather.IsNight());
		Test.Side.Stock.Crystal = 30;
		TestEqual(TEXT("it wants 40 crystal"), Ask(Dawn, EKeys::N), 0);
		Test.Side.Stock.Crystal = 100;
		TestEqual(TEXT("which it takes"), Ask(Dawn, EKeys::N), 40);
		TestFalse(TEXT("and it is day"), Weather.IsNight());
		TestEqual(TEXT("once it is day it is refused again"), Ask(Dawn, EKeys::N), 0);
		Weather.SetSky(EWarSky::Storm);
		Weather.SetSky(EWarSky::Turns);
		TestEqual(TEXT("but not in the rain"), Ask(Dawn, EKeys::N), 40);
		TestTrue(TEXT("which it ends"), Weather.Rain() == EWarRain::None && !Weather.IsNight());
		Weather.SetSky(EWarSky::Fine);
		Test.Run(355.f);
		TestFalse(TEXT("a whole one"), Weather.IsNight());
		Test.Run(8.f);
		TestTrue(TEXT("then night comes again"), Weather.IsNight());
	}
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
