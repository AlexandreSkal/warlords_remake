#include "Game/Buildings/WarBuildingsTest.h"

#include "Components/BoxComponent.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarRuins.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Economy/WarMine.h"
#include "Game/Tests/WarTestWorld.h"
#include "Misc/ScopeExit.h"
#include "GameFramework/Character.h"
#include "RTSUnitMovement.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Game/WarCatalog.h"
#include "NavMesh/RecastNavMesh.h"
#include "RTSBuilding.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A test world where both sides can pay for what they want. */
	struct FTown : FWarTestWorld
	{
		UWarBuildings* Buildings = World->GetSubsystem<UWarBuildings>();
		TArray<FString> Told;

		FTown()
		{
			Match->Side(1)->Stock = Match->Side(2)->Stock = {1000, 1000, 1000, 1000};
			Buildings->OnTold.AddLambda([this](int32, const FString& Text) { Told.Add(Text); });
		}

		UWarBuilding* Building(FName Type, float X, float Y, int32 Side = 1, bool bFinished = true)
		{
			return Buildings->SpawnBuilding(Type, Side, FVector(X, Y, 0.f), 0, bFinished);
		}

		FString Do(FName Verb, UWarBody* Subject, FName What = NAME_None, int32 Number = 0, const FVector& Place = FVector::ZeroVector, int32 Side = 1)
		{
			FWarCommand Command;
			Command.Verb = Verb;
			Command.Subject = Subject;
			Command.What = What;
			Command.Number = Number;
			Command.Place = Place;
			return Match->Command(Side, Command);
		}

		FString Place(FName Type, const TArray<UWarUnit*>& Units, float X, float Y)
		{
			FWarCommand Command;
			Command.Verb = TEXT("place");
			Command.What = Type;
			Command.Units = TArray<TObjectPtr<UWarBody>>(Units);
			Command.Place = FVector(X, Y, 0.f);
			return Match->Command(1, Command);
		}

		UWarBuilding* Find(FName Type, int32 Side = 1) const
		{
			for (UWarBody* Body : Match->Bodies())
			{
				if (Body->Type == Type && Body->GetSide() == Side && Body->IsAlive() && Body->IsA<UWarBuilding>())
				{
					return Cast<UWarBuilding>(Body);
				}
			}
			return nullptr;
		}

		TArray<UWarUnit*> Units(FName Type, int32 Side = 1) const
		{
			TArray<UWarUnit*> Found;
			for (UWarBody* Body : Match->Bodies())
			{
				if (Body->Type == Type && Body->GetSide() == Side && Body->IsAlive() && Body->IsA<UWarUnit>())
				{
					Found.Add(Cast<UWarUnit>(Body));
				}
			}
			return Found;
		}

		FWarCost& Stock(int32 Side = 1) { return Match->Side(Side)->Stock; }
	};

	void Block(UWorld& World, const FVector& Middle, const FVector& Size)
	{
		AStaticMeshActor* Made = World.SpawnActor<AStaticMeshActor>(Middle, FRotator::ZeroRotator);
		Made->SetMobility(EComponentMobility::Movable);
		Made->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
		Made->SetActorScale3D(Size / 100.f);
	}
}

WAR_TEST(FWarPlanTest, "Buildings.Plan")
bool FWarPlanTest::RunTest(const FString&)
{
	const FWarBuildingPlan& Citadel = FWarBuildingPlan::Of(TEXT("citadel"));
	if (!TestEqual(TEXT("the Citadel has five levels"), Citadel.Levels.Num(), 5))
	{
		return false;
	}
	TestTrue(TEXT("the fifth: 1000 gold and 500 of each other in 120 s, 900 hits"), Citadel.At(5).Cost == FWarCost{1000, 500, 500, 500} && Citadel.At(5).Seconds == 120.f && Citadel.At(5).Hits == 900);
	TestTrue(TEXT("it is a base, 8 x 8 cells of which 60 are solid"), Citadel.bBase && Citadel.Size == FIntPoint(8, 8) && Citadel.Cells.Num() == 60);
	double Area = 0.0;
	for (const FBox2D& Each : Citadel.Blocks)
	{
		Area += Each.GetArea();
	}
	TestEqual(TEXT("its blocks cover the solid cells"), Area, 60.0 * War::BuildCell() * War::BuildCell());
	const FWarBuildingPlan& Armory = FWarBuildingPlan::Of(TEXT("armory"));
	TestTrue(TEXT("one level, 600 hits"), Armory.Levels.Num() == 1 && Armory.At(1).Hits == 600 && Armory.At(1).BaseLevel == 1 && !Armory.bBase);
	const FWarOffer* Infantry = Armory.Training(TEXT("dwarf-infantry"));
	TestTrue(TEXT("Infantry from the Armory: 50 gold 50 metal, 30 s, a Foundry"), Infantry && Infantry->Cost == FWarCost{50, 50, 0, 0} && Infantry->Seconds == 30.f && Infantry->Requires == TArray<FName>{TEXT("foundry")});
	TestTrue(TEXT("the Hero builds no tower"), !FWarBuildingPlan::Of(TEXT("tower")).bHeroBuilds && Armory.bHeroBuilds);
	TestTrue(TEXT("one titan a match"), Citadel.Training(TEXT("titan-dwarf")) && Citadel.Training(TEXT("titan-dwarf"))->Most == 1);
	return true;
}

WAR_TEST(FWarPlaceTest, "Buildings.Place")
bool FWarPlaceTest::RunTest(const FString&)
{
	FTown Town;
	const UWarBuildings& Rules = *Town.Buildings;
	const float Cell = War::BuildCell();
	TestTrue(TEXT("an even side snaps to a corner of the cells"), Rules.Snap(TEXT("citadel"), FVector(0.45f, 5.65f, 0.f) * Cell, 0).Equals(FVector(0.f, 6.f, 0.f) * Cell, 1.f));
	TestTrue(TEXT("an odd one to the middle of a cell; turning swaps them"), Rules.Snap(TEXT("foundry"), FVector(0.45f, 0.45f, 0.f) * Cell, 0).Equals(FVector(0.f, 0.5f, 0.f) * Cell, 1.f)
		&& Rules.Snap(TEXT("foundry"), FVector(0.45f, 0.45f, 0.f) * Cell, 2).Equals(FVector(0.5f, 0.f, 0.f) * Cell, 1.f));

	const auto Why = [&](FName Type, float X, float Y) { return Rules.WhyNotPlace(1, Type, FVector(X, Y, 0.f), 0); };
	TestEqual(TEXT("a Citadel on open ground"), Why(TEXT("citadel"), 0.f, 0.f), FString());
	TestTrue(TEXT("an Armory needs a Citadel"), Why(TEXT("armory"), 0.f, 0.f).Contains(TEXT("Citadel")));
	Town.Stock().Stone = 60;
	TestTrue(TEXT("says what is missing"), Why(TEXT("citadel"), 0.f, 0.f).Contains(TEXT("40 stone")));
	Town.Stock().Stone = 1000;
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	TestEqual(TEXT("with one it may"), Why(TEXT("armory"), 2000.f, 0.f), FString());
	TestTrue(TEXT("the Workshop needs level 2"), Why(TEXT("workshop"), 2000.f, 0.f).Contains(TEXT("level 2 Citadel")));
	TestTrue(TEXT("not on another building"), Why(TEXT("armory"), 6.f * Cell, 0.f).Contains(TEXT("way")));
	TestEqual(TEXT("wall to wall, no margin"), Why(TEXT("armory"), 7.f * Cell, 0.f), FString());
	Citadel->Built = 0.5f;
	TestFalse(TEXT("an unfinished Citadel opens nothing"), Rules.WhyNotBuild(1, TEXT("armory")).IsEmpty());
	Citadel->Built = 1.f;

	Town.Unit(TEXT("griffon"), 2, 3000.f, 0.f);
	TestFalse(TEXT("not on a unit"), Why(TEXT("armory"), 3000.f, 0.f).IsEmpty());
	Town.Unit(TEXT("dwarven-smith"), 1, 0.f, 3000.f);
	TestEqual(TEXT("its own builder steps aside"), Why(TEXT("armory"), 0.f, 3000.f), FString());
	Block(*Town.World, FVector(-3000.f, 300.f, 0.f), FVector(400.f, 400.f, 400.f));
	TestTrue(TEXT("not on a step in the ground"), Why(TEXT("armory"), -3000.f, 0.f).Contains(TEXT("level")));
	TestTrue(TEXT("one cell from the edge of the map"), Why(TEXT("armory"), 20000.f - 3.f * Cell, 5000.f).Contains(TEXT("map")) && Why(TEXT("armory"), 20000.f - 4.f * Cell, 5000.f).IsEmpty());
	TestFalse(TEXT("nobody knows it"), Why(TEXT("pyramid"), 5000.f, 5000.f).IsEmpty());
	return true;
}

