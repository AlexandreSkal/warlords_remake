#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarWallLook.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarBoulders.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/Sound/WarClash.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Vision/WarSight.h"
#include "Game/Voice/WarVoices.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarGameMode.h"
#include "Game/WarPlayerController.h"

#if WITH_DEV_AUTOMATION_TESTS

// The third race (T666). Numbers: content/balance/buildings/orcs.json, WBC2 notes in reverse-engineering/notes/combat.md.

namespace
{
	const FName Orcs(TEXT("orcs")), Poisoned(TEXT("poison")), Diseased(TEXT("disease"));

	struct FOrcWorld : FWarHudWorld
	{
		AWarSide& Side;
		UWarBuildings& Works;
		AWarPlayerController* Player;
		AWarScreen* Screen;
		TArray<FWarCommand> Asked;

		explicit FOrcWorld(bool bWriteDown = false) : Side(*Match->Side(1)), Works(*World->GetSubsystem<UWarBuildings>())
		{
			Side.Race = Orcs;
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
				for (const TCHAR* Verb : {TEXT("place"), TEXT("train"), TEXT("research"), TEXT("upgrade"), TEXT("wall"), TEXT("power")})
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
				if (Each.Value.Race == Orcs) { Made.Add(&Each.Value); }
			}
			return Made;
		}
	};

	/** Orcs of side 1 against anybody of side 2. */
	struct FOrcFight : FOrcWorld
	{
		UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();

		/** One that stands there and takes it. */
		UWarUnit* Dummy(FName Type, int32 Of, float X, float Y, float Hits = 100000.f)
		{
			UWarUnit* Made = Unit(Type, Of, X, Y);
			Made->Hits = Made->MaxHits = Hits;
			Match->Teach(EWarOrder::Garrison, [](UWarUnit&, FWarOrder&, float) { return EWarStep::Going; });
			FWarOrder Wait;
			Wait.Kind = EWarOrder::Garrison;
			Made->Give(Wait);
			return Made;
		}
		UWarUnit* Attack(FName Type, UWarBody& Target, float X = 0.f, float Y = 0.f)
		{
			UWarUnit* Made = Unit(Type, 1, X, Y);
			Made->Hits = Made->MaxHits = 100000.f;
			FWarOrder Fight;
			Fight.Kind = EWarOrder::Attack;
			Fight.Target = &Target;
			Match->Order(1, {Made}, Fight, false);
			return Made;
		}
		FString Command(FName Verb, FName What, UWarBuilding* Of, int32 Number = 0)
		{
			FWarCommand Asked;
			Asked.Verb = Verb;
			Asked.What = What;
			Asked.Subject = Of;
			Asked.Number = Number;
			return Match->Command(1, Asked);
		}
		void Say(UWarUnit& Who, FName Spell)
		{
			FWarOrder Cast;
			Cast.Kind = EWarOrder::Cast;
			Cast.What = Spell;
			Match->Order(Who.GetSide(), {&Who}, Cast, false);
			FWarOrder Wait;
			Wait.Kind = EWarOrder::Garrison;
			Who.Give(Wait, true);
		}
		int32 Count(FName Type) const { return Match->Bodies().FilterByPredicate([&](const UWarBody* Body) { return Body->Type == Type && Body->IsAlive(); }).Num(); }
	};
}

WAR_TEST(FWarOrcsRulesTest, "Orcs.Rules")
bool FWarOrcsRulesTest::RunTest(const FString&)
{
	const FWarBuildingPlan& Hold = FWarBuildingPlan::Of(TEXT("orchold"));
	if (!TestEqual(TEXT("the Orchold has five levels"), Hold.Levels.Num(), 5) || !TestEqual(TEXT("ten buildings and four walls"), FOrcWorld::All().Num(), 14))
	{
		return false;
	}
	TestTrue(TEXT("it is a base"), Hold.bBase);
	FOrcWorld Test;
	TestEqual(TEXT("without one it is named"), Test.Works.WhyNotBuild(1, TEXT("battleyard")).Left(8), FString(TEXT("Needs a ")));
	TestEqual(TEXT("a Palace is of others"), Test.Works.WhyNotBuild(1, TEXT("palace")), FString(TEXT("Your race does not build this")));
	UWarBuilding* Base = Test.Works.SpawnBuilding(TEXT("orchold"), 1, FVector::ZeroVector, 0, true);
	Base->Level = 5;
	Test.Run(War::StepSeconds);
	TestEqual(TEXT("with one it goes"), Test.Works.WhyNotBuild(1, TEXT("battleyard")), FString());
	TestEqual(TEXT("a Totem needs the Shaman"), Test.Works.WhyNotBuild(1, TEXT("totem")), FString(TEXT("Needs Shaman")));
	TestEqual(TEXT("a level 5 Orchold gives 30 points, times the scale of the game"), Test.Side.ArmyLimit, FMath::RoundToInt32(30.0 * FWarCatalog::Get().Number(TEXT("army-limit"), TEXT("scale"))));
	UWarBuilding* Yard = Test.Building(TEXT("battleyard"), 1, 9000.f, 0.f);
	TestEqual(TEXT("Ogres need the Ogrelord"), Test.Works.WhyNotTrain(*Yard, TEXT("ogre")), FString(TEXT("Needs Ogrelord")));
	Test.Side.Known = {TEXT("ogrelord")};
	Test.Run(War::StepSeconds);
	TestEqual(TEXT("then they come"), Test.Works.WhyNotTrain(*Yard, TEXT("ogre")), FString());
	TestTrue(TEXT("a Battleyard keeps a side in the match"), Test.World->GetSubsystem<UWarVictory>()->IsSignificant(*Yard));
	TestFalse(TEXT("a Hovel does not"), Test.World->GetSubsystem<UWarVictory>()->IsSignificant(*Test.Building(TEXT("hovel"), 1, 12000.f, 0.f)));
	TestTrue(TEXT("Kobolds and Thralls build"), Test.Works.CanBuild(*Test.Unit(TEXT("kobold"), 1, 0.f, 3000.f), TEXT("hovel")) && Test.Works.CanBuild(*Test.Unit(TEXT("thrall"), 1, 300.f, 3000.f), TEXT("hovel")));
	for (const FWarBuildingType* Each : FOrcWorld::All())
	{
		for (const FWarOffer& Offer : FWarBuildingPlan::Of(Each->Id).Researches)
		{
			TestFalse(Offer.Name + TEXT(" says what it does"), Offer.Effect.IsEmpty());
		}
	}
	return true;
}

