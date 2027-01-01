#include "Animation/AnimSequence.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Economy/WarMine.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Components/BoxComponent.h"
#include "HAL/IConsoleManager.h"
#include "Engine/CollisionProfile.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "NavigationPath.h"
#include "RTSCameraComponent.h"
#include "RTSUnitClips.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	struct FEconomyWorld : FWarTestWorld
	{
		UWarEconomy* Economy = World->GetSubsystem<UWarEconomy>();

		UWarMine* Mine(EWarResource Kind, int32 Level, int32 Side, float X = 0.f, float Y = 0.f)
		{
			UWarMine* Made = Economy->SpawnMine(Kind, Level, FVector(X, Y, 0.f));
			Made->SetSide(Side);
			return Made;
		}

		/** A plain block; how buildings are placed and grow is not tested here. */
		UWarBuilding* Building(FName Type, int32 Side, float X, float Y)
		{
			AStaticMeshActor* Block = World->SpawnActor<AStaticMeshActor>(FVector(X, Y, 0.f), FRotator::ZeroRotator);
			Block->SetMobility(EComponentMobility::Movable);
			Block->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
			UWarBuilding* Made = NewObject<UWarBuilding>(Block);
			Made->Setup(*FWarCatalog::Get().Building(Type), Side);
			Made->Built = 1.f;
			Made->RegisterComponent();
			return Made;
		}

		FWarCost& Stock(int32 Side) { return Match->Side(Side)->Stock; }

		void Tell(EWarOrder Kind, UWarUnit* Unit, UWarBody* Target = nullptr)
		{
			FWarOrder Order;
			Order.Kind = Kind;
			Order.Target = Target;
			Match->Order(Unit->GetSide(), {Unit}, Order, false);
		}

		FString Ask(int32 Side, FName Verb, UWarBody* Subject)
		{
			FWarCommand Command;
			Command.Verb = Verb;
			Command.Subject = Subject;
			return Match->Command(Side, Command);
		}
	};
}

// Numbers: content/mechanics-map/economy.json and T248.

WAR_TEST(FWarMineIncomeTest, "Economy.Income")
bool FWarMineIncomeTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarMine* Gold = Test.Mine(EWarResource::Gold, 1, 1);
	UWarMine* Metal = Test.Mine(EWarResource::Metal, 2, 1, 2000.f);
	UWarMine* Stone = Test.Mine(EWarResource::Stone, 3, 2, 4000.f);
	UWarMine* Free = Test.Mine(EWarResource::Crystal, 3, War::Neutral, 6000.f);
	TestTrue(TEXT("hits by level"), Gold->Hits == 400.f && Metal->Hits == 500.f && Stone->MaxHits == 600.f);
	TestTrue(TEXT("stock by level"), Gold->Stock == 3000 && Metal->Stock == 8000 && Stone->Stock == 15000);
	TestEqual(TEXT("level 1 pays 0.5 a second"), Test.Economy->IncomePerSecond(*Gold), 0.5f);
	TestEqual(TEXT("level 3 pays 2"), Test.Economy->IncomePerSecond(*Stone), 2.f);

	Test.Run(3.5f);
	TestEqual(TEXT("nothing before 4 s"), Test.Stock(1).Gold, 0);
	Test.Run(37.f);
	TestTrue(TEXT("ten payments in 40 s"), Test.Stock(1) == FWarCost{20, 40, 0, 0});
	TestTrue(TEXT("each to its own side"), Test.Stock(2) == FWarCost{0, 0, 0, 80});
	TestTrue(TEXT("out of the stock"), Gold->Stock == 2980 && Stone->Stock == 14920);
	TestEqual(TEXT("a free mine gives nothing away"), Free->Stock, 15000);

	Gold->Stock = 3;
	Test.Run(8.f);
	TestEqual(TEXT("the last payment is what is left"), Test.Stock(1).Gold, 23);
	TestTrue(TEXT("then it is dry"), Gold->IsDry());
	Gold->Workers = 8;
	TestEqual(TEXT("a dry one pays a quarter, workers or not"), Test.Economy->IncomePerSecond(*Gold), 0.125f);
	Test.Run(40.f);
	TestEqual(TEXT("5 in 40 s"), Test.Stock(1).Gold, 28);
	TestTrue(TEXT("for ever, workers inside"), Gold->Stock == 0 && Gold->Workers == 8);
	return true;
}

/** Income I, II and III: 1, 2 and 4 more in all for each mine that pays, each 4 s (program 0x5272f0). */
WAR_TEST(FWarIncomeResearchTest, "Economy.IncomeResearch")
bool FWarIncomeResearchTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	TArray<FName>& Known = Test.Match->Side(1)->Known;
	UWarMine* Gold = Test.Mine(EWarResource::Gold, 1, 1);
	UWarMine* Metal = Test.Mine(EWarResource::Metal, 2, 1, 2000.f);
	UWarMine* Foe = Test.Mine(EWarResource::Stone, 3, 2, 4000.f);
	Known = {TEXT("income-1")};
	TestEqual(TEXT("1 more each 4 s"), Test.Economy->IncomePerSecond(*Gold), 0.75f);
	TestEqual(TEXT("not for the enemy"), Test.Economy->IncomePerSecond(*Foe), 2.f);
	Test.Run(4.5f);
	TestTrue(TEXT("Income I: 3 and 5"), Test.Stock(1) == FWarCost{3, 5, 0, 0});
	Known.Add(TEXT("income-2"));
	Test.Run(4.f);
	TestTrue(TEXT("Income II: 4 and 6"), Test.Stock(1) == FWarCost{7, 11, 0, 0});
	Known.Add(TEXT("income-3"));
	Test.Run(4.f);
	TestTrue(TEXT("Income III: 6 and 8"), Test.Stock(1) == FWarCost{13, 19, 0, 0});
	TestTrue(TEXT("what it adds is not taken out of the mine"), Gold->Stock == 3000 - 6 && Metal->Stock == 8000 - 12);

	Gold->Stock = 1;
	Test.Run(4.f);
	TestTrue(TEXT("nor lost with the last of it"), Test.Stock(1).Gold == 18 && Gold->IsDry());
	Test.Run(16.f);
	TestEqual(TEXT("a dry mine gives its quarter and 4 more: 18 in 16 s"), Test.Stock(1).Gold, 36);
	return true;
}