WAR_TEST(FWarRoomTest, "Buildings.Room")
bool FWarRoomTest::RunTest(const FString&)
{
	// T585: a base takes the ground of its cells and no more. Its works stay clear of who stands beside it.
	FTown Town;
	const float Cell = War::BuildCell();
	const auto Why = [&](FName Type, float X, float Y) { return Town.Buildings->WhyNotPlace(1, Type, FVector(X, Y, 0.f) * Cell, 0); };
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	TestTrue(TEXT("alone its works go as far as they like"), Citadel->FreeForWorks() == FVector4f(0.f, 0.f, 0.f, 0.f));
	for (const float Side : {-1.f, 1.f})
	{
		TestEqual(TEXT("wall to wall beside it"), Why(TEXT("armory"), 0.f, Side * 7.f), FString());
		TestTrue(TEXT("not a cell nearer"), Why(TEXT("armory"), 0.f, Side * 6.f).Contains(TEXT("way")));
	}
	Town.Building(TEXT("armory"), 0.f, 8.f * Cell);
	UWarBuilding* Behind = Town.Building(TEXT("armory"), -9.f * Cell, 0.f);
	const FVector4f Free = Citadel->FreeForWorks() / Cell;
	TestTrue(FString::Printf(TEXT("then to where the neighbours begin: %s"), *Free.ToString()), Free.Equals(FVector4f(0.f, 6.f, 5.f, 0.f), 0.01f));
	Behind->Hurt(100000.f, nullptr);
	TestEqual(TEXT("a fallen one leaves its side free"), Citadel->FreeForWorks().Y, 0.f);
	const UWarBuilding* Aslant = Town.Buildings->SpawnBuilding(TEXT("citadel"), 1, FVector(0.f, -40.f * Cell, 0.f), 2, true);
	Town.Buildings->SpawnBuilding(TEXT("wall"), 1, FVector(0.f, -34.f * Cell, 0.f), 0, true);
	TestTrue(TEXT("as it looks itself: turned, +Y of the land is before it"), FMath::IsNearlyEqual(Aslant->FreeForWorks().X / Cell, 5.f, 0.01f) && Aslant->FreeForWorks().Z == 0.f);
	Town.World->GetSubsystem<UWarEconomy>()->SpawnMine(EWarResource::Gold, 1, FVector(0.f, -48.f * Cell, 0.f));
	TestTrue(TEXT("a mine counts too"), Aslant->FreeForWorks().Y > 4.f * Cell && Aslant->FreeForWorks().Y < 8.f * Cell);
	if (ARTSBuilding* Model = Cast<ARTSBuilding>(Citadel->GetOwner()))
	{
		Town.Do(TEXT("upgrade"), Citadel);
		Town.Run(1.f);
		TestTrue(TEXT("its model is told, in its own cm"), FMath::IsNearlyEqual(Model->GetFree().Z, 5.f * Cell / War::ModelScale(), 1.f));
		const TArray<float>& Told = CastChecked<UStaticMeshComponent>(Model->GetRootComponent())->GetCustomPrimitiveData().Data;
		TestTrue(TEXT("and its material"), Told.Num() > 8 && Told[7] == Model->GetFree().Z);
	}

	Town.Building(TEXT("armory"), 0.f, 40.f * Cell);
	TestTrue(TEXT("a corner its shape leaves open is not for another building"), Why(TEXT("armory"), 5.f, 45.f).Contains(TEXT("way")));
	TestEqual(TEXT("corner to corner is"), Why(TEXT("armory"), 6.f, 46.f), FString());

	Town.Building(TEXT("brewery"), 40.f * Cell, 0.5f * Cell); // 5 deep, and its vats reach past the front
	TestTrue(TEXT("not into a model that reaches past its cells"), Why(TEXT("armory"), 45.f, 0.f).Contains(TEXT("way")) && Why(TEXT("armory"), 46.f, 0.f).Contains(TEXT("way")));
	TestEqual(TEXT("behind it they may touch"), Why(TEXT("armory"), 35.f, 0.f), FString());
	return true;
}

WAR_TEST(FWarWorksTest, "Buildings.Works")
bool FWarWorksTest::RunTest(const FString&)
{
	// T569: what is seen of a finished level stays on the ground that is closed to others.
	constexpr double Over = 25.0; // cm of cloth and clay past a cell
	int32 Seen = 0;
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Each.Key);
		for (int32 Level = 1; Level <= Plan.Levels.Num(); ++Level)
		{
			const ARTSBuilding* Look = Cast<ARTSBuilding>(WarBuildingLook::ClassOf(Each.Key, Level)->GetDefaultObject());
			if (!Look || !Look->Finished)
			{
				continue;
			}
			FBox Box = Look->Finished->GetBoundingBox(); // without what is added for pieces that move
			Box.Max -= Look->Finished->GetPositiveBoundsExtension();
			Box.Min += Look->Finished->GetNegativeBoundsExtension();
			const FWarPlot Plot = Plan.Plot(FVector::ZeroVector, 0);
			const FBox2D Ground(Plot.Middle - Plot.Half - FVector2D(Over), Plot.Middle + Plot.Half + FVector2D(Over));
			const FVector2D Low = FVector2D(Box.Min) * War::ModelScale(), High = FVector2D(Box.Max) * War::ModelScale();
			TestTrue(FString::Printf(TEXT("%s %d: %s to %s"), *Each.Key.ToString(), Level, *Low.ToString(), *High.ToString()), Ground.IsInside(FBox2D(Low, High)));
			++Seen;
		}
	}
	if (!Seen)
	{
		AddWarning(TEXT("no models in Content: their size is not tested"));
	}
	return true;
}

WAR_TEST(FWarTurnTest, "Buildings.Turn")
bool FWarTurnTest::RunTest(const FString&)
{
	// T569: by 45 degrees.
	FTown Town;
	const float Cell = War::BuildCell();
	const UWarBuildings& Rules = *Town.Buildings;
	Town.Building(TEXT("citadel"), 0.f, -60.f * Cell);
	for (int32 Turns = 0; Turns < 8; ++Turns)
	{
		UWarBuilding* Made = Town.Buildings->SpawnBuilding(TEXT("foundry"), 1, FVector(-60.f + Turns * 15.f, 60.f, 0.f) * Cell, Turns, true);
		TestTrue(FString::Printf(TEXT("%d turns are %d degrees"), Turns, Turns * 45), FMath::Abs(FMath::FindDeltaAngleDegrees(Made->GetOwner()->GetActorRotation().Yaw, Turns * 45.0)) < 0.01 && Made->Turns() == Turns);
		const FVector Out = Rules.Exit(*Made, Made->Place() + FVector(10000.f, 0.f, 0.f));
		TestTrue(TEXT("who comes out stands beside it"), Made->DistanceTo(Out) > 30.f && FVector::Dist2D(Out, Made->Place()) < 8.f * Cell);
	}
	const auto Why = [&](FName Type, float X, float Y, int32 Turns) { return Rules.WhyNotPlace(1, Type, FVector(X, Y, 0.f) * Cell, Turns); };
	Town.Buildings->SpawnBuilding(TEXT("wall"), 1, FVector::ZeroVector, 1, true);
	TestEqual(TEXT("a wall goes on aslant"), Why(TEXT("wall"), 1.5f, 1.5f, 1), FString());
	TestTrue(TEXT("but not in itself"), Why(TEXT("wall"), 1.f, 1.f, 1).Contains(TEXT("way")));
	TestTrue(TEXT("a straight one meets its corner"), Why(TEXT("wall"), 2.f, 0.f, 0).Contains(TEXT("way")));
	TestEqual(TEXT("and stands beside it farther out"), Why(TEXT("wall"), 3.f, 0.f, 0), FString());
	TestEqual(TEXT("eight turns are none"), Why(TEXT("wall"), 3.f, 0.f, 8), FString());
	return true;
}

WAR_TEST(FWarBuildTest, "Buildings.Build")
bool FWarBuildTest::RunTest(const FString&)
{
	FTown Town;
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	UWarUnit* Soldier = Town.Unit(TEXT("dwarf-infantry"), 1, 0.f, 500.f);
	TestFalse(TEXT("a soldier builds nothing"), Town.Place(TEXT("citadel"), {Soldier}, 3000.f, 0.f).IsEmpty());
	TestEqual(TEXT("the Smith goes"), Town.Place(TEXT("citadel"), {Soldier, Smith}, 3000.f, 0.f), FString());
	Town.Run(1.f);
	TestTrue(TEXT("nothing is paid or built on the way"), Town.Stock().Gold == 1000 && !Town.Find(TEXT("citadel")));
	UWarBuilding* Site = nullptr;
	TestTrue(TEXT("he arrives"), Town.Until([&] { Site = Town.Find(TEXT("citadel")); return Site != nullptr; }, 20.f) > 0.f);
	if (!Site)
	{
		return false;
	}
	TestTrue(TEXT("and pays 100 gold and 100 stone"), Town.Stock() == FWarCost{900, 1000, 1000, 900});
	TestTrue(TEXT("he works inside, out of reach"), Smith->Inside() == Site && !Smith->IsOnMap() && Site->Builder == Smith && Smith->GetOwner()->IsHidden());
	Smith->Hurt(1000.f, nullptr);
	TestTrue(TEXT("safe there"), Smith->IsAlive());
	TestTrue(TEXT("a site begins with 1 hit"), Site->Hits < 5.f);
	UWarUnit* Second = Town.Unit(TEXT("dwarven-smith"), 1, 2000.f, 0.f);
	Town.Match->Click(1, {Second}, Site, Site->Place(), false);
	TestFalse(TEXT("one builder a site"), Second->Doing(EWarOrder::Build));

	// 60 s of the sheet; Building 13 saves 30%.
	Town.Until([&] { return Site->Built >= 0.26f; }, 20.f);
	TestTrue(FString::Printf(TEXT("131 hits at 26%%: %.1f"), Site->Hits), FMath::Abs(Site->Hits - 131.f) < 2.f);
	const float Rest = Town.Until([&] { return Site->IsFinished(); }, 60.f);
	TestTrue(FString::Printf(TEXT("the other 74%% of 42 s: %.2f"), Rest), FMath::Abs(Rest - 31.08f) < 0.3f);
	Town.Run(0.1f);
	TestEqual(TEXT("whole"), Site->Hits, 500.f);
	TestTrue(TEXT("he steps out beside it"), Smith->IsOnMap() && !Smith->GetOwner()->IsHidden() && !Smith->Now() && Site->DistanceTo(Smith->Place()) > 20.f && Site->DistanceTo(Smith->Place()) < 400.f);
	Town.Run(1.f);
	TestTrue(TEXT("on the ground"), Smith->Place().Z > 0.f && Smith->Place().Z < 200.f);

	UWarUnit* Hero = Town.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	TestTrue(TEXT("the Hero builds, but no tower"), Town.Buildings->CanBuild(*Hero, TEXT("citadel")) && !Town.Buildings->CanBuild(*Hero, TEXT("tower")) && Town.Buildings->CanBuild(*Smith, TEXT("tower")));
	TestEqual(TEXT("in the time of the sheet"), Town.Buildings->BuildSeconds(*Hero, TEXT("citadel")), 60.f);
	return true;
}