WAR_TEST(FWarOrcsMakeTest, "Orcs.Make")
bool FWarOrcsMakeTest::RunTest(const FString&)
{
	// Every building and what it makes, with all rules off and nothing else on the map.
	for (const FWarBuildingType* Each : FOrcWorld::All())
	{
		FOrcWorld Test;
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

WAR_TEST(FWarOrcsResearchTest, "Orcs.Research")
bool FWarOrcsResearchTest::RunTest(const FString&)
{
	FOrcFight Test;
	const auto Now = [&](FName Type, int32 Of = 1) { return Test.Combat.Fighter(*Test.Unit(Type, Of, 0.f, 0.f)); };
	const FWarFighter Ogre = Now(TEXT("ogre")), Shaman = Now(TEXT("goblin-shaman")), Harpy = Now(TEXT("harpy")), Orc = Now(TEXT("orc"));
	const FWarFighter Bow = Now(TEXT("dwarf-crossbow"), 2), Axe = Now(TEXT("dwarf-infantry"), 2), Titan = Now(TEXT("titan-dwarf"), 2), Giant = Now(TEXT("giant"), 2), Mage = Now(TEXT("red-mage"), 2);
	const int32 Shot = WarRules::ShotDamage(Bow, Orc), Spell = WarRules::ShotDamage(Mage, Orc);
	const auto Blow = [](const FWarFighter& By, const FWarFighter& Against) { return WarRules::BlowDamage(By, Against, EWarBlow::Good); };
	const int32 OnBow = Blow(Orc, Bow), OnAxe = Blow(Orc, Axe), OnTitan = Blow(Orc, Titan), OnGiant = Blow(Orc, Giant);
	Test.Side.Known = {TEXT("thump"), TEXT("shaman"), TEXT("harpy-hag"), TEXT("no-pain"), TEXT("cowards"), TEXT("wolfpack-1"), TEXT("wolfpack-2")};
	TestEqual(TEXT("Thump: Ogres +10 damage"), Now(TEXT("ogre")).Damage, Ogre.Damage + 10);
	TestEqual(TEXT("Shaman: +10 damage"), Now(TEXT("goblin-shaman")).Damage, Shaman.Damage + 10);
	TestEqual(TEXT("Harpy Hag: +3 combat"), Now(TEXT("harpy")).Combat, Harpy.Combat + 3);
	const FWarFighter Hard = Now(TEXT("orc"));
	TestEqual(TEXT("No Pain!: an eighth of a bolt"), WarRules::ShotDamage(Bow, Hard), FMath::Max(Shot / 8, 1));
	TestEqual(TEXT("fire hurts as ever"), WarRules::ShotDamage(Mage, Hard), Spell);
	TestTrue(TEXT("no other Orc has it"), !Now(TEXT("ogre")).bResistsMissiles);
	const FWarFighter Free = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("goblin")));
	TestTrue(TEXT("Cowards!: twice the damage to who shoots"), Blow(Hard, Bow) >= 2 * OnBow - 1 && Blow(Hard, Bow) <= 2 * OnBow + 1 && Blow(Hard, Giant) >= 2 * OnGiant - 1);
	TestTrue(TEXT("not to others, nor to a Titan"), Blow(Hard, Axe) == OnAxe && Blow(Hard, Titan) == OnTitan && Blow(Hard, Free) == Blow(Orc, Free));
	TestEqual(TEXT("Wolfpack: +4 speed so far"), Test.Works.Learned(1, TEXT("speed"), Test.Unit(TEXT("wolfrider"), 1, 0.f, 0.f)), 4.0);
	return true;
}

WAR_TEST(FWarOrcsPicturesTest, "Orcs.Pictures")
bool FWarOrcsPicturesTest::RunTest(const FString&)
{
	TArray<TObjectPtr<UTexture2D>> Kept;
	const TSharedRef<FWarScreenArt> Art = FWarScreenArt::Load(Kept);
	int32 Upgrades = 0;
	const auto Has = [&](FName Look) { ++Upgrades; TestNotNull(FString::Printf(TEXT("%s has its picture"), *Look.ToString()), Art->Face(Look)); };
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		if (Each.Value.Race != Orcs) { continue; }
		const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Each.Key);
		for (const FWarOffer& Offer : Plan.Researches) { Has(WarHud::LookOfUpgrade(Orcs, Offer.Id)); }
		for (int32 Level = 2; Level <= Plan.Levels.Num(); ++Level) { Has(WarHud::LookOfLevel(Orcs, Each.Key, Level)); }
	}
	TestEqual(TEXT("the upgrades of WBC2"), Upgrades, 22);
	return true;
}

WAR_TEST(FWarOrcsTrainingTest, "Orcs.Training")
bool FWarOrcsTrainingTest::RunTest(const FString&)
{
	FOrcFight Test;
	UWarBuilding* Yard = Test.Works.SpawnBuilding(TEXT("battleyard"), 1, FVector::ZeroVector, 0, true);
	Test.Building(TEXT("orchold"), 1, 9000.f, 0.f);
	Test.Side.Known = {TEXT("training")};
	Test.Run(War::StepSeconds);
	TestEqual(TEXT("an Orc is ordered"), Test.Command(TEXT("train"), TEXT("orc"), Yard), FString());
	Test.Until([&] { return Test.Count(TEXT("orc")) > 0; }, 60.f);
	const TObjectPtr<UWarBody>* Made = Test.Match->Bodies().FindByPredicate([](const UWarBody* Body) { return Body->Type == TEXT("orc"); });
	TestTrue(TEXT("new units begin with 10 experience, level 3"), Made && CastChecked<UWarUnit>(*Made)->Experience == 10 && CastChecked<UWarUnit>(*Made)->Level == 3);
	TestEqual(TEXT("not those of others"), Test.World->GetSubsystem<UWarExperience>()->Start(2), 0);
	return true;
}

WAR_TEST(FWarOrcsStartTest, "Orcs.Start")
bool FWarOrcsStartTest::RunTest(const FString&)
{
	FOrcWorld Test;
	AWarGameMode::Found(*Test.Match, 3, FVector(20000.f, 0.f, 0.f), false, nullptr, NAME_None, Orcs);
	const auto Has = [&](int32 Of, FName Type) { return Test.Match->Bodies().ContainsByPredicate([&](const UWarBody* Each) { return Each->GetSide() == Of && Each->Type == Type; }); };
	TestTrue(TEXT("they begin with their Hero and a Kobold"), Test.Match->Side(3)->Race == Orcs && Has(3, TEXT("orc-hero")) && Has(3, TEXT("kobold")));
	AWarGameMode::PlaceTowers(*Test.Match, 3, FVector(20000.f, 0.f, 0.f));
	TestTrue(TEXT("their towers are their own"), Has(3, TEXT("orc-tower")) && !Has(3, TEXT("tower")));
	AWarGameMode::Found(*Test.Match, 5, FVector(-30000.f, 0.f, 0.f), true, nullptr, NAME_None, Orcs);
	TestTrue(TEXT("a computer plays only a race it knows"), Test.Match->Side(5)->Race == TEXT("dwarves"));
	return true;
}

