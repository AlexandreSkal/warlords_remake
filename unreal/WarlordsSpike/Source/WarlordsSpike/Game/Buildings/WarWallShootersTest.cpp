#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarWallShooters.h"
#include "Game/Buildings/WarWalls.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "GameFramework/Actor.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A stone wall of eight pieces along X from the middle on: a block, six sections, a block. */
	struct FManned : FWarTestWorld
	{
		UWarBuildings& Buildings = *World->GetSubsystem<UWarBuildings>();
		UWarWallShooters& Shooters = *World->GetSubsystem<UWarWallShooters>();
		UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();
		TArray<UWarBuilding*> Wall;
		TArray<FString> Told;

		explicit FManned(FName Type = TEXT("wall"), int32 Side = 1)
		{
			for (int32 X = 0; X < 8; ++X) { Wall.Add(Buildings.SpawnBuilding(Type, Side, At(X), 0, true)); }
			Buildings.OnTold.AddLambda([this](int32, const FString& Text) { Told.Add(Text); });
		}
		static FVector At(double X, double Y = 0.0) { return FVector(X, Y, 0.0) * UWarWalls::Step(); }
		void Click(const TArray<UWarUnit*>& Units, int32 Piece) { Match->Click(Units[0]->GetSide(), Units, Wall[Piece], Wall[Piece]->Place(), false); }
		/** Goes up and stands there. */
		UWarUnit* Goes(int32 Piece, FName Type = TEXT("dwarf-crossbow"))
		{
			UWarUnit* Made = Unit(Type, 1, At(Piece).X, 500.f);
			Click({Made}, Piece);
			Until([&] { return Made->Upon() != nullptr; }, 25.f);
			return Made;
		}
		int32 Up(const TArray<UWarUnit*>& Units) const { return Units.FilterByPredicate([](const UWarUnit* Each) { return Each->Upon() != nullptr; }).Num(); }
	};
}

