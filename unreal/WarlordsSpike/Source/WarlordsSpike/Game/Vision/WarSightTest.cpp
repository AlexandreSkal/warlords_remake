#include "Game/Vision/WarSight.h"

#include "EngineUtils.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/WarPlayerController.h"
#include "Game/WarSide.h"
#include "RTSCameraComponent.h"
#include "RTSSelectionRings.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A map of 120 cells with the fog on, seen by side 1. */
	struct FSightWorld : FWarHudWorld
	{
		UWarSight& Sight;

		FSightWorld(EWarFog Kind = EWarFog::Hidden) : Sight(*World->GetSubsystem<UWarSight>()), Kind(Kind) {}

		/** After the ground is laid. */
		void Begin()
		{
			Sight.Begin(Kind, 12000.f);
			Sight.LookAs(1);
			Run(0.5f);
		}

		/** Ground 3 m higher from X0 to X1. */
		void Raise(float X0, float X1, float Y0 = -4000.f, float Y1 = 4000.f)
		{
			AStaticMeshActor* Rock = Block((X0 + X1) / 2.f, (Y0 + Y1) / 2.f);
			Rock->SetActorLocation(FVector((X0 + X1) / 2.f, (Y0 + Y1) / 2.f, 200.f));
			Rock->SetActorScale3D(FVector((X1 - X0) / 100.f, (Y1 - Y0) / 100.f, 2.f));
		}

		bool Sees(float X, float Y = 100.f) const { return Sight.Sees(1, FVector(X, Y, 0.f)); }

		EWarFog Kind;
	};

	bool IsHidden(const UWarBody& Body)
	{
		bool bAny = false;
		Body.GetOwner()->ForEachComponent<UMeshComponent>(false, [&](const UMeshComponent* Part) { bAny |= !Part->bHiddenInGame; });
		return !bAny;
	}
}

WAR_TEST(FWarTeamMarksTest, "Vision.TeamMarks")
bool FWarTeamMarksTest::RunTest(const FString&)
{
	FSightWorld Test;
	UWarUnit* Mine = Test.Unit(TEXT("dwarf-infantry"), 1, 100.f, 100.f);
	UWarUnit* Near = Test.Unit(TEXT("dwarf-infantry"), 2, 900.f, 100.f);
	UWarUnit* Far = Test.Unit(TEXT("dwarf-infantry"), 2, 9000.f, 100.f);
	Test.Begin();
	AWarPlayerController* Player = Test.World->SpawnActor<AWarPlayerController>();
	const auto MarkOf = [&](const UWarUnit* Unit) -> TOptional<RTSSelection::FMark>
	{
		for (const RTSSelection::FMark& Each : URTSCameraComponent::Marks(*Player))
		{
			if (Each.Body == Unit->GetOwner()) { return Each; }
		}
		return {};
	};
	TestTrue(TEXT("its own in its colour"), MarkOf(Mine) && MarkOf(Mine)->Colour.Equals(Test.Match->Side(1)->Colour) && !MarkOf(Mine)->bSelected);
	TestTrue(TEXT("the enemy in his"), MarkOf(Near) && MarkOf(Near)->Colour.Equals(Test.Match->Side(2)->Colour));
	TestFalse(TEXT("nothing tells of an enemy in the fog"), MarkOf(Far).IsSet());
	Player->Select({Mine});
	TestTrue(TEXT("selected"), MarkOf(Mine) && MarkOf(Mine)->bSelected && !MarkOf(Near)->bSelected);
	Near->Hurt(10000.f, nullptr);
	TestFalse(TEXT("the dead have none"), MarkOf(Near).IsSet());
	return true;
}