WAR_TEST(FWarOrcsPoisonTest, "Orcs.Poison")
bool FWarOrcsPoisonTest::RunTest(const FString&)
{
	{
		FOrcFight Test;
		UWarUnit* Victim = Test.Dummy(TEXT("pikeman"), 2, 150.f, 0.f);
		UWarUnit* Kobold = Test.Attack(TEXT("kobold"), *Victim);
		TestTrue(TEXT("the blows of a Kobold poison"), Test.Until([&] { return Test.Combat.Illness(*Victim) == Poisoned; }, 200.f) >= 0.f);
		Kobold->Hurt(1000000.f, nullptr);
		Victim->MaxHits = 80.f;
		Victim->Hits = 40.f;
		Test.Run(20.f);
		TestTrue(FString::Printf(TEXT("a hit every second or so: %.0f left"), Victim->Hits), Victim->Hits >= 10.f && Victim->Hits < 32.f);
		Test.Run(100.f);
		TestEqual(TEXT("down to an eighth, and it kills nobody"), Victim->Hits, 10.f);
		TestEqual(TEXT("it takes no strength"), Test.Combat.Weakened(*Victim), 0);
		Test.Run(500.f);
		TestTrue(TEXT("after ten minutes it is over"), Test.Combat.Illness(*Victim).IsNone() && Victim->Hits > 10.f);
	}
	for (const TCHAR* Safe : {TEXT("titan-dwarf"), TEXT("catapult"), TEXT("skeleton"), TEXT("orc"), TEXT("quasit")})
	{
		if (!FWarCatalog::Get().Unit(Safe))
		{
			continue;
		}
		FOrcFight Test;
		UWarUnit* Victim = Test.Dummy(Safe, 2, 150.f, 0.f);
		Test.Attack(TEXT("kobold"), *Victim);
		Test.Run(120.f);
		TestTrue(FString(Safe) + TEXT(" is safe from it"), Test.Combat.Illness(*Victim).IsNone());
	}
	// Monsters are of no race, whoever trains them: not immune as the Undead or the Orcs.
	const auto Beaten = [](FOrcFight& Test, UWarUnit& Victim, int32 Disease)
	{
		FWarFighter Kobold = Test.Combat.Fighter(*Test.Dummy(TEXT("kobold"), 1, 0.f, 0.f));
		Kobold.Disease = Disease;
		for (int32 Blow = 0; Blow < 300 && Test.Combat.Illness(Victim).IsNone(); ++Blow) { Test.Combat.Follow(Kobold, 1, Victim); }
		return Test.Combat.Illness(Victim);
	};
	for (const TCHAR* Beast : {TEXT("giant-bat"), TEXT("basilisk")})
	{
		FOrcFight Test;
		TestTrue(FString(Beast) + TEXT(" can be poisoned"), Beaten(Test, *Test.Dummy(Beast, 2, 150.f, 0.f), 0) == Poisoned);
	}
	{
		FOrcFight Test;
		UWarUnit* Harpy = Test.Dummy(TEXT("harpy"), 2, 150.f, 0.f);
		TestTrue(TEXT("a Harpy knows poison herself"), Beaten(Test, *Harpy, 0).IsNone());
		TestTrue(TEXT("but a sick Kobold gives her his disease"), Beaten(Test, *Harpy, 7) == Diseased);
	}
	return true;
}

WAR_TEST(FWarOrcsDiseaseTest, "Orcs.Disease")
bool FWarOrcsDiseaseTest::RunTest(const FString&)
{
	{
		FOrcFight Test;
		Test.Match->AddSide(3);
		UWarUnit* Victim = Test.Dummy(TEXT("pikeman"), 2, 150.f, 0.f);
		UWarUnit* Next = Test.Dummy(TEXT("pikeman"), 3, 300.f, 0.f);
		const FWarFighter Well = Test.Combat.Fighter(*Victim);
		UWarUnit* Goblin = Test.Attack(TEXT("goblin"), *Victim);
		TestTrue(TEXT("the blows of a Goblin infect"), Test.Until([&] { return Test.Combat.Illness(*Victim) == Diseased; }, 200.f) >= 0.f);
		Goblin->Hurt(1000000.f, nullptr);
		Victim->Hits = 50000.f;
		Test.Run(260.f); // 25 s for each at Resistance 10
		const FWarFighter Weak = Test.Combat.Fighter(*Victim);
		TestEqual(TEXT("it takes ten points in the end"), Test.Combat.Weakened(*Victim), 10);
		TestTrue(TEXT("of Combat and Speed, down to 1"), Weak.Combat == FMath::Max(Well.Combat - 10, 1) && Weak.Speed == FMath::Max(Well.Speed - 10.f, 1.f));
		TestEqual(TEXT("no hits come back"), Victim->Hits, 50000.f);
		FWarOrder Fight;
		Fight.Kind = EWarOrder::Attack;
		Fight.Target = Next;
		Test.Match->Order(2, {Victim}, Fight, false);
		TestTrue(TEXT("it is passed on"), Test.Until([&] { return Test.Combat.Illness(*Next) == Diseased; }, 300.f) >= 0.f);
	}
	{
		FOrcFight Test;
		TestEqual(TEXT("a Wolfrider is healthy"), Test.Combat.Fighter(*Test.Unit(TEXT("wolfrider"), 1, 5000.f, 0.f)).Disease, 0);
		Test.Side.Known = {TEXT("rabies")};
		UWarUnit* Victim = Test.Dummy(TEXT("pikeman"), 2, 150.f, 0.f);
		Test.Attack(TEXT("wolfrider"), *Victim);
		TestTrue(TEXT("Rabies: he infects"), Test.Until([&] { return Test.Combat.Illness(*Victim) == Diseased; }, 200.f) >= 0.f);
		UWarUnit* White = Test.Dummy(TEXT("white-mage"), 2, 150.f, 600.f);
		Test.Combat.GiveMana(*White, 100.f);
		for (const TObjectPtr<UWarBody>& Each : TArray<TObjectPtr<UWarBody>>(Test.Match->Bodies())) { if (Each->Type == TEXT("wolfrider")) { Each->Hurt(1000000.f, nullptr); } }
		Test.Say(*White, TEXT("cure"));
		Test.Run(0.5f);
		TestTrue(TEXT("Cure ends it"), Test.Combat.Illness(*Victim).IsNone() && Test.Combat.Weakened(*Victim) == 0);
	}
	return true;
}

WAR_TEST(FWarOrcsStoneTest, "Orcs.Stone")
bool FWarOrcsStoneTest::RunTest(const FString&)
{
	for (const TCHAR* Type : {TEXT("basilisk"), TEXT("titan-orc")})
	{
		FOrcFight Test;
		Test.Side.Stock = {0, 0, 0, 0};
		UWarUnit* Victim = Test.Dummy(TEXT("pikeman"), 2, 300.f, 0.f, 20.f);
		Test.Attack(Type, *Victim);
		TestTrue(FString(Type) + TEXT(" kills"), Test.Until([&] { return Test.Count(TEXT("pikeman")) == 0; }, 60.f) >= 0.f);
		TestEqual(TEXT("100 stone for it"), Test.Side.Stock[EWarResource::Stone], 100);
		UWarBuilding* Hut = Test.Building(TEXT("market"), 2, 900.f, 0.f);
		Hut->Hits = 1.f;
		Test.Side.Race = TEXT("dwarves"); // or it would get stone for razing
		Test.Until([&] { return !IsValid(Hut) || !Hut->IsAlive(); }, 60.f);
		TestEqual(TEXT("none for a building"), Test.Side.Stock[EWarResource::Stone], 100);
	}
	return true;
}