WAR_TEST(FWarShootersClimbTest, "Buildings.WallShooters.Climb")
bool FWarShootersClimbTest::RunTest(const FString&)
{
	{
		FManned Test;
		TestEqual(TEXT("one place for every two sections"), Test.Shooters.Places(*Test.Wall[3]).Num(), 3);
		TArray<UWarUnit*> Four;
		for (int32 Index = 0; Index < 4; ++Index) { Four.Add(Test.Unit(TEXT("dwarf-crossbow"), 1, 100.f + 150.f * Index, 500.f)); }
		Test.Click(Four, 3);
		bool bHidden = false;
		Test.Until([&] { bHidden |= Four.ContainsByPredicate([](const UWarUnit* Each) { return Each->Inside() != nullptr; }); return Test.Up(Four) == 3; }, 30.f);
		Test.Run(2.f);
		TestTrue(TEXT("they go in first"), bHidden);
		TestEqual(TEXT("three find a place"), Test.Up(Four), 3);
		TestTrue(TEXT("the fourth hears that it is full"), Test.Told.ContainsByPredicate([](const FString& Each) { return Each.Contains(TEXT("full")); }));
		TSet<int32> Where;
		for (const UWarUnit* Each : Four)
		{
			if (!Each->Upon()) { TestTrue(TEXT("he stays below"), Each->IsOnMap() && UWarCombat::GroundOf(*Each) < 50.f); continue; }
			Where.Add(FMath::RoundToInt32(Each->Place().X / 100.0));
			TestTrue(FString::Printf(TEXT("on the walkway, seen: %.0f"), UWarCombat::GroundOf(*Each)), FMath::IsNearlyEqual(UWarCombat::GroundOf(*Each), 210.f, 15.f) && Each->IsOnMap() && !Each->GetOwner()->IsHidden());
			TestTrue(TEXT("in the middle of the wall"), FMath::Abs(Each->Place().Y) < 5.0 && !Each->Now());
		}
		TestTrue(TEXT("each in the middle of his two sections"), Where.Num() == 3 && Where.Contains(3) && Where.Contains(7) && Where.Contains(11));
		TestEqual(TEXT("all are taken"), Test.Shooters.Places(*Test.Wall[0]).FilterByPredicate([](const FWarWallPlace& Each) { return Each.Unit != nullptr; }).Num(), 3);
	}
	{
		FManned Test;
		UWarUnit* Far = Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 500.f);
		Test.Click({Far}, 6);
		Test.Until([&] { return Far->Inside() != nullptr; }, 15.f);
		TestTrue(TEXT("in through the nearest block"), Far->Inside() == Test.Wall[0]);
		Test.Until([&] { return Far->Upon() != nullptr; }, 15.f);
		TestTrue(FString::Printf(TEXT("out where the click was: %.0f"), Far->Place().X), FMath::IsNearlyEqual(Far->Place().X, 1100.0, 5.0));
		Test.Click({Far}, 1);
		Test.Until([&] { return Far->Upon() && Far->Place().X < 400.0; }, 15.f);
		TestTrue(FString::Printf(TEXT("on along the wall without coming down: %.0f"), Far->Place().X), FMath::IsNearlyEqual(Far->Place().X, 300.0, 5.0));
	}
	{
		FManned Test;
		TArray<UWarBuilding*> Aslant;
		for (int32 Index = 0; Index < 6; ++Index) { Aslant.Add(Test.Buildings.SpawnBuilding(TEXT("wall"), 1, FManned::At(12 + Index, 5 + Index), 0, true)); }
		TestEqual(TEXT("aslant too, one for every two sections"), Test.Shooters.Places(*Aslant[2]).Num(), 2);
		UWarUnit* Up = Test.Unit(TEXT("dwarf-crossbow"), 1, FManned::At(12).X, 1600.f);
		Test.Match->Click(1, {Up}, Aslant[1], Aslant[1]->Place(), false);
		Test.Until([&] { return Up->Upon() != nullptr; }, 25.f);
		TestTrue(FString::Printf(TEXT("he stands in the middle of two aslant: %s"), *Up->Place().ToCompactString()), Up->Upon() && FVector::Dist2D(Up->Place(), FManned::At(13.5, 6.5)) < 5.0);
		Up->Stop();
		FWarCommand Down;
		Down.Verb = TEXT("unload");
		Down.Subject = Aslant[1];
		TestEqual(TEXT("and comes down"), Test.Match->Command(1, Down), FString());
		Test.Run(1.f);
		TestTrue(TEXT("beside it, on the ground"), !Up->Upon() && Up->IsOnMap() && UWarCombat::GroundOf(*Up) < 50.f);
	}
	{
		FManned Test;
		for (const TCHAR* Type : {TEXT("dwarf-infantry"), TEXT("ballista"), TEXT("griffon")})
		{
			TestTrue(FString(Type) + TEXT(" stays below"), !Test.Goes(3, Type)->Upon());
		}
		FManned Wood(TEXT("rampart"));
		TestTrue(TEXT("nobody goes up on wood"), !Wood.Goes(3)->Upon() && Wood.Shooters.Places(*Wood.Wall[3]).IsEmpty());
	}
	return true;
}

WAR_TEST(FWarShootersFightTest, "Buildings.WallShooters.Fight")
bool FWarShootersFightTest::RunTest(const FString&)
{
	FManned Test;
	UWarUnit* Man = Test.Goes(3);
	if (!TestTrue(TEXT("he is up"), Man->Upon() != nullptr)) { return false; }
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 2, Man->Place().X, -160.f);
	UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 2, Man->Place().X, -600.f);
	UWarUnit* Wing = Test.Unit(TEXT("griffon"), 2, Man->Place().X, -900.f);
	Axe->Stance = Bow->Stance = Wing->Stance = EWarStance::StandGround;
	TestFalse(TEXT("a weapon in the hand does not reach him"), Test.Combat.CanAttack(*Axe, *Man) || Test.Combat.InReach(*Axe, *Man));
	TestTrue(TEXT("a missile does, and he reaches both"), Test.Combat.CanAttack(*Bow, *Man) && Test.Combat.CanAttack(*Man, *Axe) && Test.Combat.CanAttack(*Man, *Bow));
	TestTrue(TEXT("and who flies"), Test.Combat.CanAttack(*Wing, *Man));
	TestEqual(TEXT("he stands on high ground"), WarRules::Above(Test.Combat.Fighter(*Man), Test.Combat.Fighter(*Bow)), 1);
	TestEqual(TEXT("and the other below"), WarRules::Above(Test.Combat.Fighter(*Bow), Test.Combat.Fighter(*Man)), -1);
	Wing->GetOwner()->Destroy();
	Axe->MaxHits = Axe->Hits = Man->MaxHits = Man->Hits = Bow->MaxHits = Bow->Hits = 10000.f;
	const FVector Was = Man->Place();
	Bow->Stance = EWarStance::Standard;
	const float Walls = Test.Wall[3]->Hits + Test.Wall[4]->Hits;
	Test.Until([&] { return Axe->Hits + Bow->Hits < 20000.f && Man->Hits < 10000.f; }, 40.f);
	TestTrue(TEXT("he shoots by himself"), Axe->Hits + Bow->Hits < 20000.f);
	TestTrue(FString::Printf(TEXT("the enemy's bolts hit him: %.0f, the wall lost %.0f"), Man->Hits, Walls - Test.Wall[3]->Hits - Test.Wall[4]->Hits), Man->Hits < 10000.f);
	TestTrue(TEXT("he does not leave his place"), Man->Upon() && Man->Place().Equals(Was, 2.0));
	Man->Hurt(20000.f, Bow);
	Test.Run(0.5f);
	TestTrue(TEXT("dead, his place is free"), !Test.Shooters.Places(*Test.Wall[3]).ContainsByPredicate([](const FWarWallPlace& Each) { return Each.Unit != nullptr; }));
	return true;
}

