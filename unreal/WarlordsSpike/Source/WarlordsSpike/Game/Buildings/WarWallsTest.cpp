#include "Game/Buildings/WarWalls.h"

#include "Components/StaticMeshComponent.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarBuildingsTest.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "NavigationSystem.h"
#include "RTSUnitMovement.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	const FName Stone(TEXT("wall")), Wood(TEXT("rampart")), Gate(TEXT("wall-gate"));

	/** A test world with walls; places are counted in pieces of the grid. */
	struct FWalled : FWarTestWorld
	{
		UWarBuildings* Buildings = World->GetSubsystem<UWarBuildings>();
		UWarWalls* Walls = World->GetSubsystem<UWarWalls>();
		TArray<FString> Told;

		FWalled()
		{
			Match->Side(1)->Stock = Match->Side(2)->Stock = {1000, 1000, 1000, 1000};
			Buildings->OnTold.AddLambda([this](int32, const FString& Text) { Told.Add(Text); });
		}

		static FVector At(double X, double Y) { return FVector(X, Y, 0.0) * UWarWalls::Step(); }
		UWarBuilding* Piece(double X, double Y, FName Type = Stone, int32 Side = 1, int32 Turns = 0, bool bFinished = true) { return Buildings->SpawnBuilding(Type, Side, At(X, Y), Turns, bFinished); }
		/** A straight wall of so many pieces along X. */
		TArray<UWarBuilding*> Row(int32 Count, FName Type = Stone, int32 Side = 1, int32 Y = 0)
		{
			TArray<UWarBuilding*> Made;
			for (int32 X = 0; X < Count; ++X) { Made.Add(Piece(X, Y, Type, Side)); }
			return Made;
		}
		FString Draw(const TArray<UWarUnit*>& Units, const FVector& From, const FVector& To, FName Type = Stone, int32 Bend = 0)
		{
			FWarCommand Command;
			Command.Verb = TEXT("wall");
			Command.What = Type;
			Command.Units = TArray<TObjectPtr<UWarBody>>(Units);
			Command.Place = From;
			Command.To = To;
			Command.Number = Bend;
			return Match->Command(1, Command);
		}
		/** Finished pieces and sites of a side. */
		TArray<UWarBuilding*> Standing(bool bFinished, int32 Side = 1) const
		{
			TArray<UWarBuilding*> Found;
			for (UWarBody* Body : Match->Bodies())
			{
				UWarBuilding* Each = Cast<UWarBuilding>(Body);
				if (Each && Each->IsAlive() && Each->GetSide() == Side && !Each->Plan().Wall.IsNone() && Each->IsFinished() == bFinished) { Found.Add(Each); }
			}
			return Found;
		}
		/** P for a block, X and Y for a section along that axis, U and D for one aslant: up and down along Y as X grows. */
		FString Shapes(const TArray<UWarBuilding*>& Of) const
		{
			FString Made;
			for (const UWarBuilding* Each : Of)
			{
				const EWarWallShape Shape = Walls->ShapeOf(*Each);
				Made += Shape == EWarWallShape::Post ? TEXT("P") : Shape == EWarWallShape::AlongX ? TEXT("X") : Shape == EWarWallShape::AlongY ? TEXT("Y") : Shape == EWarWallShape::Up ? TEXT("U") : TEXT("D");
			}
			return Made;
		}
	};

	double Tall(const UWarBuilding& Piece)
	{
		FBox Box(ForceInit);
		Piece.GetOwner()->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Each) { Box += Each->Bounds.GetBox(); });
		return Box.GetSize().Z;
	}
}