WAR_TEST(FWarOrcsRazeTest, "Orcs.Raze")
bool FWarOrcsRazeTest::RunTest(const FString&)
{
	const auto Razes = [&](FName Race, FName House, int32 Of, bool bCommand, float Built = 1.f)
	{
		FOrcFight Test;
		Test.Side.Race = Race;
		Test.Side.Stock = {0, 0, 0, 0};
		UWarBuilding* Hut = Test.Building(House, Of, 900.f, 0.f, Built);
		UWarUnit* Orc = Test.Unit(TEXT("orc"), 1, 5000.f, 0.f);
		bCommand ? (void)Test.Command(TEXT("raze"), NAME_None, Hut) : Hut->Hurt(1000000.f, Orc);
		return Test.Side.Stock;
	};
	TestEqual(TEXT("Orcs get 100 stone for a building of the enemy"), Razes(Orcs, TEXT("market"), 2, false)[EWarResource::Stone], 100);
	TestEqual(TEXT("and for their own"), Razes(Orcs, TEXT("hovel"), 1, true)[EWarResource::Stone], 100);
	TestEqual(TEXT("not for a wall"), Razes(Orcs, TEXT("orc-wall"), 1, true)[EWarResource::Stone], 0);
	TestEqual(TEXT("nor for a site"), Razes(Orcs, TEXT("hovel"), 1, true, 0.5f)[EWarResource::Stone], 0);
	TestEqual(TEXT("Minotaurs get metal"), Razes(TEXT("minotaurs"), TEXT("market"), 2, false)[EWarResource::Metal], 100);
	TestEqual(TEXT("Barbarians gold"), Razes(TEXT("barbarians"), TEXT("market"), 2, false)[EWarResource::Gold], 100);
	const FWarCost Dwarf = Razes(TEXT("dwarves"), TEXT("market"), 2, false);
	TestTrue(TEXT("others nothing"), Dwarf[EWarResource::Stone] == 0 && Dwarf[EWarResource::Gold] == 0 && Dwarf[EWarResource::Metal] == 0);
	return true;
}

WAR_TEST(FWarOrcsRepairTest, "Orcs.Repair")
bool FWarOrcsRepairTest::RunTest(const FString&)
{
	FOrcFight Test;
	UWarBuilding* Hut = Test.Building(TEXT("hovel"), 1, 900.f, 0.f);
	Hut->Hits = Hut->MaxHits / 2.f;
	const FString Never(TEXT("Orcs cannot repair buildings"));
	TestEqual(TEXT("Orcs do not repair"), Test.Command(TEXT("repair"), NAME_None, Hut), Never);
	Test.Player->Select({Hut});
	const auto Shows = [&](FName Id) { return Test.Screen->Buttons().ContainsByPredicate([&](const FWarButton& Each) { return Each.Id == Id; }); };
	Test.Screen->PressKey(EKeys::E);
	TestTrue(TEXT("and have no button for it"), !Shows(TEXT("repair-building")) && !Shows(TEXT("repair-fast")) && Hut->RepairLeft <= 0.f);
	UWarUnit* Kobold = Test.Unit(TEXT("kobold"), 1, 0.f, 0.f);
	Test.Match->Click(1, {Kobold}, Hut, Hut->Place(), false);
	TestFalse(TEXT("nor does a Kobold go there"), Kobold->Doing(EWarOrder::Repair));
	UWarBuilding* Site = Test.Building(TEXT("hovel"), 1, 2500.f, 0.f, 0.5f);
	Test.Match->Click(1, {Kobold}, Site, Site->Place(), false);
	TestTrue(TEXT("a site he goes on with"), Kobold->Doing(EWarOrder::Build));
	Test.Side.Race = TEXT("humans");
	TestEqual(TEXT("others mend it"), Test.Command(TEXT("repair"), NAME_None, Hut), FString());
	return true;
}

WAR_TEST(FWarOrcsFearTest, "Orcs.Fear")
bool FWarOrcsFearTest::RunTest(const FString&)
{
	const FWarArms& Giant = FWarArms::Of(*FWarCatalog::Get().Unit(TEXT("giant")));
	TestTrue(TEXT("a Giant spreads fear, 9 strong over 8 cells"), Giant.Dread == TEXT("fear") && Giant.DreadPower == 9.f && Giant.DreadRadius == 8.f * War::Cell);
	const FWarArms& Titan = FWarArms::Of(*FWarCatalog::Get().Unit(TEXT("titan-orc")));
	TestTrue(TEXT("their Titan terror, 10 over 5"), Titan.Dread == TEXT("terror") && Titan.DreadPower == 10.f && Titan.DreadRadius == 5.f * War::Cell);
	const auto Lasts = [&](FName Victim)
	{
		FOrcFight Test;
		UWarUnit* Shaken = Test.Dummy(Victim, 1, 0.f, 0.f);
		UWarUnit* Beast = Test.Dummy(TEXT("giant"), 2, 1300.f, 0.f); // farther than the old 5 cells
		if (Test.Until([&] { return !Test.Combat.Dread(*Shaken).IsNone(); }, 400.f) < 0.f)
		{
			return -1.f;
		}
		Beast->Hurt(1000000.f, nullptr);
		return Test.Until([&] { return Test.Combat.Dread(*Shaken).IsNone(); }, 400.f);
	};
	const float Dwarf = Lasts(TEXT("dwarf-infantry")), Orc = Lasts(TEXT("orc"));
	TestTrue(FString::Printf(TEXT("it shakes an Orc three times as long: %.1f and %.1f s"), Dwarf, Orc), Dwarf > 0.f && FMath::IsNearlyEqual(Orc, 3.f * Dwarf, 3.f));
	return true;
}

WAR_TEST(FWarOrcsTrollsTest, "Orcs.Trolls")
bool FWarOrcsTrollsTest::RunTest(const FString&)
{
	FOrcFight Test;
	const auto Heals = [&](FName Type, float X)
	{
		UWarUnit* Made = Test.Dummy(Type, 1, X, 0.f, 150.f);
		Made->Hits = 50.f;
		return Made;
	};
	UWarUnit* Troll = Heals(TEXT("troll"), 0.f);
	UWarUnit* Ogre = Heals(TEXT("ogre"), 2000.f);
	Test.Run(91.f);
	TestEqual(TEXT("an Ogre recovers a hit in 18 s"), Ogre->Hits, 55.f);
	TestEqual(TEXT("a Troll four times as many"), Troll->Hits, 70.f);
	return true;
}