WAR_TEST(FWarArrivalTest, "Buildings.Arrival")
bool FWarArrivalTest::RunTest(const FString&)
{
	FTown Town;
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	TestEqual(TEXT("sent"), Town.Place(TEXT("citadel"), {Smith}, 3000.f, 0.f), FString());
	Town.Run(0.5f);
	Town.Building(TEXT("citadel"), 3000.f, 400.f, 2);
	Town.Until([&] { return !Smith->Now(); }, 30.f);
	TestTrue(TEXT("the spot was taken: nothing built, nothing paid, the player hears why"), !Town.Find(TEXT("citadel")) && Town.Stock().Gold == 1000 && Town.Told.Num() == 1);

	Town.Place(TEXT("citadel"), {Smith}, 0.f, 4000.f);
	Town.Stock().Gold = 0;
	Town.Until([&] { return !Smith->Now(); }, 30.f);
	TestTrue(TEXT("nor without the price"), !Town.Find(TEXT("citadel")) && Town.Told.Num() == 2 && Town.Told.Last().Contains(TEXT("gold")));
	return true;
}

WAR_TEST(FWarSiteTest, "Buildings.Site")
bool FWarSiteTest::RunTest(const FString&)
{
	FTown Town;
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	UWarBuilding* Site = Town.Building(TEXT("citadel"), 1500.f, 0.f, 1, false);
	Town.Run(3.f);
	TestTrue(TEXT("a site nobody began waits"), Site->IsAlive());
	Town.Match->Click(1, {Smith}, Site, Site->Place(), false);
	TestTrue(TEXT("a right click sends a builder to it"), Smith->Doing(EWarOrder::Build));
	Town.Until([&] { return Site->Built >= 0.5f; }, 60.f);
	TestEqual(TEXT("at no cost"), Town.Stock().Gold, 1000);
	TestEqual(TEXT("put out"), Town.Do(TEXT("leave"), Site), FString());
	const float Hits = Site->Hits;
	Town.Run(5.f);
	TestTrue(TEXT("he is out"), Smith->IsOnMap() && !Site->Builder);
	TestTrue(FString::Printf(TEXT("the empty site loses 1 hit a second and keeps its share: %.1f"), Hits - Site->Hits), FMath::Abs(Hits - Site->Hits - 5.f) < 0.3f && FMath::Abs(Site->Built - 0.5f) < 0.01f);

	UWarUnit* Hero = Town.Unit(TEXT("dwarf-hero"), 1, 500.f, 500.f);
	Town.Match->Click(1, {Hero}, Site, Site->Place(), false);
	Town.Until([&] { return Site->Builder == Hero; }, 20.f);
	const float Rest = Town.Until([&] { return Site->IsFinished(); }, 60.f);
	TestTrue(FString::Printf(TEXT("the Hero does the other half in 30 s: %.2f"), Rest), FMath::Abs(Rest - 30.f) < 0.5f);
	TestTrue(FString::Printf(TEXT("the lost hits stay lost: %.1f"), Site->Hits), Site->Hits < 498.f && Site->Hits > 480.f);

	// Another order takes the builder out early.
	UWarBuilding* Next = Town.Building(TEXT("armory"), 1500.f, 3000.f, 1, false);
	Town.Match->Click(1, {Smith}, Next, Next->Place(), false);
	Town.Until([&] { return Next->Built > 0.1f; }, 60.f);
	FWarOrder Move;
	Move.Place = FVector(4000.f, 3000.f, 0.f); // ahead of its gate: this world has no nav mesh to lead him round
	Town.Match->Order(1, {Smith}, Move, false);
	const float Off = Town.Until([&] { return Next->DistanceTo(Smith->Place()) > 100.f; }, 6.f);
	TestTrue(FString::Printf(TEXT("he walks away: %.1f s"), Off), Off >= 0.f && Smith->IsOnMap() && !Next->Builder);

	// The site falls: he comes out alive.
	Town.Match->Click(1, {Smith}, Next, Next->Place(), false);
	Town.Until([&] { return Next->Builder == Smith; }, 60.f);
	Next->Hurt(10000.f, nullptr);
	Town.Run(0.2f);
	TestTrue(TEXT("alive when the site falls"), Smith->IsAlive() && Smith->IsOnMap() && Smith->Hits == 50.f);
	return true;
}