WAR_TEST(FWarWallGridTest, "Buildings.Walls.Grid")
bool FWarWallGridTest::RunTest(const FString&)
{
	FWalled Test;
	const double Cell = War::BuildCell();
	const auto Snapped = [&](FName Type, double X, double Y, int32 Turns = 0) { return FVector2D(Test.Buildings->Snap(Type, FVector(X, Y, 0.0) * Cell, Turns)) / Cell; };
	TestTrue(TEXT("a piece goes to every second cell"), Snapped(Stone, 0.9, 1.1).Equals(FVector2D(0.0, 2.0), 0.01) && Snapped(Wood, -2.8, -3.2).Equals(FVector2D(-2.0, -4.0), 0.01));
	TestTrue(TEXT("a gate covers two of their places along its length"), Snapped(Gate, 0.9, 1.4).Equals(FVector2D(0.0, 1.0), 0.01) && Snapped(Gate, 1.4, 0.9, 2).Equals(FVector2D(1.0, 0.0), 0.01));
	TestTrue(TEXT("aslant it goes by half cells, as before"), Snapped(Stone, 1.6, 1.4, 1).Equals(FVector2D(1.5, 1.5), 0.01));
	return true;
}

WAR_TEST(FWarWallShapeTest, "Buildings.Walls.Shape")
bool FWarWallShapeTest::RunTest(const FString&)
{
	FWalled Test;
	TArray<UWarBuilding*> Row = Test.Row(5);
	TestEqual(TEXT("the ends are square blocks, what is between them sections"), Test.Shapes(Row), FString(TEXT("PXXXP")));
	TestTrue(TEXT("and they look so"), Tall(*Row[0]) > Tall(*Row[2]) + 20.0 && FMath::IsNearlyEqual(Tall(*Row[0]), Tall(*Row[4]), 1.0));
	UWarBuilding* Branch = Test.Piece(2, 1);
	TestEqual(TEXT("a crossing is a block"), Test.Shapes(Row), FString(TEXT("PXPXP")));
	TestTrue(TEXT("which is seen at once"), FMath::IsNearlyEqual(Tall(*Row[2]), Tall(*Row[0]), 1.0));
	Branch->Hurt(Branch->Hits, nullptr);
	TestEqual(TEXT("and a section again when the branch falls"), Test.Shapes(Row), FString(TEXT("PXXXP")));
	TestTrue(TEXT("which is seen too"), Tall(*Row[2]) < Tall(*Row[0]) - 20.0);
	Row[1]->Hurt(Row[1]->Hits, nullptr);
	TestEqual(TEXT("beside a gap stand blocks"), Test.Shapes({Row[0], Row[2], Row[3], Row[4]}), FString(TEXT("PPXP")));

	UWarBuilding *Down1 = Test.Piece(10, 0), *Down2 = Test.Piece(10, 1), *Down3 = Test.Piece(10, 2), *Corner = Test.Piece(11, 2);
	TestEqual(TEXT("a wall along the other axis and its corner"), Test.Shapes({Down1, Down2, Down3, Corner}), FString(TEXT("PYPP")));
	TestEqual(TEXT("the corner hangs together with it"), Test.Walls->Joined(*Corner).Num(), 4);
	Test.Piece(12, 2, Wood);
	Test.Piece(10, -1, Stone, 2);
	TestEqual(TEXT("wood and what is the enemy's do not"), Test.Walls->Joined(*Corner).Num(), 4);
	TestEqual(TEXT("so they change no shape"), Test.Shapes({Down1, Down2, Down3, Corner}), FString(TEXT("PYPP")));

	TArray<UWarBuilding*> Gated = {Test.Piece(0, 10), Test.Piece(1, 10), Test.Piece(2, 10), Test.Piece(5, 10), Test.Piece(6, 10), Test.Piece(7, 10)};
	UWarBuilding* Door = Test.Buildings->SpawnBuilding(Gate, 1, FWalled::At(3.5, 10), 2, true);
	TestEqual(TEXT("both sides of a gate are blocks"), Test.Shapes(Gated), FString(TEXT("PXPPXP")));
	TestEqual(TEXT("and the gate joins them"), Test.Walls->Joined(*Door).Num(), 7);
	return true;
}