WAR_TEST(FWarOrcsTowersTest, "Orcs.Towers")
bool FWarOrcsTowersTest::RunTest(const FString&)
{
	FOrcFight Test;
	for (const TCHAR* Tower : {TEXT("goblin-tower"), TEXT("totem")})
	{
		const FWarFighter Now = Test.Combat.Fighter(*Test.Building(Tower, 1, 0.f, 9000.f));
		const FWarFighter Walks = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("dwarf-infantry"))), Flies = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("pegasus")));
		TestTrue(FString(Tower) + TEXT(" shoots at fliers only"), WarRules::CanStrike(Now, Flies) && !WarRules::CanStrike(Now, Walks));
	}
	// The eyes of its skull, at the size of the match (T691).
	UWarBuilding* Totem = Test.Building(TEXT("totem"), 1, -3000.f, 9000.f);
	const FVector2f Eyes = Test.Combat.Fighter(*Totem).Arms->Leaves;
	TestTrue(TEXT("the lightning of a Totem leaves the eyes of its skull"), FMath::IsNearlyEqual(Eyes.X, 70.f, 12.f) && FMath::IsNearlyEqual(Eyes.Y, 523.f, 12.f));
	const FWarFighter Rocks = Test.Combat.Fighter(*Test.Building(TEXT("orc-tower"), 1, 3000.f, 9000.f));
	TestTrue(TEXT("the tower throws rocks at all"), Rocks.Missile && Rocks.Missile->Id == TEXT("rock") && WarRules::CanStrike(Rocks, WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("dwarf-infantry")))));
	UWarUnit* Bird = Test.Dummy(TEXT("pegasus"), 2, 600.f, 9000.f);
	Test.Run(10.f);
	TestTrue(TEXT("and a Pegasus is struck"), Bird->Hits < Bird->MaxHits);
	// A building does not turn to whom it strikes: behind it too the lightning comes out of the eyes, at the front of the skull (T691).
	TArray<FVector> From;
	Test.World->GetSubsystem<UWarMissiles>()->OnStart.AddLambda([&From, Totem](const FWarShot& Shot) { if (Shot.Shooter == Totem) { From.Add(Shot.From); } });
	Test.Dummy(TEXT("pegasus"), 2, -3600.f, 9000.f)->Hits = 10000.f;
	Test.Run(6.f);
	TestTrue(TEXT("it struck behind it"), From.Num() > 0);
	// The skull is 52 cm wide to each side of its middle and has 60 cm of it before that (measured on totem.py): no beam starts through it.
	const FWarArms& Arms = *Test.Combat.Fighter(*Totem).Arms;
	for (int32 Turn = 0; Turn < 360; Turn += 15)
	{
		const FVector Way = FRotator(0.f, Turn, 0.f).Vector(), Start = UWarCombat::LeavesAt(Arms, FVector::ForwardVector, Way);
		bool bHidden = false;
		for (float Far = 0.f; Far < 400.f; Far += 5.f)
		{
			const FVector On = Start + Way * Far;
			bHidden |= FMath::Square(On.X / 60.f) + FMath::Square(On.Y / 52.f) < 1.f;
		}
		TestFalse(FString::Printf(TEXT("the skull does not hide the lightning at %d degrees"), Turn), bHidden);
	}
	for (const FVector& Each : From)
	{
		const FVector Off = Each - Totem->Place();
		TestTrue(FString(TEXT("out of the eyes, not of the back of the head: ")) + Off.ToString(), Off.X > 40.f && FMath::Abs(Off.Y) < 70.f);
	}
	return true;
}

/** The rock of the Orc Tower is the boulder of the Troll to look at, a little larger, and leaves from the top of the tower (T690). */
WAR_TEST(FWarOrcsTowerBoulderTest, "Orcs.TowerBoulder")
bool FWarOrcsTowerBoulderTest::RunTest(const FString&)
{
	FOrcFight Test;
	const UWarBoulders& Boulders = *Test.World->GetSubsystem<UWarBoulders>();
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	UWarBuilding* Tower = Test.Building(TEXT("orc-tower"), 1, 0.f, 9000.f);
	UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 900.f, 9000.f);
	Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 12.f);
	if (!TestFalse(TEXT("the tower throws"), Missiles.InTheAir().IsEmpty()))
	{
		return false;
	}
	const FWarShot Shot = Missiles.InTheAir()[0];
	TestTrue(TEXT("a boulder is drawn"), Boulders.Draws(Shot));
	TestTrue(TEXT("from over its walls"), Shot.From.Z - Tower->Place().Z > 300.f);
	Test.Run(0.1f);
	TestEqual(TEXT("one for one throw"), Boulders.Seen(), 1);
	const float Before = Foe->Hits;
	Test.Until([&] { return Foe->Hits < Before; }, 6.f);
	TestTrue(TEXT("and it strikes as before"), Foe->Hits < Before);
	return true;
}

WAR_TEST(FWarOrcsTowerRimTest, "Orcs.TowerRim")
bool FWarOrcsTowerRimTest::RunTest(const FString&)
{
	// The drum is 1.5 m from its middle to its side and 6.1 m high; the horns stand from 5.7 to 7.1 m high and reach 2.1 m out. A boulder is 0.6 m across.
	FOrcFight Test;
	const UWarBoulders& Boulders = *Test.World->GetSubsystem<UWarBoulders>();
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	const UWarBuilding* Tower = Test.Building(TEXT("orc-tower"), 1, 0.f, 9000.f);
	Test.Dummy(TEXT("dwarf-infantry"), 2, 215.f, 9000.f);
	Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 12.f);
	if (!TestFalse(TEXT("the tower throws at one who stands at its foot"), Missiles.InTheAir().IsEmpty()))
	{
		return false;
	}
	const FWarShot Thrown = Missiles.InTheAir()[0];
	const FVector Foot = Tower->Place();
	int32 InWall = 0, InHorns = 0, Leaps = 0, Astray = 0;
	for (const float Far : {120.f, 170.f, 215.f, 300.f, 450.f, 700.f, 1000.f, 1300.f, 1700.f, 2400.f})
	{
		for (int32 Turn = 0; Turn < 16; ++Turn)
		{
			FWarShot Shot = Thrown;
			Shot.Struck.Reset();
			Shot.To = Foot + FVector(Far, 0.f, 0.f).RotateAngleAxis(Turn * 22.5f, FVector::UpVector) + FVector(0.f, 0.f, 80.f);
			Shot.Seconds = FVector::Dist2D(Shot.From, Shot.To) / Shot.Kind->Speed;
			FVector Was = Boulders.Drawn(Shot, 0.f);
			for (int32 Part = 0; Part <= 200; ++Part)
			{
				const FVector At = Boulders.Drawn(Shot, Shot.Seconds * Part / 200.f);
				const double Out = FVector::Dist2D(At, Foot), Up = At.Z - Foot.Z;
				InWall += Out < 178.0 && Up < 640.0;
				InHorns += Out > 150.0 && Out < 240.0 && Up > 545.0 && Up < 735.0;
				Leaps += FVector::Dist(At, Was) > 60.0;
				Was = At;
			}
			Astray += FVector::Dist2D(Was, Shot.To) > 80.0 || FMath::Abs(Was.Z - Shot.To.Z) > 1.0;
		}
	}
	TestEqual(TEXT("never in the wall or under the rim"), InWall, 0);
	TestEqual(TEXT("over the horns"), InHorns, 0);
	TestEqual(TEXT("in one line"), Leaps, 0);
	TestEqual(TEXT("down where it was thrown"), Astray, 0);
	FWarShot Other = Thrown;
	Other.By.Sheet = Test.Combat.Fighter(*Test.Unit(TEXT("troll"), 1, -9000.f, 0.f)).Sheet;
	TestTrue(TEXT("that of a Troll flies as the rules say"), Boulders.Drawn(Other, Other.Seconds * 0.4f).Equals(Other.At(Other.Seconds * 0.4f)));
	return true;
}