WAR_TEST(FWarStockLimitTest, "Economy.StockLimit")
bool FWarStockLimitTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 3, 1);
	Test.Stock(1).Gold = 995;
	Test.Run(4.5f);
	TestTrue(TEXT("1000 without a base; the rest is lost"), Test.Stock(1).Gold == 1000 && Mine->Stock == 14992);
	Test.Run(8.f);
	TestTrue(TEXT("at the limit the mine keeps its stock"), Test.Stock(1).Gold == 1000 && Mine->Stock == 14992);

	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
	TestEqual(TEXT("1000 at level 1"), Test.Economy->StockLimit(1), 1000);
	Citadel->Level = 3;
	TestEqual(TEXT("2000 at level 3"), Test.Economy->StockLimit(1), 2000);
	Test.Run(4.f);
	TestTrue(TEXT("and then more comes in"), Test.Match->Side(1)->StockLimit == 2000 && Test.Stock(1).Gold == 1008);
	Citadel->Level = 5;
	TestEqual(TEXT("3000 at level 5"), Test.Economy->StockLimit(1), 3000);
	Citadel->Built = 0.5f;
	TestEqual(TEXT("a site does not count"), Test.Economy->StockLimit(1), 1000);
	return true;
}

WAR_TEST(FWarMineWorkersTest, "Economy.Workers")
bool FWarMineWorkersTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 3, 1);
	UWarMine* Other = Test.Mine(EWarResource::Gold, 1, 2, 0.f, 6000.f);
	TArray<UWarUnit*> Smiths;
	for (int32 Index = 0; Index < 5; ++Index)
	{
		Smiths.Add(Test.Unit(TEXT("dwarven-smith"), 1, -1200.f, (Index - 2) * 200.f));
	}
	UWarUnit* Soldier = Test.Unit(TEXT("dwarf-infantry"), 1, -1200.f, 800.f);
	int32 Deaths = 0, Gone = 0;
	Test.Match->OnDeath.AddLambda([&](UWarBody&, UWarBody*) { ++Deaths; });
	Test.Match->OnRemoved.AddLambda([&](UWarBody&) { ++Gone; });

	Test.Match->Click(1, {Smiths[0], Soldier}, Other, Other->Place(), false);
	TestFalse(TEXT("not in a mine of others"), Smiths[0]->Doing(EWarOrder::Work));
	Test.Match->Click(1, {Smiths[0], Soldier}, Mine, Mine->Place(), false);
	TestTrue(TEXT("a right click sends the builder in, not the soldier"), Smiths[0]->Doing(EWarOrder::Work) && !Soldier->Doing(EWarOrder::Work));
	TestTrue(TEXT("he goes in"), Test.Until([&] { return Mine->Workers > 0; }, 15.f) > 0.f);
	TestEqual(TEXT("a Smith takes two places"), Mine->Workers, 2);
	TestTrue(TEXT("and is gone from the map, not dead"), Gone == 1 && Deaths == 0);
	TestEqual(TEXT("each place pays 0.25 a second"), Test.Economy->IncomePerSecond(*Mine), 2.5f);

	Smiths.RemoveAt(0);
	Test.Match->Click(1, Smiths, Mine, Mine->Place(), false);
	Test.Until([&] { return Mine->Workers == 8; }, 15.f);
	Test.Run(3.f);
	TestTrue(TEXT("four fill it, the fifth stays outside and is free"), Mine->Workers == 8 && Gone == 4
		&& Test.Match->Bodies().FilterByPredicate([](const UWarBody* Each) { return Each->Type == TEXT("dwarven-smith") && !Cast<UWarUnit>(Each)->Now(); }).Num() == 1);
	const int32 Before = Mine->Stock;
	Test.Run(40.f);
	TestEqual(TEXT("a full one gives 4 a second out of its stock"), Before - Mine->Stock, 160);
	return true;
}