WAR_TEST(FWarShootersDownTest, "Buildings.WallShooters.Down")
bool FWarShootersDownTest::RunTest(const FString&)
{
	const auto Below = [](const UWarUnit* Each) { return !Each->Upon() && Each->IsOnMap() && UWarCombat::GroundOf(*Each) < 50.f && FMath::Abs(Each->Place().Y) > 100.0; };
	{
		FManned Test;
		Test.Buildings.SpawnBuilding(TEXT("tower"), 1, FVector(800.f, 2500.f, 0.f), 0, true);
		UWarUnit* Man = Test.Goes(3);
		FWarOrder Move;
		Move.Place = FVector(700.f, 1500.f, 0.f);
		Test.Match->Order(1, {Man}, Move, false);
		TestTrue(TEXT("an order to walk brings him down"), Test.Until([&] { return FVector::Dist2D(Man->Place(), Move.Place) < 100.0; }, 20.f) > 0.f && Below(Man));

		TArray<UWarUnit*> Two = {Test.Goes(1), Test.Goes(6)};
		TestEqual(TEXT("two are up"), Test.Up(Two), 2);
		FWarCommand Out;
		Out.Verb = TEXT("unload");
		Out.Subject = Test.Wall[3];
		TestFalse(TEXT("not by another side"), Test.Match->Command(2, Out).IsEmpty());
		Out.Units = {Two[1]};
		TestTrue(TEXT("one alone"), Test.Match->Command(1, Out).IsEmpty() && Below(Two[1]) && Two[0]->Upon());
		TestTrue(FString::Printf(TEXT("on the side of the base: %.0f"), Two[1]->Place().Y), Two[1]->Place().Y > 0.0);
		Out.Units.Reset();
		TestTrue(TEXT("and all of the wall"), Test.Match->Command(1, Out).IsEmpty() && Test.Up(Two) == 0 && Below(Two[0]));
		TestFalse(TEXT("then nobody is there"), Test.Match->Command(1, Out).IsEmpty());
	}
	{
		FManned Test;
		UWarUnit* Man = Test.Goes(3);
		UWarUnit* Other = Test.Goes(6);
		const float Had = Man->Hits, OtherHad = Other->Hits;
		Test.Wall[4]->Hurt(100000.f, nullptr);
		Test.Run(0.2f);
		TestTrue(FString::Printf(TEXT("he falls with his section: %.0f of %.0f"), Man->Hits, Had), !Man->Upon() && Man->IsOnMap() && UWarCombat::GroundOf(*Man) < 50.f && FMath::IsNearlyEqual(Man->Hits, Had - 30.f, 1.5f));
		TestTrue(TEXT("the other keeps his place"), Other->Upon() && Other->Hits >= OtherHad);
	}
	{
		FManned Test;
		UWarUnit* Man = Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 300.f);
		Test.Click({Man}, 6);
		Test.Until([&] { return Man->Inside() != nullptr; }, 15.f);
		Man->Stop();
		TestTrue(TEXT("called back on his way he comes out"), Man->IsOnMap() && !Man->Upon() && !Man->GetOwner()->IsHidden());
		Test.Run(10.f);
		TestTrue(TEXT("and stays out"), Below(Man));
	}
	return true;
}

#endif