WAR_TEST(FWarTrainTest, "Buildings.Train")
bool FWarTrainTest::RunTest(const FString&)
{
	FTown Town;
	Town.Building(TEXT("citadel"), 0.f, 0.f);
	UWarBuilding* Armory = Town.Building(TEXT("armory"), 3000.f, 0.f);
	Town.Run(0.1f);
	const UWarBuildings& Rules = *Town.Buildings;
	TestTrue(TEXT("Infantry needs a Foundry"), Rules.WhyNotTrain(*Armory, TEXT("dwarf-infantry")).Contains(TEXT("Foundry")));
	TestTrue(TEXT("the Crossbow a Workshop"), Rules.WhyNotTrain(*Armory, TEXT("dwarf-crossbow")).Contains(TEXT("Workshop")));
	TestFalse(TEXT("no Smith here"), Rules.WhyNotTrain(*Armory, TEXT("dwarven-smith")).IsEmpty());
	TestFalse(TEXT("the enemy commands it not"), Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"), 0, FVector::ZeroVector, 2).IsEmpty());

	TestEqual(TEXT("a Runner"), Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner")), FString());
	TestEqual(TEXT("paid when queued"), Town.Stock().Gold, 960);
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"));
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"));
	const float First = Town.Until([&] { return Town.Units(TEXT("dwarf-runner")).Num() == 1; }, 40.f);
	TestTrue(FString::Printf(TEXT("in 25 s: %.2f"), First), FMath::Abs(First - 25.f) < 0.2f);
	if (First < 0.f)
	{
		return false;
	}
	UWarUnit* Runner = Town.Units(TEXT("dwarf-runner"))[0];
	TestTrue(TEXT("beside the building"), Armory->DistanceTo(Runner->Place()) > 20.f && Armory->DistanceTo(Runner->Place()) < 400.f);
	TestTrue(TEXT("one is in work, one waits"), Armory->Queue.Num() == 2);

	Town.Run(10.f);
	TestEqual(TEXT("the one in work can be taken out"), Town.Do(TEXT("cancel"), Armory, NAME_None, 0), FString());
	TestEqual(TEXT("its whole price comes back"), Town.Stock().Gold, 920);
	TestEqual(TEXT("where new ones go"), Town.Do(TEXT("rally"), Armory, NAME_None, 0, FVector(5000.f, 1000.f, 0.f)), FString());
	const float Second = Town.Until([&] { return Town.Units(TEXT("dwarf-runner")).Num() == 2; }, 40.f);
	TestTrue(FString::Printf(TEXT("the next starts from nothing: %.2f"), Second), FMath::Abs(Second - 25.f) < 0.2f);
	Town.Run(8.f);
	TestTrue(TEXT("and walks to the flag"), FVector::Dist2D(Town.Units(TEXT("dwarf-runner")).Last()->Place(), FVector(5000.f, 1000.f, 0.f)) < 100.f);

	UWarBuilding* Foundry = Town.Building(TEXT("foundry"), 0.f, 3000.f);
	TestEqual(TEXT("now Infantry"), Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner")) + Town.Do(TEXT("train"), Armory, TEXT("dwarf-infantry")) + Town.Do(TEXT("train"), Foundry, TEXT("dwarven-smith")), FString());
	Town.Run(0.1f);
	const int32 Metal = Town.Stock().Metal;
	Foundry->Hurt(10000.f, nullptr);
	TestTrue(TEXT("the queue of the lost building is lost"), Foundry->Queue.IsEmpty()); // asked now: later its rubble is gone, and it with it
	Town.Until([&] { return Armory->Queue.IsEmpty(); }, 40.f);
	TestTrue(TEXT("a lost Foundry drops the Infantry that waited, and pays it back"), Town.Units(TEXT("dwarf-infantry")).IsEmpty() && Town.Stock().Metal == Metal + 50);
	TestTrue(TEXT("and nobody comes out of it"), Town.Units(TEXT("dwarven-smith")).IsEmpty());

	UWarBuilding* Site = Town.Building(TEXT("armory"), 3000.f, 3000.f, 1, false);
	TestEqual(TEXT("a site takes orders"), Town.Do(TEXT("train"), Site, TEXT("dwarf-runner")), FString());
	Town.Run(30.f);
	TestTrue(TEXT("but does not work"), Site->Queue.Num() == 1 && Site->Queue[0].Done == 0.f);
	Town.Stock().Gold = 39;
	TestTrue(TEXT("a Runner costs 40"), Rules.WhyNotTrain(*Armory, TEXT("dwarf-runner")).Contains(TEXT("1 gold")));
	return true;
}

WAR_TEST(FWarMerchantTest, "Buildings.Merchant")
bool FWarMerchantTest::RunTest(const FString&)
{
	FTown Town;
	const UWarBuildings& Rules = *Town.Buildings;
	const FWarCost Whole = {100, 50, 1, 0};
	TestTrue(TEXT("100% without a hero"), Rules.Price(1, Whole) == Whole);
	UWarUnit* Dwarf = Town.Unit(TEXT("dwarf-hero"), 1, 0.f, 9000.f);
	TestTrue(TEXT("Merchant 10: the same"), Rules.Price(1, Whole) == Whole);
	Dwarf->Hurt(100000.f, nullptr);
	UWarUnit* Dear = Town.Unit(TEXT("minatour-hero"), 1, 0.f, 9000.f);
	TestTrue(TEXT("Merchant 8: 105%, cut to whole numbers"), Rules.Price(1, Whole) == FWarCost{105, 52, 1, 0});
	Town.Unit(TEXT("undead-hero"), 2, 3000.f, 9000.f);
	TestTrue(TEXT("Merchant 11: 98%, at least 1"), Rules.Price(2, Whole) == FWarCost{98, 49, 1, 0});

	// What is asked, shown and paid is the same everywhere.
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	Town.Stock() = {104, 1000, 1000, 1000};
	TestTrue(TEXT("a Citadel for 105"), Rules.WhyNotBuild(1, TEXT("citadel")).Contains(TEXT("1 gold")));
	Town.Stock().Gold = 1000;
	Town.Place(TEXT("citadel"), {Smith}, 1500.f, 0.f);
	Town.Until([&] { return Town.Find(TEXT("citadel")) != nullptr; }, 20.f);
	TestTrue(TEXT("paid on the ground"), Town.Stock() == FWarCost{895, 1000, 1000, 895});
	UWarBuilding* Citadel = Town.Find(TEXT("citadel"));
	if (!Citadel)
	{
		return false;
	}
	Citadel->Builder = nullptr;
	Citadel->Built = 1.f;
	Citadel->Hits = Citadel->MaxHits;
	UWarBuilding* Armory = Town.Building(TEXT("armory"), 5000.f, 0.f);
	UWarBuilding* Foundry = Town.Building(TEXT("foundry"), 5000.f, 3000.f);
	Town.Run(0.1f);

	const auto Pays = [&](const TCHAR* What, const FWarCost& Sheet, TFunctionRef<FString()> Do)
	{
		Town.Stock() = {5000, 5000, 5000, 5000};
		const FString Why = Do();
		FWarCost Left = {5000, 5000, 5000, 5000};
		const FWarCost Price = Rules.Price(1, Sheet);
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			Left[EWarResource(Index)] -= Price[EWarResource(Index)];
		}
		TestTrue(FString::Printf(TEXT("%s %s"), What, *Why), Why.IsEmpty() && !(Price == Sheet) && Town.Stock() == Left);
	};
	Pays(TEXT("a unit"), Armory->Plan().Training(TEXT("dwarf-runner"))->Cost, [&] { return Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner")); });
	Dear->Hurt(100000.f, nullptr);
	TestEqual(TEXT("what is taken out pays back what was paid"), Town.Do(TEXT("cancel"), Armory, NAME_None, 0), FString());
	TestTrue(TEXT("though he is dead"), Town.Stock() == FWarCost{5000, 5000, 5000, 5000});
	Town.Unit(TEXT("minatour-hero"), 1, 0.f, 9000.f);
	Pays(TEXT("a research"), Foundry->Plan().Research(TEXT("weaponsmith-1"))->Cost, [&] { return Town.Do(TEXT("research"), Foundry, TEXT("weaponsmith-1")); });
	Pays(TEXT("a level"), Citadel->Plan().At(2).Cost, [&] { return Town.Do(TEXT("upgrade"), Citadel); });
	Pays(TEXT("one that repeats"), Armory->Plan().Training(TEXT("dwarf-runner"))->Cost, [&]
	{
		const FString Why = Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"), 1);
		Town.Run(0.05f);
		return Why;
	});
	Citadel->Hits = Citadel->MaxHits * 0.5f;
	TestTrue(TEXT("a repair does not change"), Rules.RepairPrice(*Citadel, false) == FWarCost{25, 0, 0, 25});
	return true;
}

WAR_TEST(FWarRepeatTest, "Buildings.Repeat")
bool FWarRepeatTest::RunTest(const FString&)
{
	FTown Town;
	Town.Building(TEXT("citadel"), 0.f, 0.f);
	Town.Building(TEXT("foundry"), 0.f, 3000.f);
	UWarBuilding* Armory = Town.Building(TEXT("armory"), 3000.f, 0.f);
	TArray<FName> Came;
	Town.Match->OnAdded.AddLambda([&](UWarBody& Body) { Came.Add(Body.Type); });
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"), 1);
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-infantry"), 1);
	TestTrue(TEXT("a mark costs nothing"), Town.Stock().Gold == 1000 && Armory->Repeats.Num() == 2);
	Town.Run(0.1f);
	TestEqual(TEXT("the one that starts is paid"), Town.Stock().Gold, 960);
	Town.Until([&] { return Came.Num() == 4; }, 130.f);
	TestTrue(TEXT("in turn"), Came == TArray<FName>{TEXT("dwarf-runner"), TEXT("dwarf-infantry"), TEXT("dwarf-runner"), TEXT("dwarf-infantry")});
	Town.Run(0.1f); // the fifth begins
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-infantry"), 1);
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"), 1);
	Town.Run(60.f);
	TestTrue(TEXT("marks taken off: the one in work comes, no more"), Came.Num() == 5 && Armory->Queue.IsEmpty());
	Town.Stock().Gold = 10;
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"), 1);
	Town.Run(1.f);
	TestTrue(TEXT("waits for the price"), Armory->Queue.IsEmpty());
	Town.Stock().Gold = 40;
	Town.Run(0.1f);
	TestTrue(TEXT("and goes on by itself"), Armory->Queue.Num() == 1 && Town.Stock().Gold == 0);
	return true;
}

WAR_TEST(FWarLevelsTest, "Buildings.Levels")
bool FWarLevelsTest::RunTest(const FString&)
{
	FTown Town;
	UWarBuildings& Rules = *Town.Buildings;
	TestEqual(TEXT("no base"), Rules.BaseLevel(1), 0);
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	TestEqual(TEXT("level 1"), Rules.BaseLevel(1), 1);
	TestEqual(TEXT("the next"), Town.Do(TEXT("upgrade"), Citadel), FString());
	TestTrue(TEXT("300 gold and 100 stone"), Town.Stock() == FWarCost{700, 1000, 1000, 900});
	TestFalse(TEXT("one level at a time"), Rules.WhyNotUpgrade(*Citadel).IsEmpty());
	const float Time = Town.Until([&] { return Citadel->Level == 2; }, 70.f);
	TestTrue(FString::Printf(TEXT("in 60 s: %.2f"), Time), FMath::Abs(Time - 60.f) < 0.2f);
	TestTrue(TEXT("600 hits"), Citadel->Hits == 600.f && Citadel->MaxHits == 600.f && Rules.BaseLevel(1) == 2);
	TestEqual(TEXT("opens the Workshop"), Rules.WhyNotBuild(1, TEXT("workshop")), FString());
	UWarBuilding* Armory = Town.Building(TEXT("armory"), 3000.f, 0.f);
	TestFalse(TEXT("an Armory has one level"), Rules.WhyNotUpgrade(*Armory).IsEmpty());
	Town.Building(TEXT("workshop"), 3000.f, 3000.f);
	TestEqual(TEXT("and with it the Crossbow"), Rules.WhyNotTrain(*Armory, TEXT("dwarf-crossbow")), FString());
	Citadel->Level = 5;
	TestTrue(TEXT("nothing above 5"), !Rules.WhyNotUpgrade(*Citadel).IsEmpty());

	Town.Stock() = {5000, 5000, 5000, 5000};
	Town.Run(0.1f);
	TestEqual(TEXT("a titan"), Rules.WhyNotTrain(*Citadel, TEXT("titan-dwarf")), FString());
	Town.Do(TEXT("train"), Citadel, TEXT("titan-dwarf"));
	TestFalse(TEXT("only one"), Rules.WhyNotTrain(*Citadel, TEXT("titan-dwarf")).IsEmpty());
	return true;
}

WAR_TEST(FWarResearchTest, "Buildings.Research")
bool FWarResearchTest::RunTest(const FString&)
{
	FTown Town;
	UWarBuildings& Rules = *Town.Buildings;
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	UWarUnit* Runner = Town.Unit(TEXT("dwarf-runner"), 1, 2000.f, 0.f);
	TestTrue(TEXT("the second needs the first"), Rules.WhyNotResearch(*Citadel, TEXT("royal-messenger")).Contains(TEXT("Palace Messenger")));
	TestEqual(TEXT("the first"), Town.Do(TEXT("research"), Citadel, TEXT("palace-messenger")), FString());
	TestEqual(TEXT("120 gold"), Town.Stock().Gold, 880);
	UWarBuilding* Other = Town.Building(TEXT("citadel"), 0.f, 4000.f);
	TestFalse(TEXT("once a side"), Rules.WhyNotResearch(*Other, TEXT("palace-messenger")).IsEmpty());
	Town.Run(59.f);
	TestTrue(TEXT("60 s"), Town.Match->Side(1)->Known.IsEmpty());
	Town.Run(1.2f);
	TestTrue(TEXT("known"), Town.Match->Side(1)->Known.Contains(TEXT("palace-messenger")));
	TestEqual(TEXT("speed 8 and 3"), Runner->Speed(), WarPace(11.f));
	TestEqual(TEXT("and those that come later"), Town.Unit(TEXT("dwarf-runner"), 1, 2000.f, 500.f)->Speed(), WarPace(11.f));
	TestEqual(TEXT("not the enemy"), Town.Unit(TEXT("dwarf-runner"), 2, 2000.f, 900.f)->Speed(), WarPace(8.f));
	TestTrue(TEXT("Royal Messenger needs level 3"), Rules.WhyNotResearch(*Citadel, TEXT("royal-messenger")).Contains(TEXT("level 3 Citadel")));

	UWarUnit* Infantry = Town.Unit(TEXT("dwarf-infantry"), 1, 3000.f, 0.f);
	UWarUnit* Crossbow = Town.Unit(TEXT("dwarf-crossbow"), 1, 3000.f, 500.f);
	Town.Match->Side(1)->Known.Append({TEXT("weaponsmith-1"), TEXT("weaponsmith-2"), TEXT("armorer-1"), TEXT("bowyer"), TEXT("income-1"), TEXT("income-2"), TEXT("income-3")});
	TestTrue(TEXT("Weaponsmith II: 10 in all, not for missiles"), Rules.Learned(1, TEXT("damage"), Infantry) == 10.0 && Rules.Learned(1, TEXT("damage"), Crossbow) == 0.0);
	TestTrue(TEXT("Armorer for all, Bowyer for one"), Rules.Learned(1, TEXT("armor"), Crossbow) == 1.0 && Rules.Learned(1, TEXT("range"), Crossbow) == 2.0 && Rules.Learned(1, TEXT("range"), Infantry) == 0.0);
	TestEqual(TEXT("Income III: 4 in all"), Rules.Learned(1, TEXT("income"), nullptr, TEXT("mines")), 4.0);

	// Engineering: 25% more hits, 25% less time.
	Citadel->Level = 4;
	UWarBuilding* College = Town.Building(TEXT("college"), 4000.f, 4000.f);
	Citadel->Hurt(250.f, nullptr);
	Town.Do(TEXT("research"), College, TEXT("engineering"));
	Town.Run(60.2f);
	TestTrue(FString::Printf(TEXT("the College has 937.5 hits: %.1f"), College->MaxHits), College->Hits == 937.5f && College->MaxHits == 937.5f);
	TestTrue(TEXT("the wounded keep their share"), FMath::IsNearlyEqual(Citadel->Hits / Citadel->MaxHits, 0.5f, 0.001f));
	TestEqual(TEXT("new ones too"), Town.Building(TEXT("armory"), 8000.f, 0.f)->MaxHits, 750.f);
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 0.f, 8000.f);
	TestTrue(TEXT("a Smith: 60 x 0.7 x 0.75 s"), FMath::IsNearlyEqual(Town.Buildings->BuildSeconds(*Smith, TEXT("citadel")), 31.5f, 0.01f));
	return true;
}

WAR_TEST(FWarArmyTest, "Buildings.Army")
bool FWarArmyTest::RunTest(const FString&)
{
	FTown Town;
	AWarSide& Side = *Town.Match->Side(1);
	UWarUnit* Hero = Town.Unit(TEXT("dwarf-hero"), 1, -2000.f, 0.f);
	Town.Run(0.1f);
	TestTrue(TEXT("a hero of Command 10 gives 7, half more than his 5, and takes none"), Side.ArmyLimit == 7 && Side.ArmyUsed == 0);
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	UWarBuilding* Armory = Town.Building(TEXT("armory"), 3000.f, 0.f);
	Town.Building(TEXT("wall"), 3000.f, 3000.f);
	Town.Building(TEXT("foundry"), 0.f, 3000.f, 1, false);
	Town.Run(0.1f);
	TestEqual(TEXT("Citadel 5, Armory 2, a wall and a site nothing: 12 and half more"), Side.ArmyLimit, 18);
	UWarBuilding* Second = Town.Building(TEXT("citadel"), 0.f, 6000.f);
	Citadel->Level = 5;
	Town.Run(0.1f);
	TestEqual(TEXT("level 5 gives 30, another Citadel 2: 39 and half more, rounded down once"), Side.ArmyLimit, 58);
	Second->Hurt(10000.f, nullptr);
	Citadel->Level = 1;
	Hero->Hurt(1000.f, nullptr);
	Town.Run(0.1f);
	TestEqual(TEXT("without him 10"), Side.ArmyLimit, 10);
	{
		FTown Alone; // the WBC2 numbers 5, 10, 15, 20, 30, and half more (owner, 2027-01-01)
		UWarBuilding* Seat = Alone.Building(TEXT("citadel"), 0.f, 0.f);
		const int32 Gives[] = {7, 15, 22, 30, 45};
		for (int32 Level = 1; Level <= 5; ++Level)
		{
			Seat->Level = Level;
			Alone.Run(0.1f);
			TestEqual(FString::Printf(TEXT("a Citadel of level %d by itself"), Level), Alone.Match->Side(1)->ArmyLimit, Gives[Level - 1]);
		}
		Alone.Building(TEXT("armory"), 3000.f, 0.f);
		Alone.Building(TEXT("foundry"), 0.f, 3000.f);
		Alone.Run(0.1f);
		TestEqual(TEXT("two other buildings 6"), Alone.Match->Side(1)->ArmyLimit, 51);
	}

	for (int32 Index = 0; Index < 8; ++Index)
	{
		Town.Unit(TEXT("dwarf-infantry"), 1, -3000.f, Index * 150.f);
	}
	Town.Run(0.1f);
	TestEqual(TEXT("two fit"), Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner")) + Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner")), FString());
	TestEqual(TEXT("those in the queue count at once"), Side.ArmyUsed, 10);
	TestTrue(TEXT("no third"), Town.Buildings->WhyNotTrain(*Armory, TEXT("dwarf-runner")).Contains(TEXT("army")));
	Town.Run(1.f); // one is in work now; what waits for a lost Citadel is dropped only when its turn comes
	Citadel->Hurt(10000.f, nullptr);
	Town.Run(40.f);
	TestTrue(TEXT("a finished one waits inside while there is no room"), Town.Units(TEXT("dwarf-runner")).IsEmpty() && Armory->Queue.Num() == 2 && Town.Told.Num() == 1);
	Town.Building(TEXT("citadel"), 0.f, 0.f);
	Town.Run(0.2f);
	TestTrue(TEXT("and comes out when there is"), Town.Units(TEXT("dwarf-runner")).Num() == 1);
	return true;
}

WAR_TEST(FWarRepairTest, "Buildings.Repair")
bool FWarRepairTest::RunTest(const FString&)
{
	FTown Town;
	UWarBuildings& Rules = *Town.Buildings;
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	TestFalse(TEXT("nothing to mend"), Rules.WhyNotRepair(*Citadel, false).IsEmpty());
	Citadel->Hurt(10.f, nullptr);
	TestTrue(TEXT("at least 5 of what it is made of"), Rules.RepairPrice(*Citadel, false) == FWarCost{5, 0, 0, 5});
	Citadel->Hurt(240.f, nullptr);
	TestTrue(TEXT("half missing: a quarter of the price"), Rules.RepairPrice(*Citadel, false) == FWarCost{25, 0, 0, 25});
	TestTrue(TEXT("fast costs double"), Rules.RepairPrice(*Citadel, true) == FWarCost{50, 0, 0, 50});
	TestEqual(TEXT("begins"), Town.Do(TEXT("repair"), Citadel), FString());
	TestEqual(TEXT("paid"), Town.Stock().Gold, 975);
	Town.Run(45.f);
	TestTrue(FString::Printf(TEXT("half of it after 45 s: %.1f"), Citadel->Hits), FMath::Abs(Citadel->Hits - 375.f) < 1.f);
	TestFalse(TEXT("one repair at a time"), Rules.WhyNotRepair(*Citadel, true).IsEmpty());
	Citadel->Hurt(100.f, nullptr);
	Town.Run(46.f);
	TestTrue(FString::Printf(TEXT("new damage is not covered: %.1f"), Citadel->Hits), FMath::Abs(Citadel->Hits - 400.f) < 1.f);
	Town.Do(TEXT("repair"), Citadel, NAME_None, 1);
	Town.Run(45.2f);
	TestTrue(TEXT("the fast one takes 45 s"), FMath::Abs(Citadel->Hits - 500.f) < 0.1f);

	Citadel->Hurt(250.f, nullptr);
	Town.Match->Side(1)->Known.Add(TEXT("masonry"));
	TestTrue(TEXT("Masonry halves it"), Rules.RepairPrice(*Citadel, false) == FWarCost{13, 0, 0, 13});
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 2000.f, 0.f);
	Town.Match->Click(1, {Smith}, Citadel, Citadel->Place(), false);
	TestTrue(TEXT("a right click of a builder orders it too"), Smith->Doing(EWarOrder::Repair));
	Town.Until([&] { return !Smith->Now(); }, 20.f);
	TestTrue(TEXT("on arrival"), Citadel->RepairLeft > 0.f);
	return true;
}

