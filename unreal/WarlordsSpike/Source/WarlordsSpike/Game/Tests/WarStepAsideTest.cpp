#include "Components/CapsuleComponent.h"
#include "Game/Buildings/WarBuildingsTest.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "GameFramework/Character.h"
#include "NavMesh/RecastNavMesh.h"
#include "RTSUnitMovement.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** Two fields with one lane between them, as wide as one unit: 8 m along X, through a wall across the whole land. */
	struct FLane : FWarTestWorld
	{
		static constexpr float HalfLong = 400.f, HalfWide = 70.f, Land = 3000.f;
		URTSUnitMovement* Army = World->GetSubsystem<URTSUnitMovement>();

		explicit FLane(bool bWalls = true)
		{
			// In layers of 1 m: inside one tall hollow box the floor would count as ground to walk on.
			for (int32 Layer = 0; bWalls && Layer < 8; ++Layer)
			{
				const float Side = Layer % 2 ? 1.f : -1.f;
				AStaticMeshActor* Wall = World->SpawnActor<AStaticMeshActor>(FVector(0.f, Side * (HalfWide + Land) / 2.f, 50.f + 100.f * (Layer / 2)), FRotator::ZeroRotator);
				Wall->SetMobility(EComponentMobility::Movable);
				Wall->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
				Wall->SetActorScale3D(FVector(2.f * HalfLong, Land - HalfWide, 100.f) / 100.f);
			}
			UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
			Nav->OnNavigationBoundsUpdated(World->SpawnActor<AWarTestNavBounds>());
			Run(0.1f);
			Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
		}

		UWarUnit* Runner(float X, float Y = 0.f, int32 Side = 1) { return Unit(TEXT("dwarf-runner"), Side, X, Y); }

		void Send(UWarUnit& Unit, float X, float Y = 0.f, EWarOrder Kind = EWarOrder::Move)
		{
			FWarOrder Order;
			Order.Kind = Kind;
			Order.Place = FVector(X, Y, 0.f);
			Match->Order(Unit.GetSide(), {&Unit}, Order, false);
		}

		static double Between(const UWarUnit& A, const UWarUnit& B) { return FVector::Dist2D(A.Place(), B.Place()); }

		/** What became of Stands while Walks went from one field to the other. */
		struct FPassed { float Seconds = 0.f; double Closest = MAX_dbl, Moved = 0.0; };
		FPassed Pass(UWarUnit& Walks, const UWarUnit& Stands, float X, float Most = 20.f)
		{
			const FVector Home = Stands.Place();
			FPassed Seen;
			Send(Walks, X);
			Seen.Seconds = Until([&]
			{
				Seen.Closest = FMath::Min(Seen.Closest, Between(Walks, Stands));
				Seen.Moved = FMath::Max(Seen.Moved, FVector::Dist2D(Home, Stands.Place()));
				return !Walks.Now();
			}, Most);
			return Seen;
		}
	};

	void Tell(const TCHAR* What, const FLane::FPassed& Seen, const UWarUnit& Walks, const UWarUnit& Stands)
	{
		UE_LOG(LogWar, Display, TEXT("%s: %.1f s, never nearer than %.0f cm, he moved %.0f cm; now the walker is at %.0f %.0f and he at %.0f %.0f"),
			What, Seen.Seconds, Seen.Closest, Seen.Moved, Walks.Place().X, Walks.Place().Y, Stands.Place().X, Stands.Place().Y);
	}
}

WAR_TEST(FWarTallBodyTest, "Base.StepAside.Tall")
bool FWarTallBodyTest::RunTest(const FString&)
{
	// The body of a flier reaches from the ground up to its back (T378). What a man passes below is no ground for it.
	FLane Test(false);
	UWarUnit* Flier = Test.Runner(-500.f);
	constexpr float Half = 140.f;
	Flier->Character()->GetCapsuleComponent()->SetCapsuleHalfHeight(Half);
	Flier->GetOwner()->AddActorWorldOffset(FVector(0.f, 0.f, Half - 88.f));
	AStaticMeshActor* Roof = Test.World->SpawnActor<AStaticMeshActor>(FVector(0.f, 0.f, 120.f), FRotator::ZeroRotator);
	Roof->SetMobility(EComponentMobility::Movable);
	Roof->GetStaticMeshComponent()->SetCanEverAffectNavigation(false);
	Roof->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
	Roof->SetActorScale3D(FVector(3.f, 3.f, 0.1f));
	Test.Send(*Flier, 500.f);
	double Highest = -MAX_dbl;
	Test.Until([&] { Highest = FMath::Max(Highest, Flier->Place().Z - Half); return !Flier->Now(); }, 20.f);
	TestTrue(TEXT("it got there"), Flier->Place().X > 400.0);
	TestTrue(FString::Printf(TEXT("and stayed on the ground: %.0f cm over it at most"), Highest), Highest < 20.0);
	return true;
}