WAR_TEST(FWarWallAslantTest, "Buildings.Walls.Aslant")
bool FWarWallAslantTest::RunTest(const FString&)
{
	FWalled Test;
	const TArray<UWarBuilding*> Up = {Test.Piece(0, 0), Test.Piece(1, 1), Test.Piece(2, 2), Test.Piece(3, 3)};
	TestEqual(TEXT("pieces that meet at a corner are one wall"), Test.Shapes(Up), FString(TEXT("PUUP")));
	TestEqual(TEXT("the other way too"), Test.Shapes({Test.Piece(10, 5), Test.Piece(11, 4), Test.Piece(12, 3)}), FString(TEXT("PDP")));
	TestEqual(TEXT("it hangs together"), Test.Walls->Joined(*Up[0]).Num(), 4);
	const TArray<TArray<UWarBuilding*>> Runs = Test.Walls->Runs(Up);
	TestTrue(TEXT("its sections are one run"), Runs.Num() == 1 && Runs[0].Num() == 2 && Runs[0][0] == Up[1]);
	FBox Box(ForceInit);
	Up[1]->GetOwner()->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Each) { Box += Each->Bounds.GetBox(); });
	TestTrue(TEXT("a section reaches both its neighbours"), Box.GetSize().X >= UWarWalls::Step() * 1.3 && Box.GetSize().Y >= UWarWalls::Step() * 1.3);

	UWarBuilding* Side = Test.Piece(2, 1);
	TestEqual(TEXT("round a corner nothing goes aslant"), Test.Shapes({Up[0], Up[1], Side, Up[2], Up[3]}), FString(TEXT("PPPPP")));
	Side->Hurt(Side->Hits, nullptr);
	TestEqual(TEXT("until that corner falls"), Test.Shapes(Up), FString(TEXT("PUUP")));
	const TArray<UWarBuilding*> Bent = {Up[2], Up[3], Test.Piece(4, 3), Test.Piece(5, 3)};
	TestEqual(TEXT("a bend is a block"), Test.Shapes(Bent), FString(TEXT("UPXP")));
	TestEqual(TEXT("a gate over it takes no aslant section away"), Test.Walls->Replaced(1, Gate, FWalled::At(1, 1.5), 0).Num(), 0);

	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, -600.f, 3000.f);
	TestEqual(TEXT("a line aslant is built"), Test.Draw({Smith}, FWalled::At(0, 20), FWalled::At(3, 17), Wood, 2), FString());
	TestTrue(TEXT("of four pieces"), Test.Until([&] { return Test.Standing(true).Num() == 6 + 3 + 4 && !Smith->Now(); }, 120.f) > 0.f);
	return true;
}