WAR_TEST(FWarMineRazeTest, "Economy.Raze")
bool FWarMineRazeTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 2, 1);
	Mine->Workers = 4;
	UWarUnit* Raider = Test.Unit(TEXT("dwarf-infantry"), 2, 3000.f, 0.f);
	Mine->Hurt(1000.f, Raider);
	TestTrue(TEXT("whoever destroys it gets 150"), Test.Stock(2).Gold == 150 && Test.Stock(1).Gold == 0);
	TestTrue(TEXT("it loses twice that, its workers and its owner"), Mine->Stock == 7700 && Mine->Workers == 0 && Mine->GetSide() == War::Neutral);
	TestTrue(TEXT("a ruin pays nothing and cannot be converted"), Test.Economy->IncomePerSecond(*Mine) == 0.f && !Mine->CanBeConverted());
	Test.Run(239.f);
	TestFalse(TEXT("still a ruin after 239 s"), Mine->IsAlive());
	Test.Run(1.5f);
	TestTrue(TEXT("240 s later it stands, whole and free"), Mine->Hits == 500.f && Mine->Ruined == 0.f && Mine->CanBeConverted() && Mine->GetSide() == War::Neutral && Mine->Level == 2);

	Mine->SetSide(1);
	TestFalse(TEXT("an enemy cannot ask for it"), Test.Ask(2, TEXT("raze"), Mine).IsEmpty());
	TestTrue(TEXT("its owner can"), Test.Ask(1, TEXT("raze"), Mine).IsEmpty());
	TestTrue(TEXT("and is paid the same"), !Mine->IsAlive() && Test.Stock(1).Gold == 150 && Mine->Stock == 7400);

	bool bPassed = false;
	Test.Match->TeachCommand(TEXT("raze"), [&](AWarSide&, const FWarCommand&) { bPassed = true; return FString(); });
	Test.Ask(1, TEXT("raze"), Raider);
	TestTrue(TEXT("other bodies are for the one who knows them"), bPassed);

	UWarMine* Poor = Test.Mine(EWarResource::Stone, 3, 1, 0.f, 4000.f);
	Poor->Stock = 40;
	Poor->Hurt(1000.f, Raider);
	TestEqual(TEXT("no more than what is left"), Test.Stock(2).Stone, 40);
	const TWeakObjectPtr<UWarMine> Dry = Test.Mine(EWarResource::Metal, 1, 1, 0.f, -4000.f);
	Dry->Stock = 0;
	Dry->Hurt(1000.f, Raider);
	TestEqual(TEXT("a dry one gives nothing"), Test.Stock(2).Metal, 0);
	Test.Run(1.f);
	TestFalse(TEXT("without stock it is gone for good"), Test.Match->Bodies().ContainsByPredicate([](const UWarBody* Each) { return Each->IsA<UWarMine>() && !Each->IsAlive() && static_cast<const UWarMine*>(Each)->IsDry(); }));
	return true;
}

WAR_TEST(FWarConvertTest, "Economy.Convert")
bool FWarConvertTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarUnit* Lord = Test.Unit(TEXT("dwarf-lord"), 1, 0.f, -9000.f);
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, -400.f, 0.f);
	TestTrue(TEXT("the level 1 Dwarf hero: 32 s, 10 cells"), Test.Economy->ConvertSeconds(*Hero) == 32.f && Test.Economy->Reach(*Hero) == 2000.f);
	TestTrue(TEXT("a general of a living hero: 44 s, 4 cells"), Test.Economy->ConvertSeconds(*Lord) == 44.f && Test.Economy->Reach(*Lord) == 800.f);
	TestEqual(TEXT("the hero of another side does not help"), Test.Economy->ConvertSeconds(*Test.Unit(TEXT("dwarf-lord"), 2, 9000.f, -9000.f)), 45.f);
	TestFalse(TEXT("a builder does not convert"), Test.Economy->CanConvert(*Smith));

	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(0.2f);
	TestTrue(TEXT("nothing here to convert: nothing starts"), !Hero->Now() && !Hero->IsConverting());

	UWarMine* Near = Test.Mine(EWarResource::Gold, 1, War::Neutral, 1200.f, 0.f);
	UWarMine* Edge = Test.Mine(EWarResource::Metal, 1, 2, 0.f, 1950.f + 2.5f * War::BuildCell()); // its edge is 1950 away
	UWarMine* Far = Test.Mine(EWarResource::Stone, 1, War::Neutral, 0.f, -2050.f - 2.5f * War::BuildCell()); // and 2050
	Near->Hits = 100.f;
	Edge->Workers = 6;
	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(16.f);
	TestTrue(TEXT("half way after 16 s"), FMath::IsNearlyEqual(Hero->Converting, 0.5f, 0.01f));
	TestEqual(TEXT("and nothing has changed hands"), Near->GetSide(), War::Neutral);
	Test.Run(15.9f);
	TestEqual(TEXT("not at 31.9 s"), Near->GetSide(), War::Neutral);
	Test.Run(0.3f);
	TestTrue(TEXT("one order takes all in the radius, neutral and enemy"), Near->GetSide() == 1 && Edge->GetSide() == 1);
	TestEqual(TEXT("and no more"), Far->GetSide(), War::Neutral);
	TestTrue(TEXT("hits stay, workers die"), Near->Hits == 100.f && Edge->Workers == 0);
	TestTrue(TEXT("the hero is free again"), !Hero->Now() && !Hero->IsConverting());

	// By a click, from too far away.
	Test.Match->Click(1, {Hero, Smith}, Far, Far->Place(), false);
	TestTrue(TEXT("a right click converts, for those who can"), Hero->Doing(EWarOrder::Convert) && Smith->Doing(EWarOrder::Move));
	Test.Run(3.f);
	TestTrue(TEXT("he walks only until it is in reach"), Hero->IsConverting() && Far->DistanceTo(Hero->Place()) > 1900.f);
	Test.Run(32.f);
	TestEqual(TEXT("and takes it"), Far->GetSide(), 1);

	for (int32 Index = 0; Index < 9; ++Index)
	{
		const FVector At = Lord->Place() + FRotator(0.f, Index * 40.f, 0.f).RotateVector(FVector(780.f + 2.5f * War::BuildCell() + Index, 0.f, 0.f)); // their edges just inside his 800
		Test.Mine(EWarResource::Gold, 1, War::Neutral, At.X, At.Y);
	}
	TestEqual(TEXT("eight at most"), Test.Economy->InReach(*Lord).Num(), 8);
	Hero->Hurt(100000.f, nullptr);
	TestEqual(TEXT("without his hero a general needs 45 s"), Test.Economy->ConvertSeconds(*Lord), 45.f);
	return true;
}