WAR_TEST(FWarFallTest, "Buildings.Fall")
bool FWarFallTest::RunTest(const FString&)
{
	FTown Town;
	Town.Building(TEXT("citadel"), 0.f, 0.f);
	UWarBuilding* Armory = Town.Building(TEXT("armory"), 3000.f, 0.f);
	Town.Run(0.1f);
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"));
	Town.Do(TEXT("train"), Armory, TEXT("dwarf-runner"));
	Armory->SetSide(2);
	TestTrue(TEXT("taken: the work stops and its price goes to the new owner"), Armory->Queue.IsEmpty() && Town.Stock(2).Gold == 1080 && Town.Stock().Gold == 920);
	TestFalse(TEXT("nobody razes what is not his"), Town.Do(TEXT("raze"), Armory).IsEmpty());
	Armory->SetSide(1);
	TestEqual(TEXT("his own he may"), Town.Do(TEXT("raze"), Armory), FString());
	TestTrue(TEXT("nothing is paid back"), !Armory->IsAlive() && Town.Stock().Gold == 920);
	TestEqual(TEXT("the rubble is in nobody's way"), Town.Buildings->WhyNotPlace(1, TEXT("armory"), FVector(3000.f, 0.f, 0.f), 0), FString());
	Town.Run(21.f);
	TestEqual(TEXT("then it is gone"), Town.Match->Bodies().Num(), 1);
	return true;
}

WAR_TEST(FWarRuinsTest, "Buildings.Ruins")
bool FWarRuinsTest::RunTest(const FString&)
{
	FTown Town;
	const auto Newest = [&]
	{
		AWarRuins* Last = nullptr;
		for (TActorIterator<AWarRuins> It(Town.World); It; ++It) { Last = *It; }
		return Last;
	};
	// One with a model, one that may be a stand-in still (T452).
	for (const TCHAR* Type : {TEXT("armory"), TEXT("brewery")})
	{
		UWarBuilding* Building = Town.Building(Type, 3000.f, 0.f);
		Town.Run(0.1f);
		const ARTSBuilding* Model = Cast<ARTSBuilding>(Building->GetOwner());
		const UStaticMesh* Whole = Model ? Model->Finished.Get() : nullptr;
		Building->Hurt(100000.f, nullptr);
		AWarRuins* Ruins = Newest();
		if (!TestNotNull(TEXT("a destroyed building leaves its ruins"), Ruins))
		{
			return false;
		}
		int32 Seen = 0, Same = 0;
		Building->GetOwner()->ForEachComponent<UPrimitiveComponent>(false, [&](UPrimitiveComponent* Each) { Seen += Each->IsVisible(); });
		TestEqual(TEXT("itself it is not seen any more"), Seen, 0);
		TArray<UStaticMeshComponent*> Parts;
		Ruins->GetComponents(Parts);
		for (const UStaticMeshComponent* Each : Parts) { Same += Whole && Each->GetStaticMesh() == Whole; }
		TestTrue(TEXT("it comes down as it stood"), Ruins->IsFalling() && Parts.Num() > 1 && (!Whole || Same == 1));
		const UStaticMesh* Broken = Ruins->Walls()->GetStaticMesh();
		TestTrue(TEXT("onto its own broken walls"), Broken && (!Model || Broken == Model->Rubble));
		const FVector Wide = Ruins->Walls()->Bounds.BoxExtent * 2.0;
		const FIntPoint Cells = Building->Plan().Size;
		TestTrue(FString::Printf(TEXT("which lie on its footprint: %s"), *Wide.ToString()), Wide.X < (Cells.X + 1.5) * War::BuildCell() && Wide.Y < (Cells.Y + 1.5) * War::BuildCell());
		Town.Run(2.f);
		Seen = 0;
		for (const UStaticMeshComponent* Each : Parts) { Seen += Each->IsVisible(); }
		TestTrue(TEXT("after two seconds only they are left"), !Ruins->IsFalling() && Seen == 1 && Ruins->Walls()->IsVisible());
		Town.Run(20.f);
		TestNull(TEXT("and in the end nothing"), Newest());
	}
	return true;
}