WAR_TEST(FWarOrcsGobshooterTest, "Orcs.Gobshooter")
bool FWarOrcsGobshooterTest::RunTest(const FString&)
{
	FOrcFight Test;
	const FWarFighter By = Test.Combat.Fighter(*Test.Unit(TEXT("gobshooter"), 1, -9000.f, 0.f));
	TestTrue(TEXT("it throws Goblins, which burst"), By.Missile && By.Missile->Id == TEXT("goblin") && By.Missile->bBursts && By.Arms->Rider == TEXT("goblin"));
	const int32 Throws = 200;
	const auto Throw = [&](const FVector& To)
	{
		FWarShot Shot;
		Shot.By = By;
		Shot.Side = 1;
		Shot.Kind = By.Missile;
		Shot.From = To + FVector(-500.f, 0.f, 100.f);
		Shot.To = To;
		Test.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	};
	for (int32 Index = 0; Index < Throws; ++Index)
	{
		Throw(FVector(Index % 20 * 400.f, 1000.f + Index / 20 * 400.f, 0.f));
	}
	Test.Run(3.f);
	const int32 Alive = Test.Count(TEXT("goblin"));
	TestTrue(FString::Printf(TEXT("one in eight lives where it lands: %d of %d"), Alive, Throws), Alive >= 12 && Alive <= 40);
	UWarUnit* Wall = Test.Dummy(TEXT("pikeman"), 2, 0.f, -6000.f);
	for (int32 Index = 0; Index < 50; ++Index)
	{
		Throw(Wall->Place());
	}
	Test.Run(3.f);
	TestEqual(TEXT("none where it strikes somebody"), Test.Count(TEXT("goblin")), Alive);
	return true;
}

WAR_TEST(FWarOrcsSightTest, "Orcs.Sight")
bool FWarOrcsSightTest::RunTest(const FString&)
{
	FOrcFight Test;
	const UWarUnit* Orc = Test.Unit(TEXT("orc"), 1, 0.f, 0.f);
	const UWarUnit* Goblin = Test.Unit(TEXT("goblin"), 1, 300.f, 0.f);
	const UWarUnit* Foe = Test.Unit(TEXT("orc"), 2, 600.f, 0.f);
	const UWarBuilding* Hut = Test.Building(TEXT("hovel"), 1, 3000.f, 0.f);
	const float Was = UWarSight::Of(*Orc), Far = UWarSight::Of(*Goblin), Home = UWarSight::Of(*Hut);
	TestEqual(TEXT("an Orc sees 7 cells"), Was, 7.f * War::Cell);
	Test.Side.Known = {TEXT("eagle-eye-1"), TEXT("eagle-eye-2"), TEXT("eagle-eye-3")};
	TestEqual(TEXT("Eagle Eye: 10"), UWarSight::Of(*Orc), 10.f * War::Cell);
	TestTrue(TEXT("a Goblin and a house farther too, or as far"), UWarSight::Of(*Goblin) >= Far && UWarSight::Of(*Goblin) > Was && UWarSight::Of(*Hut) >= Home);
	TestEqual(TEXT("not the others"), UWarSight::Of(*Foe), Was);
	return true;
}