WAR_TEST(FWarConvertSkillTest, "Economy.ConvertSkill")
bool FWarConvertSkillTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	TestEqual(TEXT("a Dwarf, Conversion 11"), Test.Economy->ConvertSeconds(*Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f)), 32.f);
	UWarUnit* Undead = Test.Unit(TEXT("undead-hero"), 2, 6000.f, 0.f);
	TestEqual(TEXT("an Undead, Conversion 8"), Test.Economy->ConvertSeconds(*Undead), 39.f);
	TestEqual(TEXT("and Command 8"), Test.Economy->Reach(*Undead), 8.f * War::Cell);
	return true;
}

WAR_TEST(FWarConvertStopTest, "Economy.ConvertStops")
bool FWarConvertStopTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarUnit* Rival = Test.Unit(TEXT("dwarf-hero"), 2, 2400.f, 0.f);
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 3, War::Neutral, 1200.f, 0.f);

	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(20.f);
	Mine->Hurt(50.f, Rival);
	Test.Run(0.2f);
	TestTrue(TEXT("damage to the mine does not stop it"), Hero->IsConverting());
	Hero->Hurt(1.f, Rival);
	Test.Run(0.2f);
	TestTrue(TEXT("damage to the converter does"), !Hero->IsConverting() && !Hero->Doing(EWarOrder::Convert));
	Test.Run(20.f);
	TestEqual(TEXT("and it does not go on by itself"), Mine->GetSide(), War::Neutral);
	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(1.f);
	TestTrue(TEXT("a new one begins at the start"), Hero->Converting > 0.f && Hero->Converting < 0.05f);
	FWarOrder Move;
	Move.Place = Hero->Place();
	Test.Match->Order(1, {Hero}, Move, false);
	TestFalse(TEXT("another order ends it"), Hero->IsConverting());

	// Rivals side by side: each has its own progress, the last to finish holds the mine.
	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(10.f);
	Test.Tell(EWarOrder::Convert, Rival);
	Test.Run(22.5f);
	TestTrue(TEXT("the first to finish has it"), Mine->GetSide() == 1 && Rival->IsConverting());
	Test.Run(10.f);
	TestEqual(TEXT("until the other finishes"), Mine->GetSide(), 2);

	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(1.f);
	Hero->Hurt(10000.f, Rival);
	TestFalse(TEXT("the dead convert nothing"), Hero->IsConverting());
	Test.Run(35.f);
	TestEqual(TEXT("so it stays"), Mine->GetSide(), 2);
	return true;
}

WAR_TEST(FWarConvertClipTest, "Economy.ConvertClip")
bool FWarConvertClipTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 3, War::Neutral, 1200.f, 0.f);
	URTSUnitClips* Clips = Hero->Clips();
	if (!Clips)
	{
		Clips = NewObject<URTSUnitClips>(Hero->GetOwner()); // a plain figure, in a checkout without the art
		Clips->Idle = NewObject<UAnimSequence>();
	}
	Clips->Convert = Clips->Idle; // any clip will do

	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(1.f);
	TestTrue(TEXT("he waves his standard on and on while he converts"), Hero->IsConverting() && Clips->Action == Clips->Convert && Clips->bActionLoops);
	const float Ahead = GetDefault<URTSCameraComponent>()->HomeYaw + 180.f;
	const auto Off = [&] { return FMath::Abs(FMath::FindDeltaAngleDegrees(Hero->GetOwner()->GetActorRotation().Yaw, Ahead)); };
	TestTrue(TEXT("with his face to the player, as in WBC2"), Off() < 1.f);
	Hero->Hurt(1.f, nullptr);
	Test.Run(0.2f);
	TestTrue(TEXT("a blow ends it"), !Hero->IsConverting() && !Clips->Action);

	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(1.f);
	FWarOrder Move;
	Move.Place = Hero->Place() + FVector(-500.f, 0.f, 0.f);
	Test.Match->Order(1, {Hero}, Move, false);
	TestTrue(TEXT("so does another order"), !Clips->Action);

	Test.Tell(EWarOrder::Convert, Hero, Mine);
	Test.Run(40.f);
	TestTrue(TEXT("and the end of the conversion"), Mine->GetSide() == 1 && !Clips->Action);

	Clips->Convert = nullptr;
	Test.Mine(EWarResource::Stone, 3, War::Neutral, 1200.f, 900.f);
	Hero->GetOwner()->SetActorRotation(FRotator(0.f, Ahead + 90.f, 0.f));
	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(1.f);
	TestTrue(TEXT("one without the clip stands as he stood"), Hero->IsConverting() && !Clips->Action && Off() > 89.f);
	return true;
}