WAR_TEST(FWarOpeningTest, "Buildings.Opening")
bool FWarOpeningTest::RunTest(const FString&)
{
	// The first minutes of a match: 300 of each, a Hero and a Smith (T248, 16).
	FTown Town;
	Town.Stock() = {300, 300, 300, 300};
	UWarUnit* Hero = Town.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 250.f, 0.f);
	TestEqual(TEXT("a Citadel"), Town.Place(TEXT("citadel"), {Hero, Smith}, 2000.f, 0.f), FString());
	TestTrue(TEXT("the nearest goes"), Smith->Doing(EWarOrder::Build) && !Hero->Now());
	Town.Until([&] { return Town.Buildings->BaseLevel(1) == 1; }, 70.f);
	TestEqual(TEXT("an Armory and a Foundry"), Town.Place(TEXT("armory"), {Hero}, 2000.f, 3000.f) + Town.Place(TEXT("foundry"), {Smith}, 4000.f, 0.f), FString());
	Town.Until([&] { return Town.Buildings->HasFinished(1, TEXT("armory")) && Town.Buildings->HasFinished(1, TEXT("foundry")); }, 90.f);
	TestTrue(TEXT("nothing left"), Town.Stock() == FWarCost{0, 300, 300, 0});
	Town.Stock() = {200, 200, 200, 200};
	TestEqual(TEXT("Infantry, a Smith and a Ballista"), Town.Do(TEXT("train"), Town.Find(TEXT("armory")), TEXT("dwarf-infantry")) + Town.Do(TEXT("train"), Town.Find(TEXT("foundry")), TEXT("dwarven-smith"))
		+ Town.Do(TEXT("train"), Town.Find(TEXT("foundry")), TEXT("ballista")), FString());
	Town.Run(36.f);
	TestTrue(TEXT("both came"), Town.Units(TEXT("dwarf-infantry")).Num() == 1 && Town.Units(TEXT("dwarven-smith")).Num() == 2);
	return true;
}

WAR_TEST(FWarLookTest, "Buildings.Look")
bool FWarLookTest::RunTest(const FString&)
{
	FTown Town;
	TSet<FString> Outlines;
	int32 Index = 0, Plains = 0;
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Each.Key);
		UWarBuilding* Building = Town.Building(Each.Key, -15000.f + 2400.f * Index++, 0.f);
		AWarPlainBuilding* Plain = Cast<AWarPlainBuilding>(Building->GetOwner());
		if (!Plain || Plain->HasModel())
		{
			continue; // it has a model
		}
		++Plains;
		const FBox Box = Plain->GetComponentsBoundingBox(true);
		TestTrue(Each.Key.ToString() + TEXT(" fills its footprint and no more"), Box.GetSize().X <= Plan.Size.X * War::BuildCell() + 10.f && Box.GetSize().Y <= Plan.Size.Y * War::BuildCell() + 10.f && Box.GetSize().Y >= Plan.Size.Y * War::BuildCell() * 0.5f);
		FBox Shown(ForceInit);
		FString Outline;
		Plain->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Part)
		{
			Shown += Part->Bounds.GetBox();
			Outline += Part->GetStaticMesh()->GetName() + Part->GetRelativeScale3D().ToCompactString();
		});
		Outlines.Add(Outline);
		Building->Built = 0.5f;
		Building->Show();
		FBox Half(ForceInit);
		Plain->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Part) { Half += Part->Bounds.GetBox(); });
		TestTrue(FString::Printf(TEXT("%s stands half as high at half: %.0f of %.0f"), *Each.Key.ToString(), Half.Max.Z, Shown.Max.Z), FMath::IsNearlyEqual(Half.Max.Z, Shown.Max.Z * 0.5, 5.0));
	}
	TestEqual(TEXT("no two look the same"), Outlines.Num(), Plains);

	UWarBuilding* Citadel = Town.Find(TEXT("citadel"));
	if (ARTSBuilding* Model = Cast<ARTSBuilding>(Citadel->GetOwner()))
	{
		Citadel->Built = 0.4f;
		Citadel->Show();
		TestEqual(TEXT("the model of the Citadel follows the work"), Model->Progress, 0.4f);
		TestFalse(TEXT("and does not run by itself"), Model->bBuilding);
	}
	else
	{
		AddWarning(TEXT("no BP_Citadel in Content: its look is not tested"));
	}
	return true;
}

WAR_TEST(FWarBuildingWayTest, "Buildings.Way")
bool FWarBuildingWayTest::RunTest(const FString&)
{
	FTown Town;
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Town.World);
	AWarTestNavBounds* Land = Town.World->SpawnActor<AWarTestNavBounds>();
	Nav->OnNavigationBoundsUpdated(Land);
	const auto Settle = [&]
	{
		Town.Run(0.1f);
		Town.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
	};
	Settle();
	const ARecastNavMesh* Mesh = Cast<ARecastNavMesh>(Nav->GetDefaultNavDataInstance());
	if (!TestTrue(TEXT("the world has a nav mesh that can change in play"), Mesh && Mesh->GetNavMeshBounds().IsValid && Mesh->GetRuntimeGenerationMode() == ERuntimeGenerationType::Dynamic))
	{
		return false;
	}
	const auto OnMesh = [&](float X, float Y)
	{
		FNavLocation Near;
		return Nav->ProjectPointToNavigation(FVector(X, Y, 0.f), Near, FVector(40.f, 40.f, 200.f));
	};
	TestTrue(TEXT("open ground"), OnMesh(0.f, 0.f));
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	Settle();
	TestFalse(TEXT("a building takes its ground out of the mesh"), OnMesh(0.f, 0.f));
	TestEqual(TEXT("wall to wall it may be built, mesh or not"), Town.Buildings->WhyNotPlace(1, TEXT("armory"), FVector(7.f * War::BuildCell(), 0.f, 0.f), 0), FString());

	UWarUnit* Runner = Town.Unit(TEXT("dwarf-runner"), 1, -2000.f, 0.f);
	FWarOrder Move;
	Move.Place = FVector(2000.f, 0.f, 0.f);
	Town.Match->Order(1, {Runner}, Move, false);
	bool bTouched = false;
	Town.Run(1.f);
	const URTSUnitMovement* Army = Town.World->GetSubsystem<URTSUnitMovement>();
	TestTrue(TEXT("on a nav mesh a unit takes its own steps, and the engine sleeps for it"), Army->IsWalking(*Runner->Character()) && Army->IsAsleep(*Runner->Character()));
	TestTrue(FString::Printf(TEXT("others see its speed: %.0f"), Runner->Character()->GetVelocity().Size2D()), Runner->Character()->GetVelocity().Size2D() > 100.0);
	const float Time = Town.Until([&] { bTouched |= Citadel->DistanceTo(Runner->Place()) < 20.f; return !Runner->Now(); }, 30.f);
	TestTrue(FString::Printf(TEXT("a unit goes round it: %.1f s"), Time), Time > 0.f && FVector::Dist2D(Runner->Place(), Move.Place) < 60.f && !bTouched);
	const double Feet = Runner->Place().Z - Runner->GetOwner()->GetSimpleCollisionHalfHeight();
	TestTrue(FString::Printf(TEXT("it stands on the ground: %.0f"), Feet), FMath::Abs(Feet) < 5.0 && !Army->IsWalking(*Runner->Character()));
	UWarUnit* One = Town.Unit(TEXT("dwarf-runner"), 1, -2500.f, 1500.f);
	UWarUnit* Other = Town.Unit(TEXT("dwarf-runner"), 1, -2490.f, 1500.f);
	Town.Run(4.f);
	TestTrue(FString::Printf(TEXT("two on one spot of the mesh part in their sleep: %.0f cm"), FVector::Dist2D(One->Place(), Other->Place())),
		FVector::Dist2D(One->Place(), Other->Place()) > 60.0 && Army->IsAsleep(*One->Character()) && Army->IsAsleep(*Other->Character()));
	TestTrue(TEXT("and stay on the ground"), FMath::Abs(One->Place().Z - One->GetOwner()->GetSimpleCollisionHalfHeight()) < 5.0);
	UWarUnit* Smith = Town.Unit(TEXT("dwarven-smith"), 1, 2000.f, 2000.f);
	Citadel->Hurt(100.f, nullptr);
	Town.Match->Click(1, {Smith}, Citadel, Citadel->Place(), false);
	Town.Until([&] { return !Smith->Now(); }, 30.f);
	TestTrue(TEXT("a builder reaches its wall from a corner"), Citadel->RepairLeft > 0.f);

	const float Edge = Citadel->Plan().Size.X * War::BuildCell() * 0.5f;
	Town.Buildings->Resize(60);
	Settle();
	TestTrue(TEXT("smaller, it leaves ground free where it stood"), OnMesh(Edge - 40.f, 0.f) && !OnMesh(0.f, 0.f));
	Town.Buildings->Resize(100);
	Settle();
	TestFalse(TEXT("and takes it back"), OnMesh(Edge - 90.f, 0.f));

	Citadel->Hurt(10000.f, nullptr);
	Settle();
	TestTrue(TEXT("fallen, its ground is free again"), OnMesh(0.f, 0.f));

	for (const float Side : {-1.5f, 1.5f})
	{
		Town.Building(TEXT("wall"), 0.f, Side * War::BuildCell());
	}
	Settle();
	TestTrue(TEXT("a gap of one cell between two walls lets a unit through"), OnMesh(0.f, 0.f) && !OnMesh(0.f, 1.5f * War::BuildCell()));
	return true;
}