WAR_TEST(FWarSightRadiusTest, "Vision.Radius")
bool FWarSightRadiusTest::RunTest(const FString&)
{
	FSightWorld Test;
	UWarUnit* Dwarf = Test.Unit(TEXT("dwarf-infantry"), 1, 100.f, 100.f);
	TestTrue(TEXT("without fog all is seen"), Test.Sees(9000.f));
	Test.Begin();
	// T248, 30 and 31. A cell is 2 m.
	TestEqual(TEXT("Infantry sees 7 cells"), UWarSight::Of(*Dwarf), 1400.f);
	TestEqual(TEXT("a Runner 13"), UWarSight::Of(*Test.Unit(TEXT("dwarf-runner"), 2, 9000.f, 9000.f)), 2600.f);
	TestTrue(TEXT("seen at 7 cells, not at 8"), Test.Sees(1500.f) && !Test.Sees(1700.f));
	TestTrue(TEXT("a circle: not the corner"), !Test.Sees(1300.f, 1300.f) && Test.Sees(900.f, 900.f));
	TestTrue(TEXT("black land beyond"), Test.Sight.Knows(1, FVector(1500.f, 100.f, 0.f)) && !Test.Sight.Knows(1, FVector(1700.f, 100.f, 0.f)));
	Dwarf->GetOwner()->SetActorLocation(FVector(-5000.f, 100.f, 65.f));
	Test.Run(0.5f);
	TestTrue(TEXT("land left behind is known, not seen"), !Test.Sees(1500.f) && Test.Sight.Knows(1, FVector(1500.f, 100.f, 0.f)));

	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 5000.f, -5000.f);
	const float Edge = 5000.f + Citadel->Radius();
	Test.Run(0.5f);
	TestTrue(TEXT("a Citadel sees 10 cells from its walls"), Test.Sees(Edge + 1900.f, -5000.f) && !Test.Sees(Edge + 2300.f, -5000.f));
	Citadel->Level = 2;
	Test.Run(0.5f);
	TestTrue(TEXT("13 at level 2"), Test.Sees(Edge + 2500.f, -5000.f) && !Test.Sees(Edge + 2900.f, -5000.f));
	const FVector Corner(-7000.f, 5000.f, 0.f);
	TestTrue(TEXT("the fog lies on the map of the screen as the dots do"), FVector2D(Test.Sight.PixelAt(Corner)).Equals(FWarMapView().ToMap(Corner) * 120.0, 1.0));
	Test.Sight.Reveal();
	TestTrue(TEXT("after the match all is seen"), Test.Sees(9000.f));

	FSightWorld Open(EWarFog::Known);
	Open.Unit(TEXT("dwarf-infantry"), 1, 100.f, 100.f);
	Open.Begin();
	TestTrue(TEXT("a known map is not seen"), Open.Sight.Knows(1, FVector(9000.f, 100.f, 0.f)) && !Open.Sees(9000.f));
	return true;
}

WAR_TEST(FWarSightCliffTest, "Vision.Cliff")
bool FWarSightCliffTest::RunTest(const FString&)
{
	FSightWorld Test;
	Test.Raise(1000.f, 3000.f);          // a table with cliffs
	Test.Raise(-700.f, -500.f);          // a bank to look over
	AStaticMeshActor* Ramp = Test.Block(0.f, 0.f); // 3 m up over 12 m, to a hill of its own
	Ramp->SetActorLocationAndRotation(FVector(600.f, 7000.f, 150.f) - FRotator(14.036f, 0.f, 0.f).RotateVector(FVector(0.f, 0.f, 50.f)), FRotator(14.036f, 0.f, 0.f));
	Ramp->SetActorScale3D(FVector(12.4f, 10.f, 1.f));
	Test.Raise(1200.f, 3000.f, 6500.f, 7500.f);
	Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 100.f);
	Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 7000.f);
	Test.Begin();
	TestTrue(TEXT("from below: the foot, not the top"), Test.Sees(700.f) && !Test.Sees(1300.f));
	TestTrue(TEXT("not the top of the bank, but the low land behind it"), !Test.Sees(-600.f) && Test.Sees(-900.f));
	TestTrue(TEXT("up a slope he sees the top"), Test.Sees(1500.f, 7000.f));
	UWarUnit* Above = Test.Match->SpawnUnit(TEXT("dwarf-infantry"), 1, FVector(1500.f, 100.f, 300.f));
	Test.Run(0.5f);
	TestTrue(TEXT("an ally on top shows it"), Test.Sees(1300.f) && Test.Sees(2100.f));
	TestTrue(TEXT("and sees down"), Test.Sees(500.f));
	Above->GetOwner()->Destroy();
	Test.Run(0.5f);
	TestTrue(TEXT("dark again without him"), !Test.Sees(1300.f));
	Test.Unit(TEXT("griffon"), 1, 300.f, 300.f);
	Test.Run(0.5f);
	TestTrue(TEXT("a flier shows it"), Test.Sees(1300.f));
	return true;
}