WAR_TEST(FWarConvertBuildingsTest, "Economy.ConvertBuildings")
bool FWarConvertBuildingsTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarBuilding* Armory = Test.Building(TEXT("armory"), 2, 800.f, 0.f);
	UWarBuilding* Tower = Test.Building(TEXT("tower"), War::Neutral, 0.f, 800.f); // an enemy one would shoot him, which ends it
	UWarBuilding* Wall = Test.Building(TEXT("wall"), 2, 0.f, -800.f);
	UWarBuilding* Site = Test.Building(TEXT("foundry"), 2, -800.f, 0.f);
	Site->Built = 0.9f;
	FWarWork Work;
	Work.What = TEXT("dwarf-runner");
	Work.Paid = {30, 20, 0, 0};
	Work.Seconds = 1000.f;
	Work.Done = 1.f; // begun: what has not begun is dropped without a Citadel
	Armory->Queue = {Work, Work};
	Test.Tell(EWarOrder::Convert, Hero);
	Test.Run(32.5f);
	TestEqual(TEXT("a building that works changes hands"), Armory->GetSide(), 1);
	TestTrue(TEXT("towers, walls and sites do not"), Tower->GetSide() == War::Neutral && Wall->GetSide() == 2 && Site->GetSide() == 2);
	TestTrue(TEXT("its work stops and is paid back to the new owner"), Armory->Queue.IsEmpty() && Test.Stock(1) == FWarCost{60, 40, 0, 0} && Test.Stock(2) == FWarCost());
	return true;
}

WAR_TEST(FWarConvertCitadelTest, "Economy.ConvertCitadel")
bool FWarConvertCitadelTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 0.f, 0.f);
	UWarUnit* Raider = Test.Unit(TEXT("dwarf-infantry"), 2, 0.f, 9000.f); // too far to come and fight
	TestTrue(TEXT("150 s, 28 cells"), Test.Economy->ConvertSeconds(*Citadel) == 150.f && Test.Economy->Reach(*Citadel) == 5600.f);
	TestEqual(TEXT("nothing in reach"), Test.Ask(1, TEXT("convert"), Citadel), FString(TEXT("There is nothing here to convert")));
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 1, War::Neutral, 5000.f, 0.f);
	TestFalse(TEXT("the enemy cannot ask"), Test.Ask(2, TEXT("convert"), Citadel).IsEmpty());
	Citadel->Built = 0.5f;
	TestFalse(TEXT("a site cannot"), Test.Ask(1, TEXT("convert"), Citadel).IsEmpty());
	Citadel->Built = 1.f;
	Citadel->Queue.AddDefaulted();
	TestFalse(TEXT("nor one at work"), Test.Ask(1, TEXT("convert"), Citadel).IsEmpty());
	Citadel->Queue.Reset();

	bool bTrained = false;
	Test.Match->TeachCommand(TEXT("train"), [&](AWarSide&, const FWarCommand&) { bTrained = true; return FString(); });
	TestTrue(TEXT("it begins"), Test.Ask(1, TEXT("convert"), Citadel).IsEmpty() && Citadel->IsConverting());
	TestTrue(TEXT("and does nothing else meanwhile"), !Test.Ask(1, TEXT("train"), Citadel).IsEmpty() && !bTrained);
	Test.Run(75.f);
	TestTrue(TEXT("half way after 75 s"), FMath::IsNearlyEqual(Citadel->Converting, 0.5f, 0.01f));
	Citadel->Hurt(1.f, Raider);
	TestFalse(TEXT("damage ends it"), Citadel->IsConverting());
	TestTrue(TEXT("then it works again"), Test.Ask(1, TEXT("train"), Citadel).IsEmpty() && bTrained);
	Test.Ask(1, TEXT("convert"), Citadel);
	Test.Ask(1, TEXT("stop-converting"), Citadel);
	TestFalse(TEXT("so does its owner"), Citadel->IsConverting());
	Test.Ask(1, TEXT("convert"), Citadel);
	Test.Run(149.5f);
	TestEqual(TEXT("not yet"), Mine->GetSide(), War::Neutral);
	Test.Run(1.f);
	TestTrue(TEXT("150 s later it is taken"), Mine->GetSide() == 1 && !Citadel->IsConverting());

	Mine->SetSide(War::Neutral);
	Test.Ask(1, TEXT("convert"), Citadel);
	Citadel->SetSide(2);
	TestFalse(TEXT("a Citadel that changes hands stops"), Citadel->IsConverting());
	return true;
}

WAR_TEST(FWarMineLookTest, "Economy.Look")
bool FWarMineLookTest::RunTest(const FString&)
{
	IConsoleVariable* Plain = IConsoleManager::Get().FindConsoleVariable(TEXT("warlords.PlainMines"));
	Plain->Set(true, ECVF_SetByCode);
	ON_SCOPE_EXIT { Plain->Set(false, ECVF_SetByCode); };
	FEconomyWorld Test;
	UWarMine* Mine = Test.Mine(EWarResource::Crystal, 2, War::Neutral);
	const AWarMineSite* Site = CastChecked<AWarMineSite>(Mine->GetOwner());
	const auto Lumps = [&] { return Site->Lumps.FilterByPredicate([](const UStaticMeshComponent* Each) { return Each->IsVisible(); }).Num(); };
	TestEqual(TEXT("a lump for each level"), Lumps(), 2);
	TestFalse(TEXT("no flag when free"), Site->Flag->IsVisible());
	TestTrue(TEXT("each resource has its shape"), Site->Lumps[0]->GetStaticMesh()
		!= CastChecked<AWarMineSite>(Test.Mine(EWarResource::Gold, 2, War::Neutral, 3000.f)->GetOwner())->Lumps[0]->GetStaticMesh());
	Mine->SetSide(1);
	TestTrue(TEXT("the flag of its owner"), Site->Flag->IsVisible());
	Mine->Hurt(1000.f, nullptr);
	TestTrue(TEXT("a ruin has neither"), Lumps() == 0 && !Site->Flag->IsVisible());
	return true;
}