WAR_TEST(FWarOrcsSpellsTest, "Orcs.Spells")
bool FWarOrcsSpellsTest::RunTest(const FString&)
{
	{
		FOrcFight Test; // Lightning
		UWarUnit* Shaman = Test.Dummy(TEXT("goblin-shaman"), 1, 0.f, 0.f);
		UWarUnit* Close = Test.Dummy(TEXT("pikeman"), 2, 400.f, 0.f);
		UWarUnit* Edge = Test.Dummy(TEXT("pikeman"), 2, 0.f, 1500.f);
		UWarUnit* Out = Test.Dummy(TEXT("pikeman"), 2, -2000.f, 0.f);
		UWarUnit* Friend = Test.Dummy(TEXT("orc"), 1, 0.f, 300.f);
		TestEqual(TEXT("he begins with 25 mana"), FMath::FloorToInt32(Test.Combat.Mana(*Shaman)), 25);
		Test.Combat.GiveMana(*Shaman, 100.f);
		TestEqual(TEXT("and holds 50"), Test.Combat.Mana(*Shaman), 50.f);
		Test.Say(*Shaman, TEXT("lightning"));
		Test.Run(0.5f);
		const float Whole = WarRules::Through(60, Test.Combat.Fighter(*Close).Armor[int32(EWarDamage::Magic)]);
		TestTrue(TEXT("60 to each enemy within 8 cells"), Close->MaxHits - Close->Hits == Whole && Edge->MaxHits - Edge->Hits == Whole);
		TestTrue(TEXT("nobody else"), Out->Hits == Out->MaxHits && Friend->Hits == Friend->MaxHits);
		TestTrue(TEXT("it costs 40"), Test.Combat.Mana(*Shaman) < 11.f);
	}
	{
		FOrcFight Test; // Berserker
		UWarUnit* Shaman = Test.Dummy(TEXT("goblin-shaman"), 1, 0.f, 0.f);
		UWarUnit* Orc = Test.Dummy(TEXT("orc"), 1, 400.f, 0.f);
		UWarUnit* Machine = Test.Dummy(TEXT("gobshooter"), 1, 0.f, 600.f);
		const FWarFighter Calm = Test.Combat.Fighter(*Orc);
		Test.Combat.GiveMana(*Shaman, 100.f);
		Test.Say(*Shaman, TEXT("berserker"));
		Test.Run(0.5f);
		const FWarFighter Wild = Test.Combat.Fighter(*Orc);
		TestTrue(TEXT("6 Combat and 4 Speed more"), Test.Combat.Berserk(*Orc) && Wild.Combat == Calm.Combat + 6 && Wild.Speed == Calm.Speed + 4.f);
		TestFalse(TEXT("a machine stays as it is"), Test.Combat.Berserk(*Machine));
		Orc->MaxHits = Orc->Hits = 100.f;
		Test.Run(20.f);
		TestTrue(FString::Printf(TEXT("a hit each second: %.0f"), Orc->Hits), Orc->Hits >= 79.f && Orc->Hits <= 82.f);
		Orc->Stop();
		const FVector Was = Orc->Place();
		Orc->Hits = 60.f;
		Test.Run(20.f);
		TestTrue(TEXT("without an order he runs about"), FVector::Dist2D(Was, Orc->Place()) > 100.f);
		Test.Run(150.f);
		TestTrue(TEXT("three minutes, and he lives"), !Test.Combat.Berserk(*Orc) && Orc->IsAlive());
	}
	{
		FOrcFight Test; // Light/Darkness
		UWarWeather& Weather = *Test.World->GetSubsystem<UWarWeather>();
		UWarUnit* Shaman = Test.Dummy(TEXT("goblin-shaman"), 1, 0.f, 0.f);
		const auto Cast = [&] { Test.Combat.GiveMana(*Shaman, 100.f); Test.Say(*Shaman, TEXT("light-darkness")); Test.Run(0.5f); };
		const bool bWas = Weather.IsNight();
		Cast();
		TestTrue(TEXT("day turns into night, for all his mana"), !bWas && Weather.IsNight() && Test.Combat.Mana(*Shaman) < 2.f);
		Cast();
		TestFalse(TEXT("and back"), Weather.IsNight());
		Test.Run(100.f);
		TestFalse(TEXT("a whole day begins"), Weather.IsNight());
		Weather.SetTime(EWarTime::Day);
		Cast();
		TestTrue(TEXT("not when the player fixed the time"), !Weather.IsNight() && Test.Combat.Mana(*Shaman) >= 49.f);
	}
	{
		FOrcFight Test; // by himself
		UWarUnit* Shaman = Test.Unit(TEXT("goblin-shaman"), 1, 0.f, 0.f);
		TestTrue(TEXT("he casts by himself"), Shaman->Stance == EWarStance::Magic);
		TArray<UWarUnit*> Foes;
		for (int32 Index = 0; Index < 3; ++Index) { Foes.Add(Test.Dummy(TEXT("pikeman"), 2, 700.f, Index * 200.f)); }
		Test.Combat.GiveMana(*Shaman, 100.f);
		Test.Run(3.f);
		TestTrue(TEXT("Lightning among three"), Test.Combat.Mana(*Shaman) < 15.f);
		UWarUnit* Harpy = Test.Unit(TEXT("harpy"), 1, 9000.f, 0.f);
		UWarUnit* Lord = Test.Dummy(TEXT("runelord"), 2, 9600.f, 0.f);
		Test.Combat.GiveMana(*Lord, 100.f);
		Test.Combat.GiveMana(*Harpy, 100.f);
		const float Full = Test.Combat.Mana(*Lord);
		Test.Run(3.f);
		TestTrue(TEXT("a Harpy drains mana"), Test.Combat.Mana(*Lord) < Full - 20.f);
	}
	return true;
}

/** Ten Thralls at once: the command, its key and its button. */
WAR_TEST(FWarOrcsSlavehordeTest, "Orcs.Slavehorde")
bool FWarOrcsSlavehordeTest::RunTest(const FString&)
{
	const FName Horde(TEXT("slavehorde")), Thrall(TEXT("thrall"));
	for (const int32 Way : {0, 1, 2})
	{
		const FString By = Way == 0 ? TEXT(", by command") : Way == 1 ? TEXT(", by key") : TEXT(", by button");
		FOrcFight Test;
		Test.Works.SpawnBuilding(TEXT("orchold"), 1, FVector(-9000.f, 0.f, 0.f), 0, true)->Level = 5;
		UWarBuilding* Prison = Test.Works.SpawnBuilding(TEXT("prison"), 1, FVector::ZeroVector, 0, true);
		Test.Run(War::StepSeconds);
		Test.Player->Select({Prison});
		const auto Ask = [&]
		{
			if (Way == 0) { (void)Test.Command(TEXT("power"), Horde, Prison); }
			else if (Way == 1) { Test.Screen->PressKey(EKeys::S); }
			else { Test.Screen->Press(Horde); }
			Test.Run(0.2f);
		};
		Ask();
		TestEqual(TEXT("first it is learned") + By, Test.Count(Thrall), 0);
		TestEqual(TEXT("and it says so"), Test.Works.WhyNotCall(*Prison, Horde), FString(TEXT("Needs Slavehorde")));
		Test.Side.Known = {Horde};
		Test.Side.Stock = {249, 0, 0, 0};
		Ask();
		TestEqual(TEXT("all or none") + By, Test.Count(Thrall), 0);
		Test.Side.Stock = {1000, 0, 0, 0};
		Ask();
		TestEqual(TEXT("ten at once") + By, Test.Count(Thrall), 10);
		TestEqual(TEXT("for 25 gold each") + By, Test.Side.Stock[EWarResource::Gold], 750);
		Ask();
		TestEqual(TEXT("not again so soon") + By, Test.Count(Thrall), 10);
		Test.Run(3.f);
		const int32 Room = Test.Side.ArmyLimit - Test.Side.ArmyUsed;
		for (int32 Index = 0; Index < Room - 4; ++Index) { Test.Dummy(TEXT("orc"), 1, -4000.f, Index * 200.f); }
		Test.Run(War::StepSeconds);
		Ask();
		TestEqual(TEXT("then as many as there is room for") + By, Test.Count(Thrall), 14);
		Test.Run(3.f);
		Ask();
		TestTrue(TEXT("and none without") + By, Test.Count(Thrall) == 14 && Test.Side.Stock[EWarResource::Gold] == 650);
	}
	return true;
}