WAR_TEST(FWarWallLineTest, "Buildings.Walls.Line")
bool FWarWallLineTest::RunTest(const FString&)
{
	const auto Line = [](const FVector& To, int32 Bend = 0)
	{
		return FString::JoinBy(UWarWalls::Line(FWalled::At(1, 1), To, Bend), TEXT(" "), [](const FVector& Each) { return FString::Printf(TEXT("%d,%d"), FMath::RoundToInt32(Each.X / UWarWalls::Step()), FMath::RoundToInt32(Each.Y / UWarWalls::Step())); });
	};
	TestEqual(TEXT("one"), Line(FWalled::At(1.2, 0.9)), FString(TEXT("1,1")));
	TestEqual(TEXT("straight"), Line(FWalled::At(-1, 1)), FString(TEXT("1,1 0,1 -1,1")));
	TestEqual(TEXT("the longer way first"), Line(FWalled::At(4, 2)), FString(TEXT("1,1 2,1 3,1 4,1 4,2")));
	TestEqual(TEXT("or the other"), Line(FWalled::At(4, 2), 1), FString(TEXT("1,1 1,2 2,2 3,2 4,2")));
	TestEqual(TEXT("aslant and then straight"), Line(FWalled::At(5, 3), 2), FString(TEXT("1,1 2,2 3,3 4,3 5,3")));
	TestEqual(TEXT("straight and then aslant"), Line(FWalled::At(5, -1), 3), FString(TEXT("1,1 2,1 3,1 4,0 5,-1")));
	TestEqual(TEXT("aslant only"), Line(FWalled::At(-1, 3), 2), FString(TEXT("1,1 0,2 -1,3")));

	FWalled Test;
	Test.Match->Side(1)->Stock = {60, 0, 0, 120};
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, -600.f);
	TestFalse(TEXT("a soldier draws none"), Test.Draw({Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, -1200.f)}, FWalled::At(0, 0), FWalled::At(4, 0)).IsEmpty());
	TestEqual(TEXT("a line of five"), Test.Draw({Smith}, FWalled::At(0, 0), FWalled::At(4, 0)), FString());
	TestTrue(TEXT("each piece is a job of its own, and none is paid yet"), Smith->Queue().Num() == 5 && Test.Match->Side(1)->Stock.Gold == 60);
	TestTrue(TEXT("three can be paid"), Test.Until([&] { return Test.Standing(true).Num() == 3; }, 90.f) > 0.f);
	Test.Run(8.f);
	TestTrue(FString::Printf(TEXT("then he waits for the price, and the player hears it once: %d"), Test.Told.Num()),
		Test.Standing(false).IsEmpty() && Smith->Queue().Num() == 2 && Test.Told.Num() == 1 && Test.Told[0].Contains(TEXT("gold")));
	Test.Match->Side(1)->Stock = {500, 0, 0, 500};
	TestTrue(TEXT("and goes on when it is there"), Test.Until([&] { return Test.Standing(true).Num() == 5 && !Smith->Now(); }, 60.f) > 0.f);
	TestEqual(TEXT("two more were paid"), Test.Match->Side(1)->Stock.Gold, 460);

	TestEqual(TEXT("on along it: what stands is left out"), Test.Draw({Smith}, FWalled::At(2, 0), FWalled::At(6, 0)), FString());
	TestEqual(TEXT("two new ones"), Smith->Queue().Num(), 2);
	Smith->Stop();
	TestFalse(TEXT("nothing to build says so"), Test.Draw({Smith}, FWalled::At(0, 0), FWalled::At(4, 0)).IsEmpty());
	Test.Unit(TEXT("dwarf-infantry"), 2, 8.f * UWarWalls::Step(), 0.f);
	TestEqual(TEXT("round one who stands in the way"), Test.Draw({Smith}, FWalled::At(7, 0), FWalled::At(9, 0)), FString());
	TestEqual(TEXT("only the others"), Smith->Queue().Num(), 2);
	Smith->Stop();

	UWarUnit* Other = Test.Unit(TEXT("dwarven-smith"), 1, 4000.f, 3000.f);
	Smith->GetOwner()->SetActorLocation(FVector(-300.f, 3000.f, Smith->Place().Z));
	TestEqual(TEXT("two builders"), Test.Draw({Other, Smith}, FWalled::At(0, 14), FWalled::At(9, 14)), FString());
	TestTrue(TEXT("share the line"), Smith->Queue().Num() == 5 && Other->Queue().Num() == 5);
	const auto Nearest = [](const UWarUnit& Unit) { return Unit.Now() ? FMath::RoundToInt32(Unit.Now()->Place.X / UWarWalls::Step()) : -1; };
	TestTrue(FString::Printf(TEXT("each from his end: %d, %d"), Nearest(*Smith), Nearest(*Other)), Nearest(*Smith) == 0 && Nearest(*Other) == 9);
	return true;
}