/** The mines that have a model: razed, coming back, taken and dry. */
static bool TestModel(FAutomationTestBase& On, EWarResource Kind, int32 Level = 1)
{
	FEconomyWorld Test;
	UWarMine* Mine = Test.Mine(Kind, Level, War::Neutral);
	const AWarMineSite* Site = CastChecked<AWarMineSite>(Mine->GetOwner());
	if (!On.TestNotNull(*FString::Printf(TEXT("the %s mine of level %d has its model"), War::Name(Kind), Level), Site->Finished.Get()))
	{
		return false;
	}
	const UStaticMeshComponent* Body = Site->FindComponentByClass<UStaticMeshComponent>();
	const auto Data = [&](int32 Slot) { const TArray<float>& All = Body->GetCustomPrimitiveData().Data; return All.IsValidIndex(Slot) ? All[Slot] : -1.f; };
	constexpr int32 Fire = 4;
	On.TestTrue(TEXT("in place of the plain shapes"), Body->GetStaticMesh() == Site->Finished && !Site->Mound->IsVisible() && !Site->Lumps[0]->IsVisible());
	On.TestTrue(TEXT("grey when it is nobody's"), FMath::IsNearlyEqual(Site->GetBanners().R, Site->GetBanners().B, 0.05f));
	On.TestTrue(TEXT("what glows in it burns"), Data(Fire) == 1.f);
	Mine->SetSide(2);
	On.TestTrue(TEXT("the colour of the side that takes it"), Site->GetBanners().Equals(Test.Match->Side(2)->Colour));
	On.TestEqual(TEXT("it finds the mouse and blocks the way"), Body->GetCollisionResponseToChannel(ECC_Pawn), ECR_Block);

	Mine->Hurt(1000.f, nullptr);
	On.TestTrue(TEXT("razed it is the ruin at once"), Body->GetStaticMesh() == Site->Site && FMath::IsNearlyEqual(Site->Progress, Site->Ruin) && Site->Ruin > 0.f);
	On.TestTrue(TEXT("of nobody"), !Site->GetBanners().Equals(Test.Match->Side(2)->Colour));
	const float Return = Site->BuildSeconds * (1.f - Site->Ruin);
	Test.Run(Mine->Ruined - Return - 1.f);
	On.TestTrue(TEXT("and lies there"), FMath::IsNearlyEqual(Site->Progress, Site->Ruin));
	Test.Run(1.f + Return * 0.5f);
	On.TestEqual(TEXT("then it comes back by itself"), Site->Progress, (1.f + Site->Ruin) * 0.5f, 0.01f);
	Test.Run(Return * 0.5f + 0.2f);
	On.TestTrue(TEXT("and is whole when it can be taken again"), Mine->IsAlive() && Site->Progress == 1.f && Body->GetStaticMesh() == Site->Finished);
	Mine->Stock = 0;
	Mine->Show();
	On.TestTrue(TEXT("a dry one is cold"), Data(Fire) == 0.f);

	return true;
}