/** Each building, unit, research and level by its key and by its button. */
WAR_TEST(FWarOrcsScreenTest, "Orcs.Screen")
bool FWarOrcsScreenTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		const TCHAR* By = bKeys ? TEXT(" by its key") : TEXT(" by its button");
		FOrcWorld Test(true);
		AWarScreen& Screen = *Test.Screen;
		UWarUnit* Kobold = Test.Unit(TEXT("kobold"), 1, 0.f, 0.f);
		UWarBuilding* Base = Test.Building(TEXT("orchold"), 1, 20000.f, 0.f);
		Base->Level = 5;
		int32 Built = 0;
		Test.Side.Known = {TEXT("shaman")}; // for the Totem
		for (const TCHAR* Page : {TEXT("build"), TEXT("walls")})
		{
			Test.Player->Select({Kobold});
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
		TestEqual(TEXT("all their buildings"), Built, FOrcWorld::All().Num());

		TArray<UWarBuilding*> Town = {Base};
		float Along = -20000.f;
		for (const FWarBuildingType* Each : FOrcWorld::All())
		{
			if (Each->Id != TEXT("orchold"))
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
					Test.Side.Known.Append(bTop ? Offer.Requires : TArray<FName>());
				}
				for (const FWarOffer& Offer : Plan.Trains)
				{
					Test.Side.Known.Append(bTop ? Offer.Requires : TArray<FName>()); // Ogrelord and Giantlord come from the Orchold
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

/** The last look (T709): a button or a key ends in the building, unit, research or level itself, not only in the order for it. */
WAR_TEST(FWarOrcsWholeTest, "Orcs.Whole")
bool FWarOrcsWholeTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		const TCHAR* By = bKeys ? TEXT(" by its key") : TEXT(" by its button");
		FOrcWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarStartMenu::Apply(TEXT("?Free=1?Instant=1?Unlocked=1?NoLimit=1"), Test.Side);
		UWarUnit* Kobold = Test.Unit(TEXT("kobold"), 1, 0.f, 0.f);
		const auto Of = [&](FName Type) { return Test.Match->Bodies().FilterByPredicate([&](const UWarBody* Body) { return Body->Type == Type && Body->IsAlive(); }); };
		float Along = -16000.f;
		for (const TCHAR* Page : {TEXT("build"), TEXT("walls")})
		{
			const auto Open = [&]
			{
				Test.Player->Select({Kobold});
				if (Screen.Dialog() == EWarDialog::None) { bKeys ? (void)Screen.PressKey(FString(Page) == TEXT("build") ? EKeys::B : EKeys::W) : Screen.Press(Page); }
			};
			Open();
			const TArray<FWarButton> Cards = Screen.Cards();
			for (const FWarButton& Card : Cards)
			{
				Open();
				bKeys ? (void)Screen.PressKey(Card.Key) : Screen.Pick(Card.Id);
				Screen.Click(nullptr, FVector(Along, 6000.f, 0.f), false);
				if (Screen.Placing().Type == Card.Id) { Screen.Click(nullptr, FVector(Along + 800.f, 6000.f, 0.f), false); } // a wall goes on to its other end
				Test.Player->EndMode();
				Test.Run(0.2f);
				const TArray<TObjectPtr<UWarBody>> Made = Of(Card.Id);
				TestTrue(Card.Name + TEXT(" stands") + By, !Made.IsEmpty() && CastChecked<UWarBuilding>(Made[0])->Built >= 1.f && Made[0]->GetSide() == 1);
				Along += 2600.f;
			}
		}
		for (const FWarBuildingType* Each : FOrcWorld::All())
		{
			const TArray<TObjectPtr<UWarBody>> Found = Of(Each->Id);
			if (Found.IsEmpty()) { continue; } // told above
			UWarBuilding* House = CastChecked<UWarBuilding>(Found[0]);
			const FWarBuildingPlan& Plan = House->Plan();
			const auto Ask = [&](const FString& Id)
			{
				Test.Player->Select({House});
				if (Screen.Dialog() == EWarDialog::None) { bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce")); }
				const TArray<FWarButton> Cards = Screen.Cards();
				const FWarButton* Card = Cards.FindByPredicate([&](const FWarButton& One) { return One.Id == Id; });
				if (!TestNotNull(Each->Name + TEXT(" has a card for ") + Id, Card)) { return; }
				bKeys ? (void)Screen.PressKey(Card->Key) : Screen.Pick(Card->Id);
				Test.Run(0.3f);
			};
			for (int32 Level = House->Level + 1; Level <= Plan.Levels.Num(); ++Level)
			{
				Ask(TEXT("upgrade"));
				TestEqual(Each->Name + TEXT(" is raised") + By, House->Level, Level);
			}
			for (const FWarOffer& Offer : Plan.Trains)
			{
				const int32 Before = Of(Offer.Id).Num();
				Ask(Offer.Id.ToString());
				TestEqual(Offer.Name + TEXT(" is there") + By, Of(Offer.Id).Num(), Before + 1);
			}
			for (const FWarOffer& Offer : Plan.Researches)
			{
				Ask(Offer.Id.ToString());
				TestTrue(Offer.Name + TEXT(" is known") + By, Test.Side.Known.Contains(Offer.Id));
			}
			if (Screen.Dialog() != EWarDialog::None) { Screen.PressKey(EKeys::Escape); } // else it would open the menu
		}
	}
	return true;
}

/** Everything of the race looks and sounds like itself: model, card, voice, sound of its blow (T709). */
WAR_TEST(FWarOrcsLooksTest, "Orcs.Looks")
bool FWarOrcsLooksTest::RunTest(const FString&)
{
	FOrcWorld Test;
	TArray<TObjectPtr<UTexture2D>> Kept;
	const TSharedRef<FWarScreenArt> Art = FWarScreenArt::Load(Kept);
	TSet<FName> Army = {TEXT("orc-hero"), TEXT("thrall")}; // Slavehorde calls the Thralls
	for (const FWarBuildingType* Each : FOrcWorld::All())
	{
		const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Each->Id);
		TestNotNull(Each->Name + TEXT(" has its card"), Art->Face(Each->Id));
		if (!Plan.Wall.IsNone())
		{
			TestNotNull(Each->Name + TEXT(" has its model"), WarWallLook::Mesh(Plan, Plan.bGate ? TEXT("Gate") : TEXT("Post")));
		}
		else
		{
			TSet<UClass*> Models;
			for (int32 Level = 1; Level <= FMath::Max(Plan.Levels.Num(), 1); ++Level) { Models.Add(WarBuildingLook::ClassOf(Each->Id, Level)); }
			TestTrue(Each->Name + TEXT(" has a model for each level"), !Models.Contains(AWarPlainBuilding::StaticClass()) && Models.Num() == FMath::Max(Plan.Levels.Num(), 1));
		}
		for (const FWarOffer& Offer : Plan.Trains) { Army.Add(Offer.Id); }
	}
	TestEqual(TEXT("their whole army"), Army.Num(), 16);
	const TSet<FName> Plain = {TEXT("basilisk")}; // no model in the game yet (T670): take it out of here when it is imported
	UWarVoices& Voices = *Test.World->GetSubsystem<UWarVoices>();
	for (const FName Type : Army)
	{
		const FString Name = Type.ToString();
		TestNotNull(Name + TEXT(" has its card"), Art->Face(Type));
		TestEqual(Name + TEXT(" has its model"), WarStandIn::UnitClass(Type) == AWarStandInUnit::StaticClass(), Plain.Contains(Type));
		UWarUnit* Unit = Test.Unit(Type, 1, 0.f, 0.f);
		TestTrue(Name + TEXT(" has its voice"), Voices.Speaker({Unit}) == Unit);
		TestFalse(Name + TEXT(" is heard when it strikes"), Test.World->GetSubsystem<UWarClash>()->StrikeOf(*Unit, nullptr).IsNone());
	}
	return true;
}

#endif