WAR_TEST(FWarStepAsideLaneTest, "Base.StepAside.Lane")
bool FWarStepAsideLaneTest::RunTest(const FString&)
{
	FLane Test;
	UWarUnit* Stands = Test.Runner(0.f);
	UWarUnit* Walks = Test.Runner(-1500.f);
	Test.Run(1.f);
	const FVector Home = Stands->Place();
	const double Touch = Stands->Radius() + Walks->Radius();
	const FLane::FPassed Seen = Test.Pass(*Walks, *Stands, 1500.f);
	Tell(TEXT("idle"), Seen, *Walks, *Stands);
	TestTrue(TEXT("the walker gets through the lane"), Seen.Seconds > 0.f && FVector::Dist2D(Walks->Place(), FVector(1500.f, 0.f, 0.f)) < 60.f);
	TestTrue(FString::Printf(TEXT("nobody walks through anybody: %.0f of %.0f cm"), Seen.Closest, Touch), Seen.Closest > 0.8 * Touch);
	TestTrue(TEXT("he leaves the lane"), Seen.Moved > FLane::HalfLong);
	Test.Run(6.f);
	TestTrue(FString::Printf(TEXT("and is back in his place: %.0f cm from it"), FVector::Dist2D(Home, Stands->Place())), FVector::Dist2D(Home, Stands->Place()) < 30.0);
	TestTrue(TEXT("asleep again"), Test.Army->IsAsleep(*Stands->Character()) && !Test.Army->IsWalking(*Stands->Character()));
	return true;
}

WAR_TEST(FWarStepAsideOpenTest, "Base.StepAside.Open")
bool FWarStepAsideOpenTest::RunTest(const FString&)
{
	FLane Test(false);
	UWarUnit* Stands = Test.Runner(0.f);
	UWarUnit* Walks = Test.Runner(-1500.f);
	Test.Run(1.f);
	const FVector Home = Stands->Place();
	const double Yaw = Stands->GetOwner()->GetActorRotation().Yaw;
	const FLane::FPassed Seen = Test.Pass(*Walks, *Stands, 1500.f);
	Tell(TEXT("idle in the open"), Seen, *Walks, *Stands);
	TestTrue(TEXT("in the open a step to the side is enough"), Seen.Seconds > 0.f && Seen.Closest > 0.9 * (Stands->Radius() + Walks->Radius()) && Seen.Moved < 200.0);
	Test.Run(3.f);
	TestTrue(TEXT("and he goes back to it, facing as before"), FVector::Dist2D(Home, Stands->Place()) < 30.0
		&& FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, Stands->GetOwner()->GetActorRotation().Yaw)) < 2.0);
	const FVector Rests = Stands->Place();
	Test.Run(3.f);
	TestTrue(TEXT("where he stays"), Stands->Place().Equals(Rests, 0.1) && Test.Army->Asleep() == 2);
	return true;
}

WAR_TEST(FWarStepAsideSolidTest, "Base.StepAside.Solid")
bool FWarStepAsideSolidTest::RunTest(const FString&)
{
	const auto Blocks = [&](FLane& Test, const TCHAR* What, UWarUnit& Stands)
	{
		UWarUnit* Walks = Test.Runner(-1500.f);
		Walks->MaxHits = Walks->Hits = 100000.f;
		Test.Run(1.f);
		const FLane::FPassed Seen = Test.Pass(*Walks, Stands, 1500.f);
		Tell(What, Seen, *Walks, Stands);
		TestTrue(FString::Printf(TEXT("%s: he keeps his place, moved %.0f cm"), What, Seen.Moved), Seen.Moved < 5.0);
		TestTrue(FString::Printf(TEXT("%s: nobody gets past"), What), Walks->Place().X < Stands.Place().X && Seen.Closest > 0.8 * (Stands.Radius() + Walks->Radius()));
		TestTrue(FString::Printf(TEXT("%s: the walker gives up in the end"), What), Seen.Seconds > 0.f);
	};
	{
		FLane Test;
		UWarUnit* Stands = Test.Runner(0.f);
		Test.Send(*Stands, 0.f, 0.f, EWarOrder::Hold);
		Blocks(Test, TEXT("hold"), *Stands);
		// Told to stop, he has nothing to do any more.
		Stands->Stop();
		UWarUnit* Next = Test.Runner(-1500.f, 300.f);
		TestTrue(TEXT("idle again, he makes way"), Test.Pass(*Next, *Stands, 1500.f).Moved > FLane::HalfLong && Next->Place().X > 1400.f);
	}
	{
		FLane Test;
		UWarUnit* Stands = Test.Runner(0.f);
		Stands->Stance = EWarStance::StandGround;
		Blocks(Test, TEXT("stand ground"), *Stands);
	}
	{
		FLane Test;
		// A soldier of the other side strikes who comes near; this one does not run after him.
		UWarUnit* Stands = Test.Runner(0.f, 0.f, 2);
		Stands->Stance = EWarStance::StandGround;
		Blocks(Test, TEXT("enemy"), *Stands);
	}
	{
		FLane Test;
		UWarUnit* Stands = Test.Runner(0.f);
		UWarUnit* Foe = Test.Runner(100.f, 0.f, 2);
		Foe->MaxHits = Foe->Hits = Stands->MaxHits = Stands->Hits = 100000.f; // a long fight
		Test.Run(2.f);
		Blocks(Test, TEXT("fight"), *Stands);
	}
	{
		FLane Test(false);
		UWarUnit* Stands = Test.Runner(0.f);
		UWarUnit* Walks = Test.Runner(-1500.f);
		Test.Send(*Stands, 0.f, 0.f, EWarOrder::Hold);
		Test.Run(1.f);
		const FLane::FPassed Seen = Test.Pass(*Walks, *Stands, 1500.f);
		Tell(TEXT("hold in the open"), Seen, *Walks, *Stands);
		TestTrue(TEXT("in the open the walker goes round him"), Walks->Place().X > 1400.f && Seen.Moved < 5.0 && Seen.Closest > 0.8 * (Stands->Radius() + Walks->Radius()));
	}
	return true;
}