WAR_TEST(FWarMineModelTest, "Economy.Model")
bool FWarMineModelTest::RunTest(const FString&)
{
	bool bAll = true;
	for (const EWarResource Kind : {EWarResource::Metal, EWarResource::Stone, EWarResource::Gold, EWarResource::Crystal})
	{
		bAll &= TestModel(*this, Kind);
	}
	FEconomyWorld Test;
	const auto Model = [&](EWarResource Kind, float X) { return CastChecked<AWarMineSite>(Test.Mine(Kind, 1, War::Neutral, X)->GetOwner())->Finished.Get(); };
	const UStaticMesh* Metal = Model(EWarResource::Metal, 0.f);
	const UStaticMesh* Stone = Model(EWarResource::Stone, 4000.f);
	const UStaticMesh* Gold = Model(EWarResource::Gold, -4000.f);
	const UStaticMesh* Crystal = Model(EWarResource::Crystal, 8000.f);
	TestEqual(TEXT("each kind has a model of its own"), TSet<const UStaticMesh*>({Metal, Stone, Gold, Crystal}).Num(), 4);

	UWarMine* Fourth = Test.Mine(EWarResource::Stone, 3, War::Neutral, -8000.f); // every level there is has a model by now
	Fourth->Level = 4;
	AWarMineSite* Bare = CastChecked<AWarMineSite>(Fourth->GetOwner());
	Bare->Dress(*Fourth);
	TestTrue(TEXT("a level without a model of its own shows the first, as wide as its plot"), Bare->Finished == Stone && FMath::IsNearlyEqual(Bare->GetActorScale3D().X, 1.2 * War::ModelScale(), 0.001));

	bAll &= TestModel(*this, EWarResource::Gold, 2);
	const AWarMineSite* Middle = CastChecked<AWarMineSite>(Test.Mine(EWarResource::Gold, 2, War::Neutral, -20000.f)->GetOwner());
	TestTrue(TEXT("level 2 of the Gold Mine has its own"), Middle->Finished && Middle->Finished != Gold && FMath::IsNearlyEqual(Middle->GetActorScale3D().X, double(War::ModelScale()), 0.001));

	bAll &= TestModel(*this, EWarResource::Gold, 3);
	const AWarMineSite* Tall = CastChecked<AWarMineSite>(Test.Mine(EWarResource::Gold, 3, War::Neutral, -12000.f)->GetOwner());
	TestTrue(TEXT("level 3 of the Gold Mine has its own"), Tall->Finished && Tall->Finished != Gold && Tall->Finished != Middle->Finished && FMath::IsNearlyEqual(Tall->GetActorScale3D().X, double(War::ModelScale()), 0.001));

	const UStaticMesh* Poorer = nullptr;
	for (const int32 Level : {2, 3})
	{
		bAll &= TestModel(*this, EWarResource::Crystal, Level);
		const AWarMineSite* Rich = CastChecked<AWarMineSite>(Test.Mine(EWarResource::Crystal, Level, War::Neutral, -16000.f - 8000.f * (3 - Level))->GetOwner());
		TestTrue(FString::Printf(TEXT("level %d of the Crystal Mine has its own"), Level),
			Rich->Finished && Rich->Finished != Crystal && Rich->Finished != Poorer && FMath::IsNearlyEqual(Rich->GetActorScale3D().X, double(War::ModelScale()), 0.001));
		Poorer = Rich->Finished;
	}

	const UStaticMesh* Lower = nullptr;
	for (const int32 Level : {2, 3})
	{
		bAll &= TestModel(*this, EWarResource::Stone, Level);
		const AWarMineSite* Hill = CastChecked<AWarMineSite>(Test.Mine(EWarResource::Stone, Level, War::Neutral, 28000.f - 4000.f * Level)->GetOwner());
		TestTrue(FString::Printf(TEXT("level %d of the Quarry has its own"), Level),
			Hill->Finished && Hill->Finished != Stone && Hill->Finished != Lower && FMath::IsNearlyEqual(Hill->GetActorScale3D().X, double(War::ModelScale()), 0.001));
		Lower = Hill->Finished;
	}

	const UStaticMesh* Second = nullptr;
	for (const int32 Level : {2, 3})
	{
		bAll &= TestModel(*this, EWarResource::Metal, Level);
		const AWarMineSite* Large = CastChecked<AWarMineSite>(Test.Mine(EWarResource::Metal, Level, War::Neutral, 12000.f + 8000.f * (3 - Level))->GetOwner());
		TestTrue(FString::Printf(TEXT("level %d of the Ore Mine has its own"), Level),
			Large->Finished && Large->Finished != Metal && Large->Finished != Second && FMath::IsNearlyEqual(Large->GetActorScale3D().X, double(War::ModelScale()), 0.001));
		Second = Large->Finished;
		const UPrimitiveComponent* Flames = FindObjectFast<UPrimitiveComponent>(const_cast<AWarMineSite*>(Large), TEXT("Smoke"));
		TestTrue(TEXT("with fire in it"), Large->SmokePuffs && Flames && Flames->IsVisible());
		const TArray<float> Told = Flames ? Flames->GetCustomPrimitiveData().Data : TArray<float>();
		TestTrue(TEXT("full grown, because the flames know the progress"), Told.Num() > 0 && Told[0] == 1.f);
		UWarMine* Mine = Large->FindComponentByClass<UWarMine>();
		Mine->Stock = 0;
		Mine->Show();
		TestFalse(TEXT("that goes out when it is dry"), Flames && Flames->IsVisible());
	}
	return bAll;
}

WAR_TEST(FWarMineWayTest, "Economy.Way")
bool FWarMineWayTest::RunTest(const FString&)
{
	FEconomyWorld Test;
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
	ANavMeshBoundsVolume* Bounds = Test.World->SpawnActor<ANavMeshBoundsVolume>();
	UBoxComponent* Box = NewObject<UBoxComponent>(Bounds); // a volume gets its brush only in the editor
	Box->SetBoxExtent(FVector(3000.f, 3000.f, 500.f));
	Box->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	Box->RegisterComponent();
	Nav->OnNavigationBoundsUpdated(Bounds);
	const FVector From(-2000.f, 0.f, 0.f), To(2000.f, 0.f, 0.f);
	const auto Length = [&]
	{
		FPlatformProcess::Sleep(0.002f); // other threads make the mesh, in real time
		const UNavigationPath* Path = UNavigationSystemV1::FindPathToLocationSynchronously(Test.World, From, To);
		return Path && Path->IsValid() && !Path->IsPartial() ? Path->GetPathLength() : -1.0;
	};
	TestTrue(TEXT("a straight way over open ground"), Test.Until([&] { const double Now = Length(); return Now > 0.0 && Now < 4010.0; }, 20.f) >= 0.f);
	const double Round = 2.0 * FVector2D(To.X, Test.Mine(EWarResource::Gold, 3, 1)->Radius()).Size(); // no way past its edge is shorter
	TestTrue(TEXT("a mine put there is walked around"), Test.Until([&] { return Length() > Round; }, 20.f) >= 0.f);
	Test.Run(3.f); // the mesh is made again piece by piece
	FNavLocation Found;
	const bool bOnTop = Nav->ProjectPointToNavigation(FVector::ZeroVector, Found, FVector(100.f, 100.f, 1000.f));
	TestFalse(FString::Printf(TEXT("nobody stands on it, at %s"), *Found.Location.ToString()), bOnTop);

	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, -1500.f, -1400.f); // from a corner
	Test.Tell(EWarOrder::Work, Smith, Test.Match->Bodies()[0]);
	TestTrue(TEXT("a builder still finds the door"), Test.Until([&] { return CastChecked<UWarMine>(Test.Match->Bodies()[0])->Workers == 2; }, 20.f) > 0.f);
	return true;
}