WAR_TEST(FWarBuildingSizeTest, "Buildings.Size")
bool FWarBuildingSizeTest::RunTest(const FString&)
{
	// T420: a cell of what is built is smaller than one of range and sight, so a base is not too large beside its units.
	FTown Town;
	const float Cell = War::BuildCell();
	TestTrue(FString::Printf(TEXT("a building cell of %.0f cm is under 2 m"), Cell), Cell < War::Cell);
	int32 Index = 0;
	for (const FName Type : {FName(TEXT("citadel")), FName(TEXT("armory")), FName(TEXT("tower"))})
	{
		const FVector2D Plot = FVector2D(FWarBuildingPlan::Of(Type).Size) * Cell;
		UWarBuilding* Building = Town.Building(Type, 4000.f * Index++, 0.f);
		FBox Walls(ForceInit);
		Building->GetOwner()->ForEachComponent<UBoxComponent>(false, [&](UBoxComponent* Each) { Walls += Each->Bounds.GetBox(); });
		TestTrue(FString::Printf(TEXT("%s blocks %.0f x %.0f cm, its plot"), *Type.ToString(), Walls.GetSize().X, Walls.GetSize().Y), FVector2D(Walls.GetSize()).Equals(Plot, 1.0));
		TestTrue(TEXT("in the middle of its place, and as high as ever"), FVector2D(Walls.GetCenter() - Building->Place()).IsNearlyZero(1.0) && FMath::IsNearlyEqual(Walls.GetSize().Z, 400.0, 1.0));
		const UStaticMeshComponent* Model = Cast<UStaticMeshComponent>(Building->GetOwner()->GetRootComponent());
		if (!TestTrue(TEXT("it has its model"), Model && Model->GetStaticMesh()))
		{
			continue;
		}
		const FVector Seen = Model->Bounds.GetBox().GetSize();
		TestTrue(FString::Printf(TEXT("which is seen as large as that: %.0f x %.0f"), Seen.X, Seen.Y), Seen.X > Plot.X * 0.7 && Seen.X < Plot.X * 1.25 && Seen.Y > Plot.Y * 0.7 && Seen.Y < Plot.Y * 1.25);
	}
	Town.Building(TEXT("citadel"), 0.f, 6000.f);
	TestEqual(TEXT("wall to wall in the new cells"), Town.Buildings->WhyNotPlace(1, TEXT("armory"), FVector(7.f * Cell, 6000.f, 0.f), 0), FString());
	TestFalse(TEXT("one cell nearer is too near"), Town.Buildings->WhyNotPlace(1, TEXT("armory"), FVector(6.f * Cell, 6000.f, 0.f), 0).IsEmpty());
	return true;
}

WAR_TEST(FWarBuildingResizeTest, "Buildings.Resize")
bool FWarBuildingResizeTest::RunTest(const FString&)
{
	// T530: the player tries another size for the bases while the match runs.
	ON_SCOPE_EXIT { War::SetBuildPercent(100); };
	War::SetBuildPercent(100);
	FTown Town;
	const float Whole = War::BuildCell();
	const auto Walls = [](const UWarBuilding& Of)
	{
		FBox Box(ForceInit);
		Of.GetOwner()->ForEachComponent<UBoxComponent>(false, [&](UBoxComponent* Each) { Box += Each->Bounds.GetBox(); });
		return FVector2D(Box.GetSize());
	};
	UWarBuilding* Citadel = Town.Building(TEXT("citadel"), 0.f, 0.f);
	UWarBuilding* Rampart = Town.Building(TEXT("rampart"), 3000.f, 0.f);
	UWarMine* Mine = Town.World->GetSubsystem<UWarEconomy>()->SpawnMine(EWarResource::Gold, 2, FVector(0.f, 4000.f, 0.f));
	const float Round = Mine->Radius();
	const double Pit = Mine->GetOwner()->GetActorScale3D().X;
	const FVector Seen = Citadel->GetOwner()->GetRootComponent()->Bounds.BoxExtent;
	const FVector2D Size = FVector2D(Citadel->Plan().Size) * Whole;

	Town.Buildings->Resize(80);
	TestEqual(TEXT("a cell is a fifth smaller"), War::BuildCell(), Whole * 0.8f);
	TestTrue(FString::Printf(TEXT("a Citadel that stands blocks 80%%: %s"), *Walls(*Citadel).ToString()), Walls(*Citadel).Equals(Size * 0.8, 1.0));
	const FVector Less = Citadel->GetOwner()->GetRootComponent()->Bounds.BoxExtent;
	TestTrue(TEXT("and is seen at 80%, in every way"), Less.Equals(Seen * 0.8, 1.0));
	TestTrue(TEXT("the rules measure to its new wall"), FMath::IsNearlyEqual(Citadel->DistanceTo(FVector(2000.f, 0.f, 0.f)), 2000.0 - Size.X * 0.4, 1.0));
	TestTrue(TEXT("it stays where it is"), Citadel->Place().Equals(FVector::ZeroVector, 0.1));
	TestTrue(TEXT("a building without a model too"), Walls(*Rampart).Equals(FVector2D(Rampart->Plan().Size) * War::BuildCell(), 1.0));
	TestTrue(TEXT("and a mine"), FMath::IsNearlyEqual(Mine->Radius(), Round * 0.8f, 0.1f) && FMath::IsNearlyEqual(Mine->GetOwner()->GetActorScale3D().X, Pit * 0.8, 0.001));
	Mine->SetSide(1);
	Mine->Show();
	TestTrue(TEXT("which keeps its size when it is taken"), FMath::IsNearlyEqual(Mine->GetOwner()->GetActorScale3D().X, Pit * 0.8, 0.001));
	UWarBuilding* Later = Town.Building(TEXT("citadel"), 0.f, -4000.f);
	TestTrue(TEXT("one built now is as large as the first"), Walls(*Later).Equals(Walls(*Citadel), 1.0) && Later->GetOwner()->GetRootComponent()->Bounds.BoxExtent.Equals(Less, 1.0));
	TestEqual(TEXT("wall to wall in the new cells"), Town.Buildings->WhyNotPlace(1, TEXT("armory"), FVector(7.f * War::BuildCell(), 0.f, 0.f), 0), FString());

	UWarUnit* Near = Town.Unit(TEXT("dwarf-infantry"), 1, Size.X * 0.4f + 40.f, 0.f);
	UWarUnit* Miner = Town.Unit(TEXT("dwarf-infantry"), 1, Round * 0.8f + 40.f, 4000.f);
	Town.Buildings->Resize(100);
	TestTrue(TEXT("back at 100% all is as it was"), Walls(*Citadel).Equals(Size, 1.0) && Citadel->GetOwner()->GetRootComponent()->Bounds.BoxExtent.Equals(Seen, 1.0) && FMath::IsNearlyEqual(Mine->Radius(), Round, 0.1f));
	TestTrue(FString::Printf(TEXT("nobody is left inside a wall: %.0f"), Citadel->DistanceTo(Near->Place())), Citadel->DistanceTo(Near->Place()) > 20.f);
	TestTrue(FString::Printf(TEXT("or inside a mine: %.0f"), Mine->DistanceTo(Miner->Place())), Mine->DistanceTo(Miner->Place()) > 20.f);
	Town.Buildings->Resize(1);
	TestEqual(TEXT("there is a least size"), War::BuildPercent(), War::LeastBuildPercent);
	return true;
}

WAR_TEST(FWarArmyPointsTest, "Buildings.ArmyPoints")
bool FWarArmyPointsTest::RunTest(const FString&)
{
	FTown Town;
	AWarSide& Side = *Town.Match->Side(1);
	const auto With = [&](FName Type, int32 Many)
	{
		for (int32 Index = 0; Index < Many; ++Index)
		{
			Town.Unit(Type, 1, -3000.f - Index * 300.f, Side.ArmyUsed * 400.f);
		}
		Town.Run(0.1f);
		return Side.ArmyUsed;
	};
	TestEqual(TEXT("a Daemon takes 4 of the army limit"), With(TEXT("daemon"), 1), 4);
	TestEqual(TEXT("a Ballista 4 more"), With(TEXT("ballista"), 1), 8);
	TestEqual(TEXT("a Knight 2"), With(TEXT("knight"), 1), 10);
	TestEqual(TEXT("three Infantry 3"), With(TEXT("dwarf-infantry"), 3), 13);
	TestEqual(TEXT("five Peasants 2: a quarter each, rounded up"), With(TEXT("peasant"), 5), 15);
	TestEqual(TEXT("the hero none"), With(TEXT("dwarf-hero"), 1), 15);
	// Halves and quarters are put together before they are rounded (program 0x528f80).
	TestEqual(TEXT("one Giant Bat 1"), With(TEXT("giant-bat"), 1), 16);
	TestEqual(TEXT("with a Spider still 1"), With(TEXT("spider"), 1), 16);
	TestEqual(TEXT("two more Spiders 1"), With(TEXT("spider"), 2), 17);
	TestEqual(TEXT("four animals 1, whatever they are"), With(TEXT("cow"), 2) + With(TEXT("sheep"), 2) - 18, 18);
	return true;
}