WAR_TEST(FWarWayRoundTest, "Base.StepAside.WayRound")
bool FWarWayRoundTest::RunTest(const FString&)
{
	// Five of his own side hold a row, shoulder to shoulder, with its ends bent toward him: there is no gap, only the way round (T713).
	FLane Test(false);
	TArray<UWarUnit*> Row;
	for (int32 Index = -2; Index <= 2; ++Index)
	{
		UWarUnit* Stands = Test.Runner(FMath::Abs(Index) == 2 ? -90.f : 0.f, Index * 90.f);
		Test.Send(*Stands, Stands->Place().X, Stands->Place().Y, EWarOrder::Hold);
		Row.Add(Stands);
	}
	UWarUnit* Walks = Test.Runner(-900.f);
	Test.Run(1.f);
	TArray<FVector> Homes;
	for (const UWarUnit* Each : Row) { Homes.Add(Each->Place()); }
	Test.Send(*Walks, 900.f);
	double Closest = MAX_dbl;
	const float Took = Test.Until([&]
	{
		for (const UWarUnit* Each : Row) { Closest = FMath::Min(Closest, FLane::Between(*Walks, *Each)); }
		return Walks->Place().X > 850.f;
	}, 12.f);
	const float Straight = 1750.f / Walks->Speed();
	TestTrue(FString::Printf(TEXT("he gets round the row, %.1f s, %.1f straight; now at %.0f %.0f"), Took, Straight, Walks->Place().X, Walks->Place().Y), Took > 0.f && Took < 1.6f * Straight);
	TestTrue(FString::Printf(TEXT("and through nobody: %.0f cm"), Closest), Closest > 0.8 * 2.0 * Walks->Radius());
	for (int32 Index = 0; Index < Row.Num(); ++Index)
	{
		TestTrue(TEXT("the row stands"), FVector::Dist2D(Homes[Index], Row[Index]->Place()) < 5.0);
	}
	return true;
}

WAR_TEST(FWarRoundsAFrameTest, "Base.StepAside.RoundsAFrame")
bool FWarRoundsAFrameTest::RunTest(const FString&)
{
	// Two armies that meet all look for a way at once; the frame must not wait for all of them (T713).
	FLane Test(false);
	UWarUnit* Unit = Test.Runner(0.f);
	Test.Run(1.f);
	const auto Looks = [&](int32 Times)
	{
		int32 Looked = 0;
		for (int32 Time = 0; Time < Times; ++Time)
		{
			RTSUnitWay::FAsk Ask;
			Ask.From = FVector2D(Unit->Place());
			Ask.Ends.Add({Ask.From + FVector2D(300.0, 0.0), 0.0, 40.0});
			TArray<FVector2D> Points;
			int32 End = INDEX_NONE;
			Looked += Test.Army->FindRound(*Unit->Character(), Ask, Points, End) == RTSUnitWay::EFound::Way;
		}
		return Looked;
	};
	const int32 First = Looks(200);
	TestTrue(FString::Printf(TEXT("some look in one frame, not all: %d of 200"), First), First > 0 && First <= 20);
	Test.Run(0.1f);
	TestTrue(TEXT("and others in the next"), Looks(1) == 1);
	return true;
}