WAR_TEST(FWarSightMemoryTest, "Vision.Memory")
bool FWarSightMemoryTest::RunTest(const FString&)
{
	FSightWorld Test;
	UWarBuildings& Works = *Test.World->GetSubsystem<UWarBuildings>();
	const auto Standing = [&]
	{
		int32 Count = 0;
		for (TActorIterator<AActor> It(Test.World); It; ++It)
		{
			// Of plain shapes or, as the Armory since T402, with a model; a mine is no building.
			if (It->IsA<AWarMineSite>() || !(It->IsA<AWarPlainBuilding>() || It->IsA<ARTSBuilding>()))
			{
				continue;
			}
			bool bAny = false;
			It->ForEachComponent<UStaticMeshComponent>(false, [&](const UStaticMeshComponent* Part) { bAny |= Part->GetStaticMesh() && Part->IsVisible() && !Part->bHiddenInGame; });
			Count += bAny;
		}
		return Count;
	};
	UWarUnit* Scout = Test.Unit(TEXT("dwarf-infantry"), 1, 100.f, 100.f);
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 600.f, 900.f);
	Foe->GetOwner()->SetActorTickEnabled(false);
	UWarBuilding* Armory = Works.SpawnBuilding(TEXT("armory"), 2, FVector(1400.f, 0.f, 0.f), 0, true);
	UWarBuilding* Unknown = Works.SpawnBuilding(TEXT("armory"), 2, FVector(8000.f, 0.f, 0.f), 0, true);
	UWarMine* Mine = Test.World->GetSubsystem<UWarEconomy>()->SpawnMine(EWarResource::Gold, 2, FVector(0.f, -1000.f, 0.f));
	const AWarMineSite* Site = CastChecked<AWarMineSite>(Mine->GetOwner());
	// A mine with a model wears the colour of its side; one of plain shapes flies a flag.
	const auto Taken = [&] { return Site->Finished ? Site->GetBanners().Equals(Test.Match->Side(2)->Colour) : Site->Flag->IsVisible(); };
	const auto Go = [&](float X, float Y)
	{
		Test.Match->Order(1, {Scout}, FWarOrder(), false);
		Scout->Stop();
		Scout->GetOwner()->SetActorLocation(FVector(X, Y, 65.f));
		Foe->Hits = Foe->MaxHits;
		Test.Run(0.5f);
	};
	Test.Begin();
	Scout->Stance = Foe->Stance = EWarStance::StandGround;
	TestTrue(TEXT("what he sees shows"), !IsHidden(*Foe) && !IsHidden(*Armory) && !IsHidden(*Mine) && Test.Sight.Sees(1, *Armory));
	TestTrue(TEXT("what he never saw does not"), IsHidden(*Unknown) && !Test.Sight.Shows(1, *Unknown));

	Go(-6000.f, 6000.f);
	TestTrue(TEXT("a unit out of sight is gone"), IsHidden(*Foe) && !Test.Sight.Shows(1, *Foe));
	TestTrue(TEXT("a building stays, known but not seen"), !IsHidden(*Armory) && !Test.Sight.Sees(1, *Armory) && Test.Sight.Shows(1, *Armory));
	const float Hits = Armory->Hits;
	Armory->Hurt(100.f, nullptr);
	Mine->SetSide(2);
	Mine->Show();
	Test.Run(0.5f);
	const FWarPanel Panel = WarHud::Panel(*Test.Match, 1, {Armory});
	TestEqual(TEXT("its panel tells what he saw"), Panel.Hits, Hits);
	TestFalse(TEXT("a mine taken in the dark does not show it"), Taken());
	Go(100.f, 100.f);
	TestEqual(TEXT("seen again it is as it is"), WarHud::Panel(*Test.Match, 1, {Armory}).Hits, Hits - 100.f);
	TestTrue(TEXT("and the mine shows who took it"), Taken());

	Go(-6000.f, 6000.f);
	Armory->Hurt(100000.f, nullptr);
	Test.Run(40.f); // its rubble is gone too
	TestEqual(TEXT("a building that fell in the dark still stands for him"), Standing(), 1);
	TestTrue(TEXT("and on his map"), Test.Sight.Memories(1).ContainsByPredicate([](const FWarMemory* Each) { return Each->bGone && Each->Type == TEXT("armory"); }));
	Go(100.f, 100.f);
	TestEqual(TEXT("until he looks"), Standing(), 0);
	TestFalse(TEXT("the map forgets it"), Test.Sight.Memories(1).ContainsByPredicate([](const FWarMemory* Each) { return Each->bGone; }));
	Test.Sight.Reveal();
	TestTrue(TEXT("after the match the unknown one shows"), !IsHidden(*Unknown));
	return true;
}