/** To look at a mine in a match (T381): one more of it, on the ground there. */
static FAutoConsoleCommandWithWorldAndArgs MineCommand(TEXT("warlords.Mine"), TEXT("Puts a mine on the map: <gold|metal|crystal|stone> <level> <side, 0 for nobody> <x> <y>, in cm"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarEconomy* Economy = World->GetSubsystem<UWarEconomy>();
	for (int32 Kind = 0; Economy && Args.Num() > 4 && Kind < War::Resources; ++Kind)
	{
		if (Args[0] == War::Name(EWarResource(Kind)))
		{
			const FVector At(FCString::Atof(*Args[3]), FCString::Atof(*Args[4]), 0.f);
			FHitResult Ground;
			World->LineTraceSingleByChannel(Ground, At + FVector(0.f, 0.f, 5000.f), At - FVector(0.f, 0.f, 5000.f), ECC_WorldStatic);
			const int32 Side = FCString::Atoi(*Args[2]);
			UWarMine* Made = Economy->SpawnMine(EWarResource(Kind), FCString::Atoi(*Args[1]), Ground.bBlockingHit ? Ground.Location : At);
			Made->SetSide(Side > 0 ? Side : War::Neutral);
			Made->Show();
		}
	}
}));

static FAutoConsoleCommandWithWorldAndArgs GuestCommand(TEXT("warlords.Guest"), TEXT("One more unit on the map: <type> <side> <x> <y> <yaw> [x y it walks to], in cm and degrees"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarMatch* Match = World->GetSubsystem<UWarMatch>();
	if (Match && Args.Num() > 4)
	{
		const FVector At(FCString::Atof(*Args[2]), FCString::Atof(*Args[3]), 0.f);
		FHitResult Ground;
		World->LineTraceSingleByChannel(Ground, At + FVector(0.f, 0.f, 5000.f), At - FVector(0.f, 0.f, 5000.f), ECC_WorldStatic);
		UWarUnit* Guest = Match->SpawnUnit(*Args[0], FCString::Atoi(*Args[1]), Ground.bBlockingHit ? Ground.Location : At, FCString::Atof(*Args[4]));
		if (Guest && Args.Num() > 6)
		{
			FWarOrder Move;
			Move.Place = FVector(FCString::Atof(*Args[5]), FCString::Atof(*Args[6]), 0.f);
			Match->Order(Guest->GetSide(), {Guest}, Move, false);
		}
	}
}));

/** To look at a death: warlords.Fall <type>, every unit of that type on the map dies now (T679). */
static FAutoConsoleCommandWithWorldAndArgs FallCommand(TEXT("warlords.Fall"), TEXT("Every unit of <type> dies now"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarMatch* Match = World->GetSubsystem<UWarMatch>();
	if (!Match || Args.IsEmpty())
	{
		return;
	}
	TArray<UWarUnit*> Those;
	for (UWarBody* Body : Match->Bodies())
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (Unit && Unit->Sheet() && Unit->Sheet()->Id == FName(*Args[0])) { Those.Add(Unit); }
	}
	for (UWarUnit* Unit : Those) { Unit->Hurt(1000000.f, nullptr); }
}));

/** warlords.MineSet <x> <y> <side, raze or dry> [seconds until it stands again]: the mine nearest to that place. */
static FAutoConsoleCommandWithWorldAndArgs MineSetCommand(TEXT("warlords.MineSet"), TEXT("The mine nearest to <x> <y> goes to side <n>, 0 for nobody, or 'raze' [seconds until it stands again], or 'dry'"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarMatch* Match = World->GetSubsystem<UWarMatch>();
	UWarMine* Near = nullptr;
	if (!Match || Args.Num() < 3)
	{
		return;
	}
	const FVector At(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), 0.f);
	for (UWarBody* Body : Match->Bodies())
	{
		UWarMine* Mine = Cast<UWarMine>(Body);
		if (Mine && (!Near || FVector::DistSquared2D(Mine->Place(), At) < FVector::DistSquared2D(Near->Place(), At)))
		{
			Near = Mine;
		}
	}
	if (Near && Args[2] == TEXT("raze"))
	{
		Near->Hurt(Near->Hits, nullptr);
		Near->Ruined = Args.Num() > 3 ? FCString::Atof(*Args[3]) : Near->Ruined;
	}
	else if (Near && Args[2] == TEXT("dry"))
	{
		Near->Stock = 0;
	}
	else if (Near)
	{
		const int32 Side = FCString::Atoi(*Args[2]);
		Near->SetSide(Side > 0 ? Side : War::Neutral);
	}
	if (Near)
	{
		Near->Show();
	}
}));

#endif