WAR_TEST(FWarBannersTest, "Buildings.Banners")
bool FWarBannersTest::RunTest(const FString&)
{
	FTown Test;
	Test.Match->Side(2)->Colour = FLinearColor(0.7f, 0.04f, 0.03f);
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 0.f, 0.f, 2);
	const ARTSBuilding* Model = Citadel ? Cast<ARTSBuilding>(Citadel->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Citadel has its model"), Model))
	{
		return false;
	}
	TestTrue(TEXT("its banners show its side"), Model->GetBanners().Equals(Test.Match->Side(2)->Colour));
	Citadel->SetSide(1);
	TestTrue(TEXT("and the side that takes it"), Model->GetBanners().Equals(Test.Match->Side(1)->Colour));
	Citadel->SetSide(War::Neutral);
	TestTrue(TEXT("grey when it is nobody's"), FMath::IsNearlyEqual(Model->GetBanners().R, Model->GetBanners().B));
	const auto Parts = [](const UWarBuilding& Of) { TInlineComponentArray<UStaticMeshComponent*> Found(Of.GetOwner()); return Found.FilterByPredicate([](const UStaticMeshComponent* Each) { return Each->GetStaticMesh() != nullptr; }).Num(); };

	UWarBuilding* Tower = Test.Building(TEXT("tower"), 3000.f, 0.f, 2, false);
	const ARTSBuilding* Clay = Tower ? Cast<ARTSBuilding>(Tower->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Dwarven Tower has its model"), Clay))
	{
		return false;
	}
	TestTrue(TEXT("its bands show its side"), Clay->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("so it needs no flags beside it"), Parts(*Tower) == 1);
	TestEqual(TEXT("it goes up with the work"), Clay->Progress, Tower->Built);
	UWarBuilding* Armory = Test.Building(TEXT("armory"), 6000.f, 0.f, 2, false);
	const ARTSBuilding* Domed = Armory ? Cast<ARTSBuilding>(Armory->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Armory has its model"), Domed))
	{
		return false;
	}
	TestTrue(TEXT("its door frame shows its side"), Domed->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestEqual(TEXT("it goes up with the work too"), Domed->Progress, Armory->Built);
	UWarBuilding* Foundry = Test.Building(TEXT("foundry"), 9000.f, 0.f, 2, false);
	const ARTSBuilding* Wheeled = Foundry ? Cast<ARTSBuilding>(Foundry->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Foundry has its model"), Wheeled))
	{
		return false;
	}
	TestTrue(TEXT("the ring of its dome shows its side"), Wheeled->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("so it needs no flags either"), Parts(*Foundry) == 1);
	TestEqual(TEXT("and it goes up with the work"), Wheeled->Progress, Foundry->Built);
	UWarBuilding* Workshop = Test.Building(TEXT("workshop"), 12000.f, 0.f, 2, false);
	const ARTSBuilding* Chimneys = Workshop ? Cast<ARTSBuilding>(Workshop->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Workshop has its model"), Chimneys))
	{
		return false;
	}
	TestTrue(TEXT("the bands of its chimneys show its side"), Chimneys->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("so no flags beside it"), Parts(*Workshop) == 1);
	TestEqual(TEXT("and the work moves it"), Chimneys->Progress, Workshop->Built);
	UWarBuilding* Eyrie = Test.Building(TEXT("eyrie"), 15000.f, 0.f, 2, false);
	const ARTSBuilding* Nest = Eyrie ? Cast<ARTSBuilding>(Eyrie->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Eyrie has its model"), Nest))
	{
		return false;
	}
	TestTrue(TEXT("the stripes of its stones show its side"), Nest->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("no flags beside them"), Parts(*Eyrie) == 1);
	TestEqual(TEXT("and it grows with the work"), Nest->Progress, Eyrie->Built);
	Eyrie->Built = 1.f;
	for (int32 Level = 1; Level <= 3; ++Level)
	{
		Eyrie->Level = Level;
		Eyrie->Show();
		TestEqual(FString::Printf(TEXT("the Eyrie of level %d has its own look"), Level), GetNameSafe(Nest->Finished), Level == 1 ? FString(TEXT("SM_Eyrie")) : FString::Printf(TEXT("SM_Eyrie%d"), Level));
		TestEqual(FString::Printf(TEXT("and its own rubble, level %d"), Level), GetNameSafe(Nest->Rubble), Level == 1 ? FString(TEXT("SM_EyrieRubble")) : FString::Printf(TEXT("SM_Eyrie%dRubble"), Level));
	}
	UWarBuilding* Mortar = Test.Building(TEXT("mortar"), 18000.f, 0.f, 2, false);
	const ARTSBuilding* Barrel = Mortar ? Cast<ARTSBuilding>(Mortar->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Mortar has its model"), Barrel))
	{
		return false;
	}
	TestTrue(TEXT("the band of its barrel shows its side"), Barrel->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("no flags beside it"), Parts(*Mortar) == 1);
	TestEqual(TEXT("and the work puts it together"), Barrel->Progress, Mortar->Built);
	TestEqual(TEXT("it leaves its own rubble"), GetNameSafe(Barrel->Rubble), FString(TEXT("SM_MortarRubble")));
	UWarBuilding* Post = Test.Building(TEXT("trading-post"), 21000.f, 0.f, 2, false);
	const ARTSBuilding* Ridge = Post ? Cast<ARTSBuilding>(Post->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Trading Post has its model"), Ridge))
	{
		return false;
	}
	TestTrue(TEXT("the band of its ridge shows its side"), Ridge->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("no flags beside its own banner"), Parts(*Post) == 1);
	TestEqual(TEXT("and the work raises it"), Ridge->Progress, Post->Built);
	TestEqual(TEXT("it leaves its own rubble too"), GetNameSafe(Ridge->Rubble), FString(TEXT("SM_TradingPostRubble")));
	UWarBuilding* Brewery = Test.Building(TEXT("brewery"), 24000.f, 0.f, 2, false);
	const ARTSBuilding* Hall = Brewery ? Cast<ARTSBuilding>(Brewery->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the Brewery has its model"), Hall))
	{
		return false;
	}
	TestTrue(TEXT("the arch of its door shows its side"), Hall->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("no flags beside the Brewery"), Parts(*Brewery) == 1);
	TestEqual(TEXT("and the work raises its walls"), Hall->Progress, Brewery->Built);
	TestEqual(TEXT("the Brewery leaves its own rubble"), GetNameSafe(Hall->Rubble), FString(TEXT("SM_BreweryRubble")));
	UWarBuilding* College = Test.Building(TEXT("college"), 27000.f, 0.f, 2, false);
	const ARTSBuilding* Turrets = College ? Cast<ARTSBuilding>(College->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("the College has its model"), Turrets))
	{
		return false;
	}
	TestTrue(TEXT("the arch of the College shows its side"), Turrets->GetBanners().Equals(Test.Match->Side(2)->Colour));
	TestTrue(TEXT("no flags beside the College"), Parts(*College) == 1);
	TestEqual(TEXT("and the work raises its tower"), Turrets->Progress, College->Built);
	TestEqual(TEXT("the College leaves its own rubble"), GetNameSafe(Turrets->Rubble), FString(TEXT("SM_CollegeRubble")));
	return true;
}

WAR_TEST(FWarStyleTest, "Buildings.Style")
bool FWarStyleTest::RunTest(const FString&)
{
	TestEqual(TEXT("the model of a building is named after it"), WarBuildingLook::AssetName(TEXT("Trading Post")), FString(TEXT("TradingPost")));
	TestEqual(TEXT("without the apostrophe, which no asset may have (T688)"), WarBuildingLook::AssetName(TEXT("Shaman's Hut")), FString(TEXT("ShamansHut")));
	const auto Name = [](FName Type, int32 Level, const TCHAR* Style) { return WarBuildingLook::ClassOf(Type, Level, FName(Style))->GetName(); };
	TestEqual(TEXT("the owner plays with the original base (2026-12-25)"), WarBuildingLook::StyleOf(TEXT("dwarves")), FName(TEXT("wbc2")));
	TestTrue(TEXT("a race without styles has none"), WarBuildingLook::StyleOf(TEXT("daemons")).IsNone());
	TestEqual(TEXT("the original Citadel"), Name(TEXT("citadel"), 1, TEXT("wbc2")), FString(TEXT("BP_CitadelWbc2_C")));
	TestEqual(TEXT("of the third level"), Name(TEXT("citadel"), 3, TEXT("wbc2")), FString(TEXT("BP_Citadel3Wbc2_C")));
	TestEqual(TEXT("that of Granite and Iron has no name of its own"), Name(TEXT("citadel"), 1, TEXT("granite-iron")), FString(TEXT("BP_Citadel_C")));
	TestEqual(TEXT("and one look for all levels"), Name(TEXT("citadel"), 5, TEXT("granite-iron")), FString(TEXT("BP_Citadel_C")));
	TestEqual(TEXT("a building with one style wears it in every base"), Name(TEXT("armory"), 1, TEXT("granite-iron")), Name(TEXT("armory"), 1, TEXT("wbc2")));

	FTown Test;
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 0.f, 0.f, 1, false);
	const ARTSBuilding* Model = Citadel ? Cast<ARTSBuilding>(Citadel->GetOwner()) : nullptr;
	if (!TestNotNull(TEXT("a match has its model"), Model))
	{
		return false;
	}
	const auto Mesh = [](const UStaticMesh* Of) { return Of ? Of->GetName() : FString(); };
	TestTrue(TEXT("it goes up as the original"), Mesh(Model->Site) == TEXT("SM_CitadelWbc2Site") && Mesh(Model->Finished) == TEXT("SM_CitadelWbc2"));
	Citadel->Built = 1.f;
	Citadel->Show();
	for (int32 Level = 2; Level <= 5; ++Level)
	{
		Citadel->Level = Level;
		Citadel->Show();
		TestEqual(FString::Printf(TEXT("level %d has its own look"), Level), Mesh(Model->Finished), FString::Printf(TEXT("SM_Citadel%dWbc2"), Level));
	}
	AActor* Ghost = WarBuildingLook::Ghost(*Citadel->GetOwner(), TEXT("citadel"), FLinearColor::Gray, 1.f);
	const ARTSBuilding* Picture = Cast<ARTSBuilding>(Ghost);
	TestTrue(TEXT("what is remembered of it is the look it had"), Picture && Picture->Finished == Model->Finished);
	return true;
}

#endif