WAR_TEST(FWarSightOrdersTest, "Vision.Orders")
bool FWarSightOrdersTest::RunTest(const FString&)
{
	FSightWorld Test;
	AWarPlayerController* Player = Test.World->SpawnActor<AWarPlayerController>();
	UWarUnit* Own = Test.Unit(TEXT("dwarf-infantry"), 1, 100.f, 100.f);
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 3100.f, 100.f);
	Foe->Stance = EWarStance::StandGround;
	Test.Begin();
	FWarOrder Attack;
	Attack.Kind = EWarOrder::Attack;
	Attack.Target = Foe;
	Player->Select({Foe});
	TestTrue(TEXT("what is not seen cannot be selected"), Player->Selection().IsEmpty());
	Player->Order({Own}, Attack, false);
	TestTrue(TEXT("nor attacked"), Own->Now() == nullptr);
	Test.Run(1.f);
	TestTrue(TEXT("nor does he go there"), Own->Place().X < 200.f);

	UWarUnit* Scout = Test.Unit(TEXT("dwarf-infantry"), 1, 3100.f, 1300.f);
	Scout->Stance = EWarStance::StandGround;
	Test.Run(0.5f);
	Player->Select({Foe});
	TestEqual(TEXT("with a scout near it, it can"), Player->Selection().Num(), 1);
	Player->Order({Own}, Attack, false);
	TestTrue(TEXT("and be attacked"), Own->Doing(EWarOrder::Attack));
	FWarOrder Then;
	Then.Place = FVector(100.f, 3000.f, 0.f);
	Player->Order({Own}, Then, true);
	Scout->GetOwner()->Destroy();
	Test.Run(0.5f);
	TestTrue(TEXT("out of sight he goes on to where it was"), Own->Doing(EWarOrder::AttackMove) && FVector::Dist2D(Own->Now()->Place, Foe->Place()) < 100.f && !Own->Now()->Target);
	TestTrue(TEXT("and then to the rest of his orders"), Own->Queue().Num() == 2 && Own->Queue()[1].Kind == EWarOrder::Move);

	Test.Match->Side(1)->bComputer = true;
	Attack.Kind = EWarOrder::Attack;
	Test.Match->Order(1, {Own}, Attack, false);
	Test.Run(0.5f);
	TestTrue(TEXT("a computer plays as before"), Own->Doing(EWarOrder::Attack));
	return true;
}

WAR_TEST(FWarSightShotTest, "Vision.Shots")
bool FWarSightShotTest::RunTest(const FString&)
{
	// Nobody fights whom his side does not see, neither a player nor a computer (T724).
	for (const bool bComputer : {false, true})
	{
		const auto Say = [&](const TCHAR* What) { return FString(bComputer ? TEXT("computer: ") : TEXT("player: ")) + What; };
		const auto Above = [](FSightWorld& Test)
		{
			UWarUnit* Made = Test.Match->SpawnUnit(TEXT("dwarf-infantry"), 2, FVector(1400.f, 100.f, 300.f));
			Made->Hits = Made->MaxHits = 100000.f;
			Made->Stance = EWarStance::StandGround;
			return Made;
		};
		FSightWorld Test;
		Test.Match->Side(1)->bComputer = bComputer;
		Test.Raise(1000.f, 3000.f); // a table with cliffs: from its foot nobody sees who stands on it
		UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 1, 300.f, 100.f);
		Bow->Hits = Bow->MaxHits = 100000.f;
		Bow->Stance = EWarStance::StandGround;
		UWarUnit* Foe = Above(Test);
		Test.Begin();
		UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
		TestFalse(Say(TEXT("he does not see him")), Test.Sight.Sees(1, *Foe));
		TestTrue(Say(TEXT("so he does not shoot")), Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 6.f) < 0.f);
		UWarUnit* Eyes = Test.Unit(TEXT("griffon"), 1, 300.f, 900.f); // it looks over every cliff
		Eyes->Stance = EWarStance::Cowardly;
		TestTrue(Say(TEXT("another of his side shows him")), Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 6.f) >= 0.f);

		FSightWorld Open;
		Open.Match->Side(1)->bComputer = bComputer;
		Open.Raise(1000.f, 3000.f);
		Open.Unit(TEXT("dwarf-crossbow"), 1, 300.f, 100.f)->Stance = EWarStance::StandGround;
		Above(Open);
		UWarMissiles& Shots = *Open.World->GetSubsystem<UWarMissiles>();
		TestTrue(Say(TEXT("without fog he shoots at once")), Open.Until([&] { return !Shots.InTheAir().IsEmpty(); }, 6.f) >= 0.f);
	}
	{
		// Sent at one he does not see he goes nearer instead of shooting.
		FSightWorld Test;
		Test.Match->Side(1)->bComputer = true; // the order of a player goes on to the place instead
		Test.Raise(1000.f, 3000.f);
		UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 100.f);
		UWarUnit* Foe = Test.Match->SpawnUnit(TEXT("dwarf-infantry"), 2, FVector(1400.f, 100.f, 300.f));
		Foe->Stance = EWarStance::StandGround;
		Test.Begin();
		FWarOrder Attack;
		Attack.Kind = EWarOrder::Attack;
		Attack.Target = Foe;
		Test.Match->Order(1, {Bow}, Attack, false);
		Test.Run(4.f);
		TestTrue(FString::Printf(TEXT("he goes nearer: %.0f"), Bow->Place().X), Bow->Place().X > 250.0 && Test.World->GetSubsystem<UWarMissiles>()->InTheAir().IsEmpty());
	}
	return true;
}

#endif