WAR_TEST(FWarBehindEnginesTest, "Base.StepAside.BehindEngines")
bool FWarBehindEnginesTest::RunTest(const FString&)
{
	// The fight of the owner (T713): Ballistas shoot, a Runelord behind them has to come nearer to his own target.
	FLane Test(false);
	UWarUnit* Foe = Test.Unit(TEXT("ogre"), 2, 2600.f, 0.f);
	Foe->MaxHits = Foe->Hits = 1000000.f;
	Foe->Stance = EWarStance::StandGround;
	const float Wide = Test.Unit(TEXT("ballista"), 1, 200.f, 0.f)->Radius();
	for (const float Side : {-1.f, 1.f})
	{
		Test.Unit(TEXT("ballista"), 1, 200.f, Side * (2.f * Wide + 15.f));
	}
	UWarUnit* Lord = Test.Unit(TEXT("runelord"), 1, 200.f - 2.f * Wide - 100.f, 0.f);
	Test.Run(1.f);
	FWarOrder Attack;
	Attack.Kind = EWarOrder::Attack;
	Attack.Target = Foe;
	TArray<UWarUnit*> All;
	for (UWarBody* Body : Test.Match->Bodies())
	{
		if (Body->GetSide() == 1) { All.Add(CastChecked<UWarUnit>(Body)); }
	}
	Test.Match->Order(1, All, Attack, false);
	const float Took = Test.Until([&] { return Test.World->GetSubsystem<UWarCombat>()->InReach(*Lord, *Foe); }, 15.f);
	TestTrue(FString::Printf(TEXT("the Runelord gets into range, %.1f s; now at %.0f %.0f, engines %.0f cm wide"), Took, Lord->Place().X, Lord->Place().Y, 2.f * Wide), Took >= 0.f);
	return true;
}

WAR_TEST(FWarStepAsideRestTest, "Base.StepAside.Rest")
bool FWarStepAsideRestTest::RunTest(const FString&)
{
	// Who still moves in the last seconds, and how far.
	const auto Restless = [](FLane& Test, const TArray<UWarUnit*>& All, float Seconds)
	{
		TArray<FVector> Was;
		for (const UWarUnit* Each : All) { Was.Add(Each->Place()); }
		double Most = 0.0;
		Test.Until([&]
		{
			for (int32 Index = 0; Index < All.Num(); ++Index) { Most = FMath::Max(Most, FVector::Dist2D(Was[Index], All[Index]->Place())); }
			return false;
		}, Seconds);
		return Most;
	};
	{
		FLane Test;
		UWarUnit* Left = Test.Runner(-1500.f);
		UWarUnit* Right = Test.Runner(1300.f);
		Test.Run(1.f);
		Test.Send(*Left, 0.f);
		Test.Send(*Right, 0.f);
		const float Took = Test.Until([&] { return !Left->Now() && !Right->Now(); }, 30.f);
		Test.Run(6.f);
		const double Moved = Restless(Test, {Left, Right}, 10.f);
		UE_LOG(LogWar, Display, TEXT("both to one place: %.1f s; now at %.0f and %.0f, then %.1f cm"), Took, Left->Place().X, Right->Place().X, Moved);
		TestTrue(TEXT("two sent to one place in the lane from both ends come to rest"), Took > 0.f && Moved < 1.0 && Test.Army->Asleep() == 2);
	}
	{
		FLane Test;
		TArray<UWarUnit*> Group;
		for (int32 Index = 0; Index < 24; ++Index)
		{
			Group.Add(Test.Runner(-2000.f + 110.f * (Index % 6), -200.f + 110.f * (Index / 6)));
		}
		Test.Run(1.f);
		FWarOrder Order;
		Order.Place = FVector(1500.f, 0.f, 0.f);
		Test.Match->Order(1, Group, Order, false);
		const float Took = Test.Until([&] { return !Group.ContainsByPredicate([](const UWarUnit* Each) { return Each->Now() != nullptr; }); }, 60.f);
		Test.Run(8.f);
		const double Moved = Restless(Test, Group, 10.f);
		int32 Through = 0;
		for (const UWarUnit* Each : Group) { Through += Each->Place().X > FLane::HalfLong; }
		UE_LOG(LogWar, Display, TEXT("a group through the lane: %.1f s; %d of 24 through, then %.1f cm"), Took, Through, Moved);
		TestTrue(TEXT("a group goes through the lane, and stands still at its goal"), Took > 0.f && Through == 24 && Moved < 1.0);
		TestEqual(TEXT("all asleep"), Test.Army->Asleep(), 24);
	}
	return true;
}

#endif