WAR_TEST(FWarGatePlaceTest, "Buildings.Walls.GatePlace")
bool FWarGatePlaceTest::RunTest(const FString&)
{
	FWalled Test;
	const TArray<UWarBuilding*> Row = Test.Row(6);
	Test.Row(4, Wood, 1, 10);
	Test.Row(4, Stone, 2, 20);
	const auto Why = [&](double X, double Y, int32 Turns, FName Type = Gate) { return Test.Buildings->WhyNotPlace(1, Type, FWalled::At(X, Y), Turns); };
	TestEqual(TEXT("over a straight wall of its own a gate turns with it"), Test.Walls->GateTurns(1, Gate, FWalled::At(2.4, 0.2), 0), 2);
	TestEqual(TEXT("and has a place"), Why(2.4, 0.2, 2), FString());
	TestTrue(TEXT("across it not"), Why(2, 0.5, 0).Contains(TEXT("way")));
	TestEqual(TEXT("on open ground it stands as the player turns it"), Test.Walls->GateTurns(1, Gate, FWalled::At(2.5, 5), 0), 0);
	TestTrue(TEXT("both ways"), Why(2.5, 5, 2).IsEmpty() && Why(2, 5.5, 0).IsEmpty());
	TestFalse(TEXT("but not aslant"), Why(2.5, 5, 1).IsEmpty());
	TestTrue(TEXT("a wall of wood takes no gate of stone"), Why(1.5, 10, 2).Contains(TEXT("way")) && Why(1.5, 10, 2, TEXT("rampart-gate")).IsEmpty());
	TestTrue(TEXT("nor does the wall of an enemy"), Why(1.5, 20, 2).Contains(TEXT("way")));
	UWarBuilding* Branch = Test.Piece(2, 1);
	TestTrue(TEXT("nor a crossing"), Why(2.5, 0, 2).Contains(TEXT("way")) && Why(3.5, 0, 2).IsEmpty());
	Branch->Hurt(Branch->Hits, nullptr);

	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 500.f, -500.f);
	FWarCommand Command;
	Command.Verb = TEXT("place");
	Command.What = Gate;
	Command.Units = {Smith};
	Command.Place = FWalled::At(2.4, 0.2);
	Command.Number = 2;
	TestEqual(TEXT("he goes to build it"), Test.Match->Command(1, Command), FString());
	TestEqual(TEXT("until he begins the wall stands"), Test.Standing(true).Num(), 10);
	const auto Site = [&] { const TArray<UWarBuilding*> All = Test.Standing(false); return All.IsEmpty() ? nullptr : All[0]; };
	TestTrue(TEXT("then the site"), Test.Until([&] { return Site() != nullptr; }, 20.f) > 0.f);
	TestTrue(TEXT("takes the place of two pieces, and nothing is paid back"), Test.Standing(true).Num() == 8 && Test.Match->Side(1)->Stock == FWarCost{920, 1000, 1000, 840});
	TestTrue(TEXT("a site is no way through"), Site() && !UWarWalls::IsOpen(*Site()));
	return true;
}

WAR_TEST(FWarGatePassTest, "Buildings.Walls.GatePass")
bool FWarGatePassTest::RunTest(const FString&)
{
	FWalled Test;
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
	Nav->OnNavigationBoundsUpdated(Test.World->SpawnActor<AWarTestNavBounds>());
	const auto Settle = [&]
	{
		Test.Run(1.f);
		Test.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
	};
	// From one edge of the land to the other, with a gate in the middle.
	for (int32 X = -16; X <= 16; ++X)
	{
		if (X < -1 || X > 0) { Test.Piece(X, 0); }
	}
	UWarBuilding* Door = Test.Buildings->SpawnBuilding(Gate, 1, FWalled::At(-0.5, 0), 2, true);
	Settle();
	UWarUnit* Own = Test.Unit(TEXT("dwarf-runner"), 1, -900.f, -900.f);
	UWarUnit* Enemy = Test.Unit(TEXT("dwarf-runner"), 2, 900.f, -900.f);
	Own->Stance = Enemy->Stance = EWarStance::StandGround;
	Own->MaxHits = Own->Hits = Enemy->MaxHits = Enemy->Hits = 100000.f;
	const auto Send = [&](UWarUnit* Unit, float Y)
	{
		FWarOrder Move;
		Move.Place = FVector(Unit->Place().X, Y, 0.f);
		Test.Match->Order(Unit->GetSide(), {Unit}, Move, false);
	};
	Send(Own, 900.f);
	Send(Enemy, 900.f);
	TestTrue(TEXT("its own side walks through"), Test.Until([&] { return Own->Place().Y > 800.0; }, 20.f) > 0.f);
	Test.Run(6.f);
	TestTrue(FString::Printf(TEXT("the enemy does not: %.0f"), Enemy->Place().Y), Enemy->Place().Y < -90.0);

	FWarCommand Lock;
	Lock.Verb = TEXT("lock");
	Lock.Subject = Door;
	TestFalse(TEXT("only its owner locks it"), Test.Match->Command(2, Lock).IsEmpty());
	TestTrue(TEXT("locked"), Test.Match->Command(1, Lock).IsEmpty() && Door->bLocked && !UWarWalls::IsOpen(*Door));
	Settle();
	Send(Own, -900.f);
	Test.Run(8.f);
	TestTrue(FString::Printf(TEXT("it holds its own too: %.0f"), Own->Place().Y), Own->Place().Y > 90.0);
	Test.Match->Command(1, Lock);
	Settle();
	Send(Own, -900.f);
	const float Back = Test.Until([&] { return Own->Place().Y < -800.0; }, 20.f);
	TestTrue(FString::Printf(TEXT("and lets them through again: %.1f s, at %s"), Back, *Own->Place().ToCompactString()), Back > 0.f);
	Door->Hurt(Door->Hits, nullptr);
	Settle();
	Send(Enemy, 900.f);
	const float Free = Test.Until([&] { return Enemy->Place().Y > 800.0; }, 20.f);
	TestTrue(FString::Printf(TEXT("where it fell everybody passes: %.1f s, at %s"), Free, *Enemy->Place().ToCompactString()), Free > 0.f);
	return true;
}

WAR_TEST(FWarBreachTest, "Buildings.Walls.Breach")
bool FWarBreachTest::RunTest(const FString&)
{
	for (const int32 Round : {0, 1, 2})
	{
		const bool bVictim = Round > 0, bAslant = Round == 2;
		FWalled Test;
		UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
		Nav->OnNavigationBoundsUpdated(Test.World->SpawnActor<AWarTestNavBounds>());
		TArray<UWarBuilding*> Wall;
		for (int32 X = -16; X <= 16; ++X) { Wall.Add(Test.Piece(X, bAslant ? X : 0, Stone, 2)); Wall.Last()->Hits = 60.f; }
		UWarUnit* Farmer = Test.Unit(TEXT("dwarven-smith"), 2, 0.f, 900.f);
		Farmer->Stance = EWarStance::StandGround;
		Test.Run(1.f);
		Test.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, -900.f);
		UWarUnit* Idle = Test.Unit(TEXT("dwarf-infantry"), 1, -700.f, bAslant ? -950.f : -200.f); // on the side of the attacker
		FWarOrder Go;
		Go.Kind = bVictim ? EWarOrder::Attack : EWarOrder::AttackMove;
		Go.Target = bVictim ? Farmer : nullptr;
		Go.Place = FVector(300.f, 900.f, 0.f);
		Test.Match->Order(1, {Axe}, Go, false);
		const float Took = Test.Until([&] { return Axe->Place().Y > (bAslant ? Axe->Place().X + 300.0 : 300.0); }, 90.f);
		const int32 Fallen = 33 - Test.Standing(true, 2).Num();
		TestTrue(FString::Printf(TEXT("%s: through the wall in %.0f s, %d pieces fell, at %s"), bAslant ? TEXT("aslant") : bVictim ? TEXT("attack") : TEXT("advance"), Took, Fallen, *Axe->Place().ToCompactString()), Took > 0.f && Fallen >= 1 && Fallen <= 3);
		TestTrue(TEXT("one without an order leaves the wall beside it alone"), Idle->IsAlive() && Wall[12]->Hits >= 60.f && Wall[bAslant ? 11 : 13]->Hits >= 60.f);
	}
	return true;
}

#endif
