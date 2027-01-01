#include "Game/Buildings/WarBuilding.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarStones.h"
#include "Game/Economy/WarMine.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "HAL/IConsoleManager.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	struct FCombatWorld : FWarTestWorld
	{
		UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();
		UWarMissiles& Missiles = *World->GetSubsystem<UWarMissiles>();

		/** One that stands there and takes it. */
		UWarUnit* Dummy(FName Type, int32 Side, float X, float Y, float Hits = 100000.f)
		{
			UWarUnit* Made = Unit(Type, Side, X, Y);
			Made->Hits = Made->MaxHits = Hits;
			Occupy(*Made);
			return Made;
		}
		/** A move order makes a unit deaf to the fight; this one ends nowhere near. */
		void Occupy(UWarUnit& Busy)
		{
			Match->Teach(EWarOrder::Garrison, [](UWarUnit&, FWarOrder&, float) { return EWarStep::Going; });
			FWarOrder Wait;
			Wait.Kind = EWarOrder::Garrison;
			Busy.Give(Wait);
		}
		void Order(UWarUnit& Who, EWarOrder Kind, UWarBody* Target, const FVector& Place = FVector::ZeroVector, bool bQueue = false)
		{
			FWarOrder Given;
			Given.Kind = Kind;
			Given.Target = Target;
			Given.Place = Place;
			Match->Order(Who.GetSide(), {&Who}, Given, bQueue);
		}
		template <class T> T* Thing(float X, float Y, TFunctionRef<void(T&)> Prepare)
		{
			AStaticMeshActor* Actor = World->SpawnActor<AStaticMeshActor>(FVector(X, Y, 0.f), FRotator::ZeroRotator);
			Actor->SetMobility(EComponentMobility::Movable);
			T* Made = NewObject<T>(Actor);
			Prepare(*Made);
			Made->RegisterComponent();
			return Made;
		}
		UWarBuilding* Building(FName Type, int32 Side, float X, float Y)
		{
			return Thing<UWarBuilding>(X, Y, [&](UWarBuilding& Made)
			{
				Made.Setup(*FWarCatalog::Get().Building(Type), Side);
				Made.Built = 1.f;
			});
		}
		static float Apart(const UWarBody& A, const UWarBody& B) { return FVector::Dist2D(A.Place(), B.Place()); }
	};
}

WAR_TEST(FWarCombatSurroundedTest, "Combat.Surrounded")
bool FWarCombatSurroundedTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Surrounded = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 0.f);
	for (int32 I = 0; I < 8; ++I)
	{
		const float Angle = I * UE_PI / 4.f;
		Test.Dummy(TEXT("dwarf-infantry"), 1, 144.f * FMath::Cos(Angle), 144.f * FMath::Sin(Angle));
	}
	UWarUnit* Rear = Test.Unit(TEXT("dwarf-infantry"), 1, -360.f, 0.f);
	Test.Run(0.6f);
	TestTrue(TEXT("initially only the surrounded enemy is visible"), Test.Combat.Victim(*Rear) == Surrounded);
	UWarUnit* Open = Test.Dummy(TEXT("dwarf-infantry"), 2, -360.f, 440.f);
	TestTrue(TEXT("an autonomous fighter attacks the exposed enemy instead of waiting"), Test.Until([&] { return Open->Hits < Open->MaxHits; }, 8.f) >= 0.f);
	return true;
}

WAR_TEST(FWarCombatNextFightTest, "Combat.NextFight")
bool FWarCombatNextFightTest::RunTest(const FString&)
{
	// No place is left around the nearest enemy; the next one stands farther than it looks for a place (T713).
	FCombatWorld Test;
	Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 0.f);
	for (int32 I = 0; I < 8; ++I)
	{
		const float Angle = I * UE_PI / 4.f;
		Test.Dummy(TEXT("dwarf-infantry"), 1, 144.f * FMath::Cos(Angle), 144.f * FMath::Sin(Angle));
	}
	UWarUnit* Next = Test.Dummy(TEXT("dwarf-infantry"), 2, -360.f, 1700.f);
	UWarUnit* Rear = Test.Unit(TEXT("dwarf-infantry"), 1, -360.f, 0.f);
	Test.Order(*Rear, EWarOrder::AttackMove, nullptr, FVector(600.f, 0.f, 0.f));
	TestTrue(TEXT("he goes on to the next enemy instead of waiting"), Test.Until([&] { return Next->Hits < Next->MaxHits; }, 15.f) >= 0.f);
	return true;
}

WAR_TEST(FWarCombatTooNearTest, "Combat.TooNear")
bool FWarCombatTooNearTest::RunTest(const FString&)
{
	// An engine cannot hit who stands right before it: it shoots at another in its range (T713).
	FCombatWorld Test;
	UWarUnit* Engine = Test.Unit(TEXT("ballista"), 1, 0.f, 0.f);
	Test.Dummy(TEXT("orc"), 2, 700.f, 0.f);
	UWarUnit* Far = Test.Dummy(TEXT("orc"), 2, 2000.f, 300.f);
	const FVector2f Range = Test.Combat.ShotReach(*Engine);
	TestTrue(FString::Printf(TEXT("only the far one is in its range, %.0f to %.0f cm"), Range.X, Range.Y), Range.X > 750.f && Range.X < 1900.f && Range.Y > 2100.f);
	Test.Run(1.f);
	TestTrue(TEXT("it aims at him"), Test.Combat.Victim(*Engine) == Far);
	return true;
}

WAR_TEST(FWarCombatEngineBackTest, "Combat.EngineBack")
bool FWarCombatEngineBackTest::RunTest(const FString&)
{
	// An engine falls back from who comes too near, until it can shoot at him (T717).
	{
		FCombatWorld Test;
		UWarUnit* Engine = Test.Unit(TEXT("ballista"), 1, 0.f, 0.f);
		UWarUnit* Near = Test.Dummy(TEXT("orc"), 2, 700.f, 0.f);
		const float Took = Test.Until([&] { return Near->Hits < Near->MaxHits; }, 25.f);
		TestTrue(FString::Printf(TEXT("it goes back and shoots: %.1f s, now %.0f cm away"), Took, Test.Apart(*Engine, *Near)), Took > 0.f && Engine->Place().X < -200.0);
		const FVector Stands = Engine->Place();
		Test.Run(4.f);
		TestTrue(TEXT("and stays where it can shoot"), FVector::Dist2D(Stands, Engine->Place()) < 200.0);
	}
	{
		FCombatWorld Test;
		UWarUnit* Engine = Test.Unit(TEXT("ballista"), 1, 0.f, 0.f);
		Test.Dummy(TEXT("orc"), 2, 350.f, 0.f);
		Test.Dummy(TEXT("orc"), 2, 2000.f, 300.f);
		Test.Run(6.f);
		TestTrue(FString::Printf(TEXT("it leaves one who has arrived although it can shoot at another: %.0f"), Engine->Place().X), Engine->Place().X < -150.0);
	}
	for (const bool bOrder : {false, true})
	{
		FCombatWorld Test;
		UWarUnit* Engine = Test.Unit(TEXT("ballista"), 1, 0.f, 0.f);
		Test.Dummy(TEXT("orc"), 2, 500.f, 0.f);
		if (bOrder) { Test.Order(*Engine, EWarOrder::Hold, nullptr); }
		else { Engine->Stance = EWarStance::StandGround; }
		Test.Run(3.f);
		TestTrue(TEXT("told to stand, it stands"), FVector::Dist2D(Engine->Place(), FVector::ZeroVector) < 30.0);
	}
	return true;
}

WAR_TEST(FWarCombatRearRankTest, "Combat.RearRank")
bool FWarCombatRearRankTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Enemy = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 0.f);
	// Five stationary allies occupy the whole near half of the target's perimeter.
	for (const FVector2D& P : {FVector2D(-144, 0), FVector2D(-102, 102), FVector2D(-102, -102), FVector2D(0, 144), FVector2D(0, -144)})
	{
		Test.Dummy(TEXT("dwarf-infantry"), 1, P.X, P.Y);
	}
	UWarUnit* Rear = Test.Unit(TEXT("dwarf-infantry"), 1, -360.f, 0.f);
	Test.Order(*Rear, EWarOrder::Attack, Enemy);
	Test.Run(1.f);
	TestTrue(FString::Printf(TEXT("second rank rounds the occupied arc: %.1f, %.1f"), Rear->Place().X, Rear->Place().Y), FMath::Abs(Rear->Place().Y) > 50.f);
	TestTrue(TEXT("finds the open side and attacks the ordered enemy"), Test.Until([&] { return Enemy->Hits < Enemy->MaxHits; }, 10.f) >= 0.f);
	return true;
}

WAR_TEST(FWarCombatAdvanceTest, "Combat.Advance")
bool FWarCombatAdvanceTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Enemy = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 0.f);
	// The centre lane fits the infantryman's body, but not two full swing margins.
	for (float Y : {-110.f, 110.f})
	{
		Test.Dummy(TEXT("dwarf-infantry"), 1, -144.f, Y);
		Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, Y);
	}
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, -320.f, 0.f);
	Test.Order(*Axe, EWarOrder::Attack, Enemy);
	Test.Run(0.7f);
	TestTrue(FString::Printf(TEXT("advances along an open lane, X %.1f"), Axe->Place().X), Axe->Place().X > -270.f);
	TestTrue(TEXT("attacks without waiting for the enemy to approach"), Test.Until([&] { return Enemy->Hits < Enemy->MaxHits; }, 6.f) >= 0.f);
	return true;
}

WAR_TEST(FWarCombatShoulderTest, "Combat.Shoulder")
bool FWarCombatShoulderTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Enemy = Test.Dummy(TEXT("ogre"), 2, 0.f, 0.f);
	UWarUnit* A = Test.Unit(TEXT("dwarf-infantry"), 1, -110.f, -46.f);
	UWarUnit* B = Test.Unit(TEXT("dwarf-infantry"), 1, -110.f, 46.f);
	Test.Order(*A, EWarOrder::Attack, Enemy);
	Test.Order(*B, EWarOrder::Attack, Enemy);
	Test.Run(1.f);
	const double Gap = Test.Apart(*A, *B) - A->Radius() - B->Radius();
	TestTrue(FString::Printf(TEXT("allies already in range leave space to swing: %.1f cm"), Gap), Gap > 20.f);
	TestTrue(TEXT("both stay within striking distance"), Test.Combat.InReach(*A, *Enemy) && Test.Combat.InReach(*B, *Enemy));
	return true;
}

WAR_TEST(FWarCombatRoomTest, "Combat.Room")
bool FWarCombatRoomTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Enemy = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 0.f);
	Test.Dummy(TEXT("dwarf-infantry"), 1, -130.f, 0.f);
	UWarUnit* Left = Test.Unit(TEXT("dwarf-infantry"), 1, -400.f, -55.f);
	UWarUnit* Right = Test.Unit(TEXT("dwarf-infantry"), 1, -400.f, 55.f);
	Test.Order(*Left, EWarOrder::Attack, Enemy);
	Test.Order(*Right, EWarOrder::Attack, Enemy);
	Test.Run(0.4f);
	TestTrue(FString::Printf(TEXT("split around the occupied front instead of both turning the same way: %.1f, %.1f"), Left->Place().Y, Right->Place().Y),
		Left->Place().Y < -60.f && Right->Place().Y > 60.f);
	TestTrue(TEXT("both find a place to strike"), Test.Until([&] { return Test.Combat.InReach(*Left, *Enemy) && Test.Combat.InReach(*Right, *Enemy); }, 8.f) >= 0.f);
	return true;
}

WAR_TEST(FWarCombatFlankTest, "Combat.Flank")
bool FWarCombatFlankTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Enemy = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 0.f);
	UWarUnit* Guard = Test.Dummy(TEXT("dwarf-infantry"), 1, -130.f, 0.f);
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, -360.f, 0.f);
	Test.Order(*Axe, EWarOrder::Attack, Enemy);
	Test.Run(0.2f);
	TestTrue(FString::Printf(TEXT("starts going around the ally already fighting in front at %.2f %.2f"), Axe->Place().X, Axe->Place().Y), FMath::Abs(Axe->Place().Y) > 0.25f * (Axe->Place().X + 360.f));
	TestTrue(TEXT("reaches the exposed side and lands a blow"), Test.Until([&] { return Enemy->Hits < Enemy->MaxHits; }, 8.f) >= 0.f);
	TestTrue(TEXT("keeps clear of the front rank"), Test.Apart(*Axe, *Guard) >= Axe->Radius() + Guard->Radius() - 3.f);
	return true;
}

WAR_TEST(FWarCombatTurnTest, "Combat.Turn")
bool FWarCombatTurnTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* Enemy = Test.Dummy(TEXT("dwarf-infantry"), 2, -120.f, 0.f);
	Axe->GetOwner()->SetActorRotation(FRotator::ZeroRotator);
	Test.Order(*Axe, EWarOrder::Attack, Enemy);
	Test.Run(War::StepSeconds);
	const float Turn = FMath::Abs(Axe->GetOwner()->GetActorRotation().Yaw);
	TestTrue(TEXT("starts turning without snapping backwards"), Turn > 0.f && Turn < 90.f);
	Test.Run(0.4f);
	TestTrue(TEXT("faces the opponent during the swing"), Axe->GetOwner()->GetActorForwardVector().X < -0.99f);
	return true;
}

WAR_TEST(FWarCombatAttackTest, "Combat.Attack")
bool FWarCombatAttackTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* Target = Test.Dummy(TEXT("dwarf-infantry"), 2, 600.f, 0.f);
	TArray<double> Times;
	TSet<int32> Amounts;
	Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody* By)
	{
		if (&Body == Target && By == Axe) { Times.Add(Test.Match->Seconds()); Amounts.Add(Amount); }
	});
	Test.Match->Click(1, {Axe}, Target, FVector::ZeroVector, false);
	TestTrue(TEXT("a right click on an enemy attacks"), Axe->Doing(EWarOrder::Attack) && Axe->Now()->Target == Target);
	Test.Run(60.f);
	TestTrue(TEXT("he walked up"), Test.Apart(*Axe, *Target) < 200.f);
	if (TestTrue(FString::Printf(TEXT("strikes many times: %d"), Times.Num()), Times.Num() > 25))
	{
		TestTrue(FString::Printf(TEXT("a blow every 1.9 s: %.3f"), (Times.Last() - Times[0]) / (Times.Num() - 1)), FMath::IsNearlyEqual((Times.Last() - Times[0]) / (Times.Num() - 1), 1.9, 0.01));
	}
	TestTrue(TEXT("a miss does 1, a marginal hit 5, a good one 10"), Amounts.Contains(1) && Amounts.Contains(5) && Amounts.Contains(10));
	TestTrue(TEXT("and nothing between"), Amounts.Difference({1, 5, 10, 20, 40}).IsEmpty());

	Target->Hurt(1000000.f, nullptr);
	Test.Run(2.5f);
	TestNull(TEXT("the order ends with the target"), Axe->Now());

	// A neutral mine may be attacked too, but nobody does it by himself.
	UWarMine* Mine = Test.Thing<UWarMine>(600.f, 1000.f, [](UWarMine& Made) { Made.SetupMine(EWarResource::Gold, 1); Made.Hits = Made.MaxHits = 400.f; });
	Test.Run(5.f);
	TestEqual(TEXT("a mine is left alone"), Mine->Hits, 400.f);
	Test.Order(*Axe, EWarOrder::Attack, Mine);
	Test.Run(15.f);
	TestTrue(TEXT("until told"), Mine->Hits < 400.f);
	return true;
}

WAR_TEST(FWarCombatIdleTest, "Combat.Stances")
bool FWarCombatIdleTest::RunTest(const FString&)
{
	{
		FCombatWorld Test;
		UWarUnit* Guard = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 1500.f, 0.f, 10.f);
		TestTrue(TEXT("an idle unit fights an enemy near"), Test.Until([&] { return !Foe->IsAlive(); }, 60.f) > 0.f);
		TestTrue(TEXT("and walks back to its post"), Test.Until([&] { return Guard->Place().X < 120.f; }, 15.f) >= 0.f);

		UWarUnit* Far = Test.Dummy(TEXT("dwarf-infantry"), 2, 2800.f, 0.f);
		Test.Run(3.f);
		TestEqual(TEXT("13 cells away is not near"), Far->Hits, 100000.f);
		FWarOrder Move;
		Move.Place = FVector(2700.f, 300.f, 0.f);
		Test.Match->Order(1, {Guard}, Move, false);
		Test.Run(7.f);
		TestTrue(TEXT("on a move it strikes nobody"), Far->Hits == 100000.f && Guard->Doing(EWarOrder::Move));
		TestTrue(TEXT("at the end it does"), Test.Until([&] { return Far->Hits < 100000.f; }, 10.f) > 0.f);
	}
	{
		FCombatWorld Test;
		UWarUnit* Post = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		FWarCommand Stand;
		Stand.Verb = TEXT("stance");
		Stand.What = TEXT("StandGround");
		Stand.Units = {Post};
		TestTrue(TEXT("the command sets a stance"), Test.Match->Command(1, Stand).IsEmpty() && Post->Stance == EWarStance::StandGround);
		Stand.What = TEXT("Dancing");
		TestFalse(TEXT("an unknown one is refused"), Test.Match->Command(1, Stand).IsEmpty());
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 600.f, 0.f);
		Test.Run(3.f);
		TestTrue(TEXT("standing ground it does not walk"), Post->Place().Size2D() < 5.f && Foe->Hits == 100000.f);
		Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 120.f, 1.f);
		TestTrue(TEXT("but strikes what it reaches"), Test.Until([&] { return Test.Match->Bodies().Num() < 3; }, 20.f) > 0.f);
	}
	{
		FCombatWorld Test;
		UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
		TestTrue(TEXT("a builder is a coward"), Smith->Stance == EWarStance::Cowardly);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 800.f, 0.f);
		Test.Run(5.f);
		TestTrue(TEXT("he runs"), Test.Apart(*Smith, *Foe) > 1500.f);
		Foe->Hurt(1000000.f, nullptr);
		TestTrue(TEXT("and comes back when it is quiet"), Test.Until([&] { return Smith->Place().Size2D() < 120.f; }, 30.f) > 0.f);
	}
	{
		FCombatWorld Test;
		UWarUnit* Defender = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		Test.Combat.SetStance(*Defender, EWarStance::Aggressive);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 1200.f, 0.f, 5.f);
		Test.Until([&] { return !Foe->IsAlive(); }, 60.f);
		Test.Run(5.f);
		TestTrue(TEXT("an aggressive unit stays where the fight ended"), Defender->Place().X > 900.f);
	}
	return true;
}

WAR_TEST(FWarCombatTieTest, "Combat.ContactTie")
bool FWarCombatTieTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	const float Width = 2.f * Axe->Radius();
	UWarUnit* Far = Test.Dummy(TEXT("dwarf-infantry"), 2, Width + 175.f, 0.f);
	Test.Run(War::StepSeconds);
	TestTrue(TEXT("first chooses the only opponent"), Test.Combat.Victim(*Axe) == Far);
	UWarUnit* Near = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, Width + 40.f);
	for (int32 I = 0; I < 20; ++I)
	{
		Axe->GetOwner()->SetActorLocation(FVector(0, 0, Axe->Place().Z));
		Test.Run(War::StepSeconds);
	}
	TestTrue(TEXT("a blocked melee fighter breaks a tie in favour of contact"), Test.Combat.Victim(*Axe) == Near);
	return true;
}

WAR_TEST(FWarCombatChoiceTest, "Combat.Choice")
bool FWarCombatChoiceTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 0.f);
	UWarUnit* Friend = Test.Dummy(TEXT("dwarf-infantry"), 1, 1500.f, 0.f);
	UWarUnit* Quiet = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 600.f);
	UWarUnit* Farther = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, -1400.f);
	Test.Run(1.f);
	TestTrue(TEXT("the nearest of two quiet ones"), Test.Combat.Victim(*Bow) == Quiet);
	UWarUnit* Attacker = Test.Unit(TEXT("dwarf-infantry"), 2, 1700.f, 0.f);
	Attacker->Hits = Attacker->MaxHits = 100000.f;
	Test.Order(*Attacker, EWarOrder::Attack, Friend);
	Test.Run(1.f);
	TestTrue(TEXT("but rather one that attacks its side, though farther"), Test.Combat.Victim(*Bow) == Attacker);
	Test.Order(*Bow, EWarOrder::Attack, Farther);
	Test.Run(3.f);
	TestTrue(TEXT("an order is not dropped for a better target"), Test.Combat.Victim(*Bow) == Farther);
	return true;
}

WAR_TEST(FWarCombatSpareTest, "Combat.SparesConverted")
bool FWarCombatSpareTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarBuilding* Base = Test.Building(TEXT("armory"), 2, 1000.f, 0.f);
	Test.Order(*Hero, EWarOrder::Convert, Base);
	Test.Run(0.5f);
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 600.f, 600.f);
	UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 1, 600.f, -600.f);
	Test.Run(8.f);
	TestTrue(TEXT("the hero converts"), Hero->IsConverting());
	TestTrue(TEXT("nobody attacks by himself what the hero converts"), Base->Hits == Base->MaxHits && !Test.Combat.Victim(*Axe) && !Test.Combat.Victim(*Bow));

	UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 600.f, 1400.f);
	Test.Run(1.f);
	TestTrue(TEXT("but its soldiers they do"), Test.Combat.Victim(*Axe) == Foe);
	Foe->Hurt(1000000.f, nullptr);

	Test.Order(*Axe, EWarOrder::Attack, Base);
	TestTrue(TEXT("and an order counts"), Test.Until([&] { return Base->Hits < Base->MaxHits; }, 20.f) > 0.f);
	Axe->Stop();
	Test.Run(0.5f);
	const float Left = Base->Hits;
	Hero->Stop();
	TestTrue(TEXT("when he gives up they attack again"), Test.Until([&] { return Base->Hits < Left; }, 20.f) > 0.f);

	// On his way to it, too.
	Hero->GetOwner()->SetActorLocation(FVector(-3500.f, 0.f, 100.f));
	Axe->Stop();
	Bow->Stop();
	Test.Order(*Hero, EWarOrder::Convert, Base);
	Test.Run(1.f);
	TestTrue(TEXT("nor what he walks to"), !Hero->IsConverting() && !Test.Combat.Victim(*Axe) && !Test.Combat.Victim(*Bow));
	return true;
}

WAR_TEST(FWarCombatOrdersTest, "Combat.Orders")
bool FWarCombatOrdersTest::RunTest(const FString&)
{
	{
		FCombatWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 1500.f, 300.f, 5.f);
		Test.Order(*Axe, EWarOrder::AttackMove, nullptr, FVector(3000.f, 0.f, 0.f));
		TestTrue(TEXT("attack-move fights on the way"), Test.Until([&] { return !Foe->IsAlive(); }, 60.f) > 0.f);
		TestTrue(TEXT("then goes on to the place"), Test.Until([&] { return !Axe->Now(); }, 20.f) > 0.f && Axe->Place().X > 2900.f);
	}
	{
		FCombatWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("griffon"), 1, 0.f, 0.f);
		Test.Order(*Axe, EWarOrder::Patrol, nullptr, FVector(1500.f, 0.f, 0.f));
		for (int32 Round = 0; Round < 2; ++Round)
		{
			TestTrue(TEXT("a patrol goes there"), Test.Until([&] { return Axe->Place().X > 1400.f; }, 8.f) > 0.f);
			TestTrue(TEXT("and back"), Test.Until([&] { return Axe->Place().X < 100.f; }, 8.f) > 0.f);
		}
		Test.Order(*Axe, EWarOrder::Move, nullptr, FVector(0.f, 800.f, 0.f));
		Test.Run(4.f);
		TestTrue(TEXT("until another order"), !Axe->Now() && Axe->Place().Y > 700.f);
	}
	{
		FCombatWorld Test;
		UWarUnit* Ward = Test.Dummy(TEXT("dwarven-smith"), 1, 0.f, 0.f);
		UWarUnit* Guard = Test.Unit(TEXT("griffon"), 1, 2000.f, 0.f);
		Test.Order(*Guard, EWarOrder::Guard, Ward);
		TestTrue(TEXT("a guard comes to its ward"), Test.Until([&] { return Test.Apart(*Ward, *Guard) < 500.f; }, 8.f) > 0.f);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, -1500.f, 20.f);
		TestTrue(TEXT("strikes who comes near"), Test.Until([&] { return !Foe->IsAlive(); }, 30.f) > 0.f);
		TestTrue(TEXT("and returns"), Test.Until([&] { return Test.Apart(*Ward, *Guard) < 500.f; }, 8.f) >= 0.f);
		Ward->Hurt(1000000.f, nullptr);
		Test.Run(0.2f);
		TestNull(TEXT("it is over when the ward dies"), Guard->Now());
	}
	{
		FCombatWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 700.f, 0.f);
		Test.Order(*Axe, EWarOrder::Hold, nullptr);
		Test.Run(3.f);
		TestTrue(TEXT("holding, it stays"), Axe->Place().Size2D() < 5.f && Foe->Hits == 100000.f && Axe->Doing(EWarOrder::Hold));

		UWarUnit* Runner = Test.Unit(TEXT("dwarf-runner"), 1, 0.f, -5000.f);
		UWarUnit* Slow = Test.Unit(TEXT("dwarf-berserker"), 1, 0.f, -5300.f);
		FWarOrder Move;
		Move.Place = FVector(0.f, -9000.f, 0.f);
		Test.Match->Order(1, {Runner, Slow}, Move, false);
		Test.Run(1.f);
		TestEqual(TEXT("a group walks at its slowest, Speed 2"), Runner->Speed(), WarPace(2.f));
		TestEqual(TEXT("which does not slow his fists"), Test.Combat.Fighter(*Runner).Speed, 8.f);
	}
	return true;
}

WAR_TEST(FWarCombatOwnSpeedTest, "Combat.OwnSpeed")
bool FWarCombatOwnSpeedTest::RunTest(const FString&)
{
	// A group marches at the speed of its slowest until an enemy is near; then each goes at his own (T721).
	const float Fast = WarPace(14.f), Slow = WarPace(3.f);
	for (const EWarOrder Kind : {EWarOrder::AttackMove, EWarOrder::Move})
	{
		FCombatWorld Test;
		UWarUnit* Knight = Test.Unit(TEXT("knight"), 1, 0.f, 0.f);
		UWarUnit* Engine = Test.Unit(TEXT("catapult"), 1, -1200.f, 0.f);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 4000.f, 0.f);
		FWarOrder Go;
		Go.Kind = Kind;
		Go.Place = FVector(9000.f, 0.f, 0.f);
		Test.Match->Order(1, {Knight, Engine}, Go, false);
		Test.Run(1.f);
		TestEqual(TEXT("far from the enemy at the speed of the slowest"), Knight->Speed(), Slow, 1.f);
		TestTrue(TEXT("he comes near and has his own speed again"), Test.Until([&] { return Knight->Speed() > Fast - 1.f; }, 12.f) > 0.f);
		const float Apart = Test.Apart(*Knight, *Foe);
		TestTrue(FString::Printf(TEXT("before he picks whom to strike: %.0f cm"), Apart), Apart > 2900.f && Apart < 3400.f);
		Foe->Hurt(1000000.f, nullptr);
		Test.Run(1.f);
		TestEqual(TEXT("not at once slow when the enemy is gone"), Knight->Speed(), Fast, 1.f);
		Test.Run(4.f);
		TestEqual(TEXT("then the group marches together again"), Knight->Speed(), Slow, 1.f);
	}
	for (const TCHAR* Hunter : {TEXT("griffon"), TEXT("knight")})
	{
		// The owner's case: sent with slow engines, neither could catch a Catapult that fell back.
		FCombatWorld Test;
		UWarUnit* Chaser = Test.Unit(Hunter, 1, 0.f, 0.f);
		UWarUnit* Own = Test.Unit(TEXT("catapult"), 1, -1500.f, 0.f);
		UWarUnit* Prey = Test.Unit(TEXT("catapult"), 2, 2600.f, 0.f);
		FWarOrder Go;
		Go.Kind = EWarOrder::AttackMove;
		Go.Place = FVector(12000.f, 0.f, 0.f);
		Test.Match->Order(1, {Chaser, Own}, Go, false);
		Go.Kind = EWarOrder::Move;
		Test.Match->Order(2, {Prey}, Go, false);
		const float Took = Test.Until([&] { return !Prey->IsAlive(); }, 25.f);
		TestTrue(FString::Printf(TEXT("a %s catches a Catapult that runs: %.1f s"), Hunter, Took), Took > 0.f && Took < 20.f);
	}
	return true;
}

WAR_TEST(FWarCombatBreathTest, "Combat.Breath")
bool FWarCombatBreathTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Dragon = Test.Unit(TEXT("dragon"), 1, -9000.f, 0.f); // so far away only its breath counts
	Test.Occupy(*Dragon);
	const FName Type(TEXT("dwarf-infantry"));
	UWarUnit* Meant = Test.Dummy(Type, 2, 600.f, 0.f);
	TArray<UWarUnit*> Ring;
	for (int32 Index = 0; Index < 10; ++Index)
	{
		const float Turn = Index / 10.f * UE_TWO_PI;
		Ring.Add(Test.Dummy(Type, 2, 600.f + 200.f * FMath::Cos(Turn), 200.f * FMath::Sin(Turn)));
	}
	UWarUnit* Far = Test.Dummy(Type, 2, 1200.f, 0.f);
	UWarUnit* Friend = Test.Dummy(Type, 1, 700.f, 60.f);
	TMap<UWarBody*, float> Lost;
	Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody* By) { if (By == Dragon) { Lost.FindOrAdd(&Body) += Amount; } });
	FWarShot Shot;
	Shot.By = Test.Combat.Fighter(*Dragon);
	Shot.Kind = Shot.By.Arms->Missile;
	Shot.Shooter = Dragon;
	Shot.Meant = Meant;
	Shot.Side = 1;
	Shot.From = FVector(600.f, 0.f, 900.f); // from above, so that nobody stands in its way
	Shot.To = FVector(601.f, 0.f, 60.f);
	Test.Missiles.Launch(Shot);
	Test.Run(1.f);
	const float Whole = WarRules::ShotDamage(Shot.By, Test.Combat.Fighter(*Meant));
	TestEqual(TEXT("who it is meant for takes all of it"), Lost.FindRef(Meant), Whole);
	int32 Scorched = 0;
	for (UWarUnit* Each : Ring)
	{
		if (const float* Took = Lost.Find(Each))
		{
			++Scorched;
			TestEqual(TEXT("three quarters beside him"), *Took, FMath::FloorToFloat(Whole * 0.75f));
		}
	}
	TestEqual(TEXT("at most 8 of those around burn with him"), Scorched, 8);
	TestFalse(TEXT("nobody 6 m away"), Lost.Contains(Far));
	TestFalse(TEXT("no friend"), Lost.Contains(Friend));
	return true;
}

WAR_TEST(FWarCombatTitanDeathTest, "Combat.TitanDeath")
bool FWarCombatTitanDeathTest::RunTest(const FString&)
{
	FCombatWorld Test;
	const FName Type(TEXT("dwarf-infantry"));
	UWarUnit* Titan = Test.Unit(TEXT("titan-dwarf"), 2, 0.f, 0.f);
	// Two of the ten places of the rule, 5 cells and 7 cells away, and one nobody throws to.
	UWarUnit* Enemy = Test.Dummy(Type, 1, -1000.f, 1000.f);
	UWarUnit* Friend = Test.Dummy(Type, 2, 1400.f, 800.f);
	UWarUnit* Far = Test.Dummy(Type, 1, 5000.f, 0.f);
	TMap<UWarBody*, float> Lost;
	Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody*) { Lost.FindOrAdd(&Body) += Amount; });
	Titan->Hurt(100000.f, nullptr);
	Lost.Reset();
	TestEqual(TEXT("ten blasts are on their way"), Test.Missiles.InTheAir().Num(), 10);
	Test.Run(1.f);
	TestTrue(TEXT("nobody is hurt before he bursts"), Lost.IsEmpty());
	Test.Run(4.f);
	TestEqual(TEXT("all have landed"), Test.Missiles.InTheAir().Num(), 0);
	const float Whole = WarRules::Through(150, Test.Combat.Fighter(*Enemy).Armor[int32(EWarDamage::Magic)]);
	TestEqual(TEXT("an enemy where one lands takes its damage once"), Lost.FindRef(Enemy), Whole);
	TestEqual(TEXT("so does one of his own side"), Lost.FindRef(Friend), Whole);
	TestFalse(TEXT("nobody out of their reach"), Lost.Contains(Far));
	Enemy->Hurt(1000000.f, nullptr);
	TestEqual(TEXT("a soldier throws nothing"), Test.Missiles.InTheAir().Num(), 0);
	return true;
}

WAR_TEST(FWarCombatMissileTest, "Combat.Missiles")
bool FWarCombatMissileTest::RunTest(const FString&)
{
	{
		FCombatWorld Test;
		UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 0.f);
		UWarUnit* Target = Test.Dummy(TEXT("dwarf-infantry"), 2, 4000.f, 0.f);
		int32 Hits = 0, Shots = 0;
		TSet<int32> Amounts;
		Test.Match->OnHurt.AddLambda([&](UWarBody&, float Amount, UWarBody*) { ++Hits; Amounts.Add(Amount); });
		Test.Order(*Bow, EWarOrder::Attack, Target);
		TestTrue(TEXT("a missile is in the air"), Test.Until([&] { return Test.Missiles.InTheAir().Num() > 0; }, 20.f) > 0.f);
		TestTrue(TEXT("shot from 11 cells"), FMath::IsNearlyEqual(Test.Apart(*Bow, *Target), 1610.f, 40.f));
		int32 Before = 0;
		for (int32 Step = 0; Step < 20 * 135; ++Step) // 135 s: 50 shots at 2.7 s
		{
			Test.Run(0.05f);
			const int32 Now = Test.Missiles.InTheAir().Num();
			Shots += Now > Before;
			Before = Now;
		}
		TestTrue(FString::Printf(TEXT("a shot every 2.7 s: %d in 135 s"), Shots), Shots >= 48 && Shots <= 51);
		TestTrue(FString::Printf(TEXT("about 25%% of them hit: %d of 50"), Hits), Hits >= 5 && Hits <= 22);
		TestTrue(TEXT("for 15 each"), Amounts.Num() == 1 && Amounts.Contains(15));
	}
	{
		FCombatWorld Test;
		UWarUnit* Catapult = Test.Unit(TEXT("catapult"), 1, 0.f, 0.f);
		UWarUnit* Target = Test.Dummy(TEXT("dwarf-infantry"), 2, 2100.f, 0.f);
		UWarUnit* Beside = Test.Dummy(TEXT("dwarf-infantry"), 2, 2100.f, 250.f);
		UWarUnit* Beyond = Test.Dummy(TEXT("dwarf-infantry"), 2, 2100.f, -480.f);
		UWarUnit* Own = Test.Dummy(TEXT("dwarf-infantry"), 1, 2350.f, 0.f);
		TSet<int32> Amounts;
		Test.Match->OnHurt.AddLambda([&](UWarBody&, float Amount, UWarBody*) { Amounts.Add(Amount); });
		Test.Order(*Catapult, EWarOrder::Attack, Target);
		Test.Run(60.f);
		TestTrue(TEXT("a stone does 60, 45 beside and 33 beyond"), Amounts.Difference({60, 45, 33}).IsEmpty() && Amounts.Contains(60) && Amounts.Contains(45) && Amounts.Contains(33));
		TestTrue(TEXT("to all enemies around"), Target->Hits < 100000.f && Beside->Hits < 100000.f && Beyond->Hits < 100000.f);
		TestEqual(TEXT("not to its own"), Own->Hits, 100000.f);
		Test.Until([&] { return Test.Missiles.InTheAir().IsEmpty(); }, 10.f);
		if (TestTrue(TEXT("another stone is thrown"), Test.Until([&] { return !Test.Missiles.InTheAir().IsEmpty(); }, 20.f) > 0.f))
		{
			const FVector Off = Test.Missiles.InTheAir()[0].From - Catapult->Place();
			TestTrue(FString::Printf(TEXT("out of its sling: %.0f cm in front, %.0f over the ground"), Off.X, Off.Z + Catapult->Place().Z - UWarCombat::GroundOf(*Catapult)),
				FMath::IsNearlyEqual(Off.X, 75.0, 2.0) && FMath::IsNearlyEqual(Off.Z + Catapult->Place().Z - UWarCombat::GroundOf(*Catapult), 530.0, 2.0));
		}

		UWarUnit* Close = Test.Dummy(TEXT("dwarf-infantry"), 2, -700.f, 0.f);
		Catapult->Stance = EWarStance::StandGround; // or it falls back until it can (T717)
		Test.Order(*Catapult, EWarOrder::Attack, Close);
		Test.Run(10.f);
		TestEqual(TEXT("nearer than 6 cells it cannot shoot"), Close->Hits, 100000.f);
	}
	{
		FCombatWorld Test;
		UWarUnit* Ballista = Test.Unit(TEXT("ballista"), 1, 0.f, 0.f);
		UWarUnit* First = Test.Dummy(TEXT("dwarf-infantry"), 2, 1400.f, 0.f);
		UWarUnit* Behind = Test.Dummy(TEXT("dwarf-infantry"), 2, 1900.f, 0.f);
		Test.Order(*Ballista, EWarOrder::Attack, First);
		Test.Run(60.f);
		TestTrue(TEXT("a bolt goes through to the next"), First->Hits < 100000.f && Behind->Hits < 100000.f);
	}
	{
		FCombatWorld Test;
		UWarUnit* Ballista = Test.Unit(TEXT("ballista"), 1, 0.f, 0.f);
		UWarUnit* Target = Test.Dummy(TEXT("dwarf-infantry"), 2, 2100.f + Ballista->Radius() + 30.f, 0.f);
		TestTrue(TEXT("15 cells of range from edge to edge are in reach"), Test.Combat.InReach(*Ballista, *Target));
		Test.Order(*Ballista, EWarOrder::Attack, Target);
		Test.Run(60.f);
		TestTrue(TEXT("and a bolt flies that far"), Target->Hits < 100000.f);
	}
	return true;
}

WAR_TEST(FWarCombatTowerTest, "Combat.Tower")
bool FWarCombatTowerTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarBuilding* Tower = Test.Building(TEXT("tower"), 1, 0.f, 0.f);
	UWarUnit* Far = Test.Dummy(TEXT("dwarf-infantry"), 2, 2100.f, 0.f);
	Test.Run(3.f);
	TestNull(TEXT("15 cells are out of its range"), Test.Combat.Victim(*Tower));
	UWarUnit* Edge = Test.Dummy(TEXT("dwarf-infantry"), 2, -1750.f, 0.f);
	Test.Run(3.f);
	TestNull(TEXT("nor does it reach 12 and a half from its middle"), Test.Combat.Victim(*Tower));
	Edge->Hurt(1000000.f, nullptr);
	UWarUnit* Near = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 1680.f);
	TSet<int32> Amounts;
	TArray<double> Shots;
	const double Came = Test.Match->Seconds();
	Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody*) { if (&Body == Near) { Amounts.Add(Amount); } });
	Test.Missiles.OnStart.AddLambda([&](const FWarShot&) { Shots.Add(Test.Match->Seconds()); });
	Test.Run(30.f);
	if (TestTrue(TEXT("it shoots"), Shots.Num() > 5))
	{
		TestTrue(FString::Printf(TEXT("the first shot leaves at once: after %.2f s"), Shots[0] - Came), Shots[0] - Came < 1.0);
		TestTrue(FString::Printf(TEXT("then one every 3 s, as measured in WBC2: %.3f"), (Shots.Last() - Shots[0]) / (Shots.Num() - 1)), FMath::IsNearlyEqual((Shots.Last() - Shots[0]) / (Shots.Num() - 1), 3.0, 0.02));
	}
	TestTrue(TEXT("for 30 and a fifth more, as it shoots from above: 36 on a Dwarf Infantry"), Amounts.Num() == 1 && Amounts.Contains(36));
	TestTrue(TEXT("a tower shoots who is within 12"), Near->Hits < 100000.f && Far->Hits == 100000.f);
	Tower->Built = 0.5f;
	Test.Run(1.f);
	const float Hits = Near->Hits;
	Test.Run(20.f);
	TestTrue(TEXT("a site does not"), Near->Hits >= Hits);

	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 2, 6000.f, 0.f);
	UWarUnit* Ram = Test.Unit(TEXT("battering-ram"), 1, 5000.f, 0.f);
	Test.Run(30.f);
	TestTrue(TEXT("a Ram breaks a building by itself"), Citadel->Hits < 500.f);
	return true;
}

WAR_TEST(FWarCombatArmyTest, "Combat.Army")
bool FWarCombatArmyTest::RunTest(const FString&)
{
	{
		FCombatWorld Test;
		UWarUnit* Alone = Test.Dummy(TEXT("dwarf-infantry"), 1, 0.f, 0.f, 80.f);
		Alone->Hurt(20.f, nullptr);
		Test.Run(37.f);
		TestEqual(TEXT("1 hit every 18 s without a hero"), Alone->Hits, 62.f);
		TestEqual(TEXT("Combat 5"), Test.Combat.Fighter(*Alone).Combat, 5);

		UWarUnit* Hero = Test.Dummy(TEXT("dwarf-hero"), 1, 500.f, 0.f, 300.f);
		UWarUnit* Away = Test.Dummy(TEXT("dwarf-infantry"), 1, 5000.f, 0.f, 80.f);
		Test.Run(1.5f);
		const FWarFighter Led = Test.Combat.Fighter(*Alone);
		TestEqual(TEXT("+2 from his morale and +1 from his race"), Led.Combat, 8);
		TestEqual(TEXT("and +1 Speed"), Led.Speed, 5.f);
		TestEqual(TEXT("he walks faster too"), Alone->Speed(), WarPace(5.f));
		TestEqual(TEXT("far away only the race counts"), Test.Combat.Fighter(*Away).Combat, 6);
		TestEqual(TEXT("he himself gains nothing"), Test.Combat.Fighter(*Hero).Combat, 12);
		const float Was = Alone->Hits;
		Test.Run(30.f);
		TestEqual(TEXT("1 hit every 10 s under him"), Alone->Hits, Was + 3.f);
		Hero->Hurt(1000.f, nullptr);
		Test.Run(8.f);
		TestEqual(TEXT("it ends with him"), Test.Combat.Fighter(*Alone).Combat, 5);
	}
	{
		FCombatWorld Test;
		UWarUnit* Axe = Test.Dummy(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		UWarUnit* Bow = Test.Dummy(TEXT("dwarf-crossbow"), 1, 500.f, 0.f);
		Test.Match->Side(1)->Known = {TEXT("weaponsmith-1"), TEXT("armorer-1"), TEXT("fletcher"), TEXT("bowyer")};
		TestEqual(TEXT("Weaponsmith: 15"), Test.Combat.Fighter(*Axe).Damage, 15);
		TestEqual(TEXT("not for shooters, but Fletcher: 20"), Test.Combat.Fighter(*Bow).Damage, 20);
		TestEqual(TEXT("Bowyer: 12"), Test.Combat.Fighter(*Bow).Range, 12);
		TestEqual(TEXT("Armorer: 3"), Test.Combat.Fighter(*Axe).Armor[0], 3);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, 1000.f, 0.f);
		// 2% x 60, 3% x 30, 20% x 15, 25% x 7, 50% x 1 = 7.35 a blow.
		TestTrue(TEXT("the estimate knows it"), FMath::IsNearlyEqual(Test.Combat.DamagePerSecond(*Axe, *Foe), 7.35f / 1.9f, 0.001f));
		TestTrue(TEXT("on paper it does not"), FMath::IsNearlyEqual(UWarCombat::DamagePerSecond(TEXT("dwarf-infantry"), TEXT("dwarf-infantry")), 5.15f / 1.9f, 0.001f));
	}
	return true;
}

WAR_TEST(FWarCombatTownTest, "Combat.Town")
bool FWarCombatTownTest::RunTest(const FString&)
{
	// Inside a building one neither fights nor is fought.
	{
		FCombatWorld Test;
		UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 0.f);
		UWarUnit* Smith = Test.Dummy(TEXT("dwarf-infantry"), 2, 1200.f, 0.f);
		UWarBuilding* House = Test.Building(TEXT("armory"), 2, 1200.f, 6000.f);
		Test.Order(*Bow, EWarOrder::Attack, Smith);
		Test.Until([&] { return !Test.Missiles.InTheAir().IsEmpty(); }, 10.f);
		TestTrue(TEXT("a bolt is on its way"), !Test.Missiles.InTheAir().IsEmpty() && Test.Combat.Victim(*Bow) == Smith);
		Smith->Enter(*House);
		TestFalse(TEXT("who went in cannot be attacked"), Test.Combat.CanAttack(*Bow, *Smith));
		TestNull(TEXT("nor is he a victim any more"), Test.Combat.Victim(*Bow));
		int32 Found = 0;
		Test.Combat.Near(Smith->Place(), 500.f, [&](UWarBody&) { ++Found; });
		TestEqual(TEXT("nothing finds him"), Found, 0);
		Test.Run(3.f);
		TestTrue(TEXT("the order ends, without a hurt"), !Bow->Doing(EWarOrder::Attack) && Smith->Hits == Smith->MaxHits);

		UWarUnit* Hidden = Test.Unit(TEXT("dwarf-crossbow"), 2, 0.f, 900.f);
		Hidden->Enter(*House);
		Bow->Hits = Bow->MaxHits = 100000.f;
		Test.Run(6.f);
		TestTrue(TEXT("he does not shoot out of it"), Bow->Hits == Bow->MaxHits && !Test.Combat.Victim(*Hidden));
		Hidden->Leave(FVector(0.f, 900.f, 0.f));
		TestTrue(TEXT("outside he does"), Test.Until([&] { return Bow->Hits < Bow->MaxHits; }, 10.f) > 0.f);
	}
	// Research counts once, together with the hero.
	{
		FCombatWorld Test;
		Test.Match->Side(1)->Known = {TEXT("palace-messenger"), TEXT("siegecraft"), TEXT("morale-1")};
		UWarUnit* Runner = Test.Unit(TEXT("dwarf-runner"), 1, 0.f, 0.f);
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
		Test.Run(0.2f);
		TestEqual(TEXT("8 and 3 Speed"), Runner->Speed(), WarPace(11.f));
		TestEqual(TEXT("Siegecraft: 4 cells more"), Test.Combat.Fighter(*Test.Unit(TEXT("ballista"), 1, 0.f, 900.f)).Range, FWarCatalog::Get().Unit(TEXT("ballista"))->Range + 4);
		Test.Unit(TEXT("dwarf-hero"), 1, 600.f, 0.f);
		Test.Run(1.5f);
		TestTrue(FString::Printf(TEXT("and 1 of the hero: %.2f"), Runner->Speed()), FMath::IsNearlyEqual(Runner->Speed(), WarPace(12.f), 0.01f));
		TestEqual(TEXT("Morale 9 and 2: +3 Combat, +1 for his race"), Test.Combat.Fighter(*Axe).Combat, 9);
	}
	// It strikes the near side of a building, and what stands there.
	{
		FCombatWorld Test;
		UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 2, 3000.f, 700.f);
		const FVector Side = Citadel->EdgeFrom(FVector(0.f, 0.f, 0.f));
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, Side.X - 60.f, Side.Y);
		Test.Order(*Axe, EWarOrder::Attack, Citadel);
		TestTrue(TEXT("he reaches it"), Test.Until([&] { return Citadel->Hits < Citadel->MaxHits; }, 15.f) > 0.f);
		const FVector Way = (Citadel->EdgeFrom(Axe->Place()) - Axe->Place()).GetSafeNormal2D();
		TestTrue(TEXT("and looks at the wall before him"), (Axe->GetOwner()->GetActorForwardVector() | Way) > 0.99f);
	}
	// A building hands its attitude on.
	{
		FCombatWorld Test;
		Test.Building(TEXT("citadel"), 1, 0.f, 0.f);
		UWarBuilding* Armory = Test.Building(TEXT("armory"), 1, 4000.f, 0.f);
		Armory->Stance = EWarStance::Defensive;
		FWarWork Work;
		Work.What = TEXT("dwarf-runner");
		Work.Seconds = 1.f;
		Work.Done = 0.5f;
		Armory->Queue = {Work};
		UWarUnit* Made = nullptr;
		Test.Until([&]
		{
			for (UWarBody* Body : Test.Match->Bodies()) { Made = Body->Type == TEXT("dwarf-runner") ? Cast<UWarUnit>(Body) : Made; }
			return Made != nullptr;
		}, 5.f);
		TestTrue(TEXT("to what it trains"), Made && Made->Stance == EWarStance::Defensive);
	}
	return true;
}

WAR_TEST(FWarCombatDreadTest, "Combat.Dread")
bool FWarCombatDreadTest::RunTest(const FString&)
{
	const auto Meet = [&](FName Source, FName Type, FName Effect, TFunctionRef<void(FCombatWorld&, UWarUnit&, UWarUnit&)> Then)
	{
		FCombatWorld Test;
		UWarUnit* Victim = Test.Dummy(Type, 1, 0.f, 0.f);
		UWarUnit* Beast = Test.Dummy(Source, 2, 600.f, 0.f);
		Test.Until([&] { return !Test.Combat.Dread(*Victim).IsNone(); }, 200.f);
		TestEqual(TEXT("the effect"), Test.Combat.Dread(*Victim), Effect);
		Test.Run(0.1f);
		Then(Test, *Victim, *Beast);
	};
	Meet(TEXT("titan-human"), TEXT("dwarf-infantry"), TEXT("terror"), [&](FCombatWorld& Test, UWarUnit& Victim, UWarUnit& Beast)
	{
		TestTrue(TEXT("terror drops the order"), !Victim.Now());
		TestEqual(TEXT("2 Speed less"), Test.Combat.Fighter(Victim).Speed, 2.f);
		const float Was = Test.Apart(Victim, Beast);
		Test.Run(5.f);
		TestTrue(TEXT("and he runs"), Test.Apart(Victim, Beast) > Was + 300.f);
		Beast.GetOwner()->Destroy();
		Test.Run(11.f);
		TestTrue(TEXT("for 15 s"), Test.Combat.Dread(Victim).IsNone());
	});
	Meet(TEXT("archon"), TEXT("dwarf-crossbow"), TEXT("awe"), [&](FCombatWorld& Test, UWarUnit& Victim, UWarUnit&)
	{
		TestEqual(TEXT("awe halves the Speed"), Test.Combat.Fighter(Victim).Speed, 2.f);
		TestTrue(TEXT("and stops shooting"), Test.Combat.Fighter(Victim).bCannotShoot);
	});
	Meet(TEXT("daemon"), TEXT("dwarf-infantry"), TEXT("chaos"), [&](FCombatWorld& Test, UWarUnit& Victim, UWarUnit&)
	{
		TestEqual(TEXT("chaos takes the armor"), Test.Combat.Fighter(Victim).Armor[4], 0);
	});
	return true;
}

WAR_TEST(FWarCombatSlopeTest, "Combat.Slopes")
bool FWarCombatSlopeTest::RunTest(const FString&)
{
	FCombatWorld Test;
	AStaticMeshActor* Ramp = Test.World->SpawnActor<AStaticMeshActor>(FVector(0.f, 0.f, -50.f), FRotator(15.f, 0.f, 0.f)); // up toward +X
	Ramp->SetMobility(EComponentMobility::Movable);
	Ramp->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
	Ramp->SetActorScale3D(FVector(60.f, 200.f, 1.f));
	const auto Pace = [&](FName Type, float Y, bool bUp)
	{
		UWarUnit* Unit = Test.Match->SpawnUnit(Type, 1, FVector(bUp ? 500.f : 2000.f, Y, bUp ? 150.f : 560.f));
		Test.Run(1.f);
		Test.Order(*Unit, EWarOrder::Move, nullptr, FVector(bUp ? 2600.f : 300.f, Y, 0.f));
		Test.Run(1.f);
		return Unit->Speed() / WarPace(Unit->UnitType().Speed);
	};
	TestTrue(TEXT("up 0.8"), FMath::IsNearlyEqual(Pace(TEXT("pikeman"), 0.f, true), 0.8f, 0.001f));
	TestTrue(TEXT("down 1.2"), FMath::IsNearlyEqual(Pace(TEXT("pikeman"), 1000.f, false), 1.2f, 0.001f));
	TestTrue(TEXT("cavalry up 0.9"), FMath::IsNearlyEqual(Pace(TEXT("knight"), 2000.f, true), 0.9f, 0.001f));
	TestTrue(TEXT("cavalry down 1.3"), FMath::IsNearlyEqual(Pace(TEXT("knight"), 3000.f, false), 1.3f, 0.001f));
	TestTrue(TEXT("a Dwarf up 0.9"), FMath::IsNearlyEqual(Pace(TEXT("dwarf-infantry"), 4000.f, true), 0.9f, 0.001f));
	return true;
}

WAR_TEST(FWarCombatSpellTest, "Combat.Spells")
bool FWarCombatSpellTest::RunTest(const FString&)
{
	FCombatWorld Test;
	UWarUnit* Caster = Test.Unit(TEXT("runelord"), 1, 0.f, 0.f);
	Test.Combat.SetStance(*Caster, EWarStance::StandGround);
	TMap<const UWarBody*, int32> Hits; // by his stones: 50, or 40 through the armor of a Citadel; his own shot does 30
	Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody*) { Hits.FindOrAdd(&Body) += Amount == 50.f || Amount == 40.f; });
	const UWarStones& Stones = *Test.World->GetSubsystem<UWarStones>();
	FWarOrder Cast, Wait;
	Cast.Kind = EWarOrder::Cast;
	Cast.What = TEXT("doomstones");
	Wait.Kind = EWarOrder::Garrison; // Dummy taught it: he stands there and does not shoot
	const auto Throw = [&] { Test.Match->Order(1, {Caster}, Cast, false); Caster->Give(Wait, true); };
	UWarUnit* Front = Test.Dummy(TEXT("dwarf-infantry"), 2, 900.f, 0.f);
	UWarUnit* Behind = Test.Dummy(TEXT("dwarf-infantry"), 2, 1300.f, 0.f);
	Throw();
	Test.Run(3.f);
	TestEqual(TEXT("20 mana are not enough"), Hits.FindRef(Front) + Hits.FindRef(Behind), 0);
	Test.Run(18.f);
	TestTrue(TEXT("a point every 2 s"), Test.Combat.Mana(*Caster) >= 30.f && Test.Combat.Mana(*Caster) < 31.f);
	Throw();
	Test.Run(0.6f);
	TestEqual(TEXT("six stones rise round him"), Stones.Raised(), 6);
	TestEqual(TEXT("and hurt nobody yet"), Hits.FindRef(Front) + Hits.FindRef(Behind), 0);
	TestTrue(TEXT("it costs 30"), Test.Combat.Mana(*Caster) < 2.f);
	Test.Run(3.f);
	TestEqual(TEXT("all of them strike the one in front"), Hits.FindRef(Front), 6);
	TestEqual(TEXT("none the one behind"), Hits.FindRef(Behind), 0);
	TestEqual(TEXT("none is left in the air"), Stones.Raised(), 0);

	Test.Run(60.f);
	Hits.Reset();
	Front->Hits = 50.f;
	Throw();
	Test.Run(4.f);
	TestFalse(TEXT("one who falls to the first"), Front->IsAlive());
	TestTrue(TEXT("leaves the rest to the one behind, but for those in the air already"), Hits.FindRef(Behind) >= 3 && Hits.FindRef(Behind) <= 5);

	Behind->Hurt(1000000.f, nullptr);
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 2, 1500.f, 0.f);
	Test.Run(60.f);
	Hits.Reset();
	Throw();
	Test.Run(4.f);
	TestEqual(TEXT("with nobody else they strike a building, 40 through its armor"), Hits.FindRef(Citadel), 6);

	Citadel->Hurt(1000000.f, nullptr);
	UWarUnit* Far = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 1900.f);
	Test.Run(60.f);
	const float Mana = Test.Combat.Mana(*Caster);
	Throw();
	Test.Run(3.f);
	TestTrue(TEXT("he keeps his mana when nobody is within 8 cells"), Hits.FindRef(Far) == 0 && Test.Combat.Mana(*Caster) >= Mana);

	UWarUnit* Late = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 900.f);
	Hits.Reset();
	Throw();
	Test.Run(0.5f);
	UWarUnit* Dies = Caster;
	Caster = Test.Unit(TEXT("runelord"), 1, -3000.f, 0.f);
	Dies->Hurt(100000.f, nullptr);
	Test.Run(3.f);
	TestTrue(TEXT("when he falls so do they"), Hits.FindRef(Late) == 0 && Stones.Raised() == 0);
	Test.Combat.SetStance(*Caster, EWarStance::StandGround);

	Cast.What = TEXT("stonecall");
	Test.Run(201.f);
	const auto Elementals = [&] { return Test.Match->Bodies().FilterByPredicate([](const UWarBody* Body) { return Body->Type == TEXT("earth-elemental"); }).Num(); };
	Test.Match->Order(1, {Caster}, Cast, false);
	Test.Run(0.2f);
	TestEqual(TEXT("no room in the army, no Elemental"), Elementals(), 0);
	Test.Match->Side(1)->ArmyLimit = 10;
	const int32 Used = Test.Match->Side(1)->ArmyUsed;
	Test.Match->Order(1, {Caster}, Cast, false);
	Test.Run(0.2f);
	TestEqual(TEXT("with room it comes"), Elementals(), 1);
	Test.Run(1.5f); // it is counted again
	TestEqual(TEXT("and takes none of it"), Test.Match->Side(1)->ArmyUsed, Used);

	FCombatWorld Alone;
	UWarUnit* Wise = Alone.Unit(TEXT("runelord"), 1, 0.f, 0.f);
	TestTrue(TEXT("a caster casts by himself"), Wise->Stance == EWarStance::Magic);
	Alone.Dummy(TEXT("dwarf-infantry"), 2, 900.f, 0.f);
	Alone.Dummy(TEXT("dwarf-infantry"), 2, 900.f, 300.f);
	Alone.Run(30.f);
	TestTrue(TEXT("not against two"), Alone.Combat.Mana(*Wise) > 34.f);
	Alone.Dummy(TEXT("dwarf-infantry"), 2, 900.f, -300.f);
	Alone.Run(4.f);
	TestTrue(TEXT("but against three within 6 cells"), Alone.Combat.Mana(*Wise) < 10.f);
	return true;
}

/** The spells of the mages of the Humans, two each (T662). */
WAR_TEST(FWarCombatMageTest, "Combat.MageSpells")
bool FWarCombatMageTest::RunTest(const FString&)
{
	constexpr int32 Fire = int32(EWarDamage::Fire);
	struct FMageWorld : FCombatWorld
	{
		TMap<const UWarBody*, float> Lost;
		TMap<const UWarBody*, double> When;
		FMageWorld()
		{
			Match->OnHurt.AddLambda([this](UWarBody& Body, float Amount, UWarBody*) { Lost.FindOrAdd(&Body) += Amount; When.FindOrAdd(&Body) = Match->Seconds(); });
		}
		/** One who stands there and only does as he is told. */
		UWarUnit* Mage(FName Type, float X = 0.f, float Y = 0.f, float Mana = 100.f)
		{
			UWarUnit* Made = Dummy(Type, 1, X, Y);
			Combat.GiveMana(*Made, Mana);
			return Made;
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
	};
	{
		FMageWorld Test;
		UWarUnit* Red = Test.Unit(TEXT("red-mage"), 1, 0.f, 0.f);
		UWarUnit* White = Test.Unit(TEXT("white-mage"), 1, 300.f, 0.f);
		UWarUnit* Black = Test.Unit(TEXT("black-mage"), 1, 600.f, 0.f);
		TestTrue(TEXT("mana at the start"), FMath::RoundToInt32(Test.Combat.Mana(*Red)) == 20 && FMath::RoundToInt32(Test.Combat.Mana(*White)) == 25 && FMath::RoundToInt32(Test.Combat.Mana(*Black)) == 25);
		TestTrue(TEXT("they cast by themselves"), Red->Stance == EWarStance::Magic && White->Stance == EWarStance::Magic && Black->Stance == EWarStance::Magic);
		Test.Run(100.f);
		TestTrue(TEXT("and at most"), Test.Combat.Mana(*Red) == 40.f && Test.Combat.Mana(*White) == 50.f && Test.Combat.Mana(*Black) == 50.f);
	}
	{
		FMageWorld Test; // White: Heal Group
		UWarUnit* White = Test.Mage(TEXT("white-mage"));
		UWarUnit* Hurt = Test.Dummy(TEXT("pikeman"), 1, 900.f, 0.f, 300.f);
		UWarUnit* Little = Test.Dummy(TEXT("pikeman"), 1, 0.f, 900.f, 300.f);
		UWarUnit* Far = Test.Dummy(TEXT("pikeman"), 1, 2200.f, 0.f, 300.f);
		UWarUnit* Foe = Test.Dummy(TEXT("dwarf-infantry"), 2, -900.f, 0.f, 300.f);
		Test.Say(*White, TEXT("heal-group"));
		Test.Run(0.2f);
		TestTrue(TEXT("with nobody hurt he keeps his mana"), Test.Combat.Mana(*White) >= 50.f);
		Hurt->Hits = Far->Hits = Foe->Hits = 100.f;
		Little->Hits = 290.f;
		Test.Say(*White, TEXT("heal-group"));
		Test.Run(0.2f);
		TestTrue(TEXT("100 hits for a friend"), FMath::IsNearlyEqual(Hurt->Hits, 200.f, 1.f));
		TestEqual(TEXT("never above all he can have"), Little->Hits, 300.f);
		TestTrue(TEXT("none far away and none for an enemy"), Far->Hits < 105.f && Foe->Hits < 105.f);
		TestTrue(TEXT("it costs 40"), Test.Combat.Mana(*White) < 11.f);
	}
	{
		FMageWorld Test; // White: Cure
		UWarUnit* White = Test.Mage(TEXT("white-mage"), 0.f, 0.f);
		UWarUnit* Afraid = Test.Dummy(TEXT("dwarf-infantry"), 1, -900.f, 0.f);
		UWarUnit* Beast = Test.Dummy(TEXT("daemon"), 2, -2300.f, 0.f); // chaos, and too far from the mage
		Test.Until([&] { return !Test.Combat.Dread(*Afraid).IsNone(); }, 200.f);
		Test.Say(*White, TEXT("cure"));
		Test.Run(0.3f);
		TestTrue(TEXT("he is himself again"), Test.Combat.Dread(*Afraid).IsNone());
		TestTrue(TEXT("it costs 30"), Test.Combat.Mana(*White) < 21.f);
		Test.Run(20.f);
		TestTrue(TEXT("and stays so for a while beside the Daemon"), Test.Combat.Dread(*Afraid).IsNone() && Beast->IsAlive());
	}
	{
		FMageWorld Test; // Red: Ring of Fire
		UWarUnit* Red = Test.Mage(TEXT("red-mage"));
		UWarUnit* Close = Test.Dummy(TEXT("pikeman"), 2, 300.f, 0.f);
		UWarUnit* Edge = Test.Dummy(TEXT("pikeman"), 2, -1100.f, 0.f);
		UWarUnit* Behind = Test.Dummy(TEXT("pikeman"), 2, 420.f, 0.f);
		UWarUnit* Out = Test.Dummy(TEXT("pikeman"), 2, 0.f, 1700.f);
		UWarUnit* Friend = Test.Dummy(TEXT("pikeman"), 1, 0.f, 300.f);
		Test.Say(*Red, TEXT("ring-of-fire"));
		Test.Run(2.f);
		const float Whole = WarRules::Through(120, Test.Combat.Fighter(*Close).Armor[Fire]);
		TestTrue(TEXT("120 fire damage before the armor, once for each"), Whole > 0.f && Test.Lost.FindRef(Close) == Whole && Test.Lost.FindRef(Edge) == Whole && Test.Lost.FindRef(Behind) == Whole);
		TestTrue(TEXT("it runs outwards from him"), Test.When.FindRef(Edge) > Test.When.FindRef(Close) + 0.2);
		TestTrue(TEXT("only 6 cells, and no friend"), Test.Lost.FindRef(Out) == 0.f && Test.Lost.FindRef(Friend) == 0.f && Test.Lost.FindRef(Red) == 0.f);
		TestTrue(TEXT("it costs 40"), Test.Combat.Mana(*Red) < 3.f);
	}
	{
		FMageWorld Test; // Red: Resist Fire
		UWarUnit* Red = Test.Mage(TEXT("red-mage"));
		UWarUnit* Friend = Test.Dummy(TEXT("pikeman"), 1, 600.f, 0.f);
		UWarUnit* Foe = Test.Dummy(TEXT("pikeman"), 2, 600.f, 600.f);
		UWarUnit* Other = Test.Mage(TEXT("red-mage"), 900.f, 300.f);
		Other->SetSide(2);
		const int32 Usual = Test.Combat.Fighter(*Friend).Armor[Fire];
		Test.Say(*Red, TEXT("resist-fire"));
		Test.Run(0.2f);
		TestTrue(TEXT("fire does nothing to friends"), Test.Combat.Fighter(*Friend).Armor[Fire] == 9 && Test.Combat.Fighter(*Red).Armor[Fire] == 9);
		TestEqual(TEXT("enemies burn as ever"), Test.Combat.Fighter(*Foe).Armor[Fire], Usual);
		Test.Say(*Other, TEXT("ring-of-fire"));
		Test.Run(2.f);
		TestTrue(TEXT("nor a ring of the enemy"), Test.Lost.FindRef(Friend) == 0.f && Test.Combat.Mana(*Other) < 3.f);
		Test.Run(115.f);
		TestEqual(TEXT("for two minutes"), Test.Combat.Fighter(*Friend).Armor[Fire], 9);
		Test.Run(5.f);
		TestEqual(TEXT("and no longer"), Test.Combat.Fighter(*Friend).Armor[Fire], Usual);
	}
	{
		FMageWorld Test; // Black: Hand of Ice
		UWarUnit* Black = Test.Mage(TEXT("black-mage"));
		UWarUnit* Front = Test.Dummy(TEXT("dwarf-infantry"), 2, 700.f, 0.f);
		UWarUnit* Behind = Test.Dummy(TEXT("dwarf-infantry"), 2, 1100.f, 0.f);
		UWarUnit* Side = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, 1200.f);
		UWarUnit* Far = Test.Dummy(TEXT("dwarf-infantry"), 2, -2000.f, 0.f);
		const float One = WarRules::Through(30, Test.Combat.Fighter(*Front).Armor[int32(EWarDamage::Magic)]);
		Test.Say(*Black, TEXT("hand-of-ice"));
		Test.Run(0.3f);
		TestTrue(TEXT("the shards form before they fly"), Test.Missiles.InTheAir().IsEmpty() && Test.Lost.IsEmpty() && Test.Combat.Mana(*Black) < 31.f);
		Test.Run(2.f);
		TestEqual(TEXT("one for each, and the first on its way takes it"), Test.Lost.FindRef(Front), One * 2.f);
		TestTrue(TEXT("so none for the one behind"), Test.Lost.FindRef(Behind) == 0.f);
		TestTrue(TEXT("one to the side, none beyond 8 cells"), Test.Lost.FindRef(Side) == One && Test.Lost.FindRef(Far) == 0.f);
	}
	{
		FMageWorld Test; // Black: Drain Mana, and what a kill gives him
		UWarUnit* Black = Test.Mage(TEXT("black-mage"));
		UWarUnit* Lord = Test.Dummy(TEXT("runelord"), 2, 1500.f, 0.f);
		UWarUnit* Friend = Test.Mage(TEXT("white-mage"), 0.f, 600.f);
		Test.Combat.GiveMana(*Lord, 60.f); // 80
		Test.Say(*Black, TEXT("drain-mana"));
		Test.Run(0.2f);
		TestTrue(TEXT("50 mana less"), FMath::IsNearlyEqual(Test.Combat.Mana(*Lord), 30.f, 1.f));
		TestTrue(TEXT("a friend keeps his"), Test.Combat.Mana(*Friend) >= 50.f);
		const float Had = Test.Combat.Mana(*Black);
		TestTrue(TEXT("it costs 20 and gives none"), FMath::IsNearlyEqual(Had, 30.f, 1.f));
		UWarUnit* Falls = Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, -900.f);
		Falls->Hurt(1000000.f, Black);
		TestTrue(TEXT("5 for each he kills"), FMath::IsNearlyEqual(Test.Combat.Mana(*Black), Had + 5.f, 0.1f));
		Test.Dummy(TEXT("dwarf-infantry"), 2, 0.f, -900.f)->Hurt(1000000.f, Friend);
		TestTrue(TEXT("none for another"), FMath::IsNearlyEqual(Test.Combat.Mana(*Black), Had + 5.f, 0.1f));
	}
	// By themselves
	const auto Alone = [&](const TCHAR* What, FName Type, TFunctionRef<void(FMageWorld&, UWarUnit&)> Prepare, bool bCasts)
	{
		FMageWorld Test;
		UWarUnit* Mage = Test.Unit(Type, 1, 0.f, 0.f);
		Mage->Hits = Mage->MaxHits = 100000.f;
		Test.Combat.GiveMana(*Mage, 100.f);
		Prepare(Test, *Mage);
		const float Full = Test.Combat.Mana(*Mage);
		float Least = Full;
		for (int32 Index = 0; Index < 30; ++Index) { Test.Run(0.1f); Least = FMath::Min(Least, Test.Combat.Mana(*Mage)); }
		TestEqual(What, Least < Full - 15.f, bCasts);
	};
	const auto Hurt = [](float Lacks) { return [Lacks](FMageWorld& Test, UWarUnit&) { Test.Dummy(TEXT("pikeman"), 1, 600.f, 0.f, 300.f)->Hits -= Lacks; }; };
	const auto Foes = [](int32 Count, float Away) { return [=](FMageWorld& Test, UWarUnit&) { for (int32 Index = 0; Index < Count; ++Index) { Test.Dummy(TEXT("dwarf-infantry"), 2, Away, (Index - 1) * 200.f); } }; };
	Alone(TEXT("White: a friend lacks 100"), TEXT("white-mage"), Hurt(100.f), true);
	Alone(TEXT("not for a scratch"), TEXT("white-mage"), Hurt(20.f), false);
	Alone(TEXT("Red: three within 4 cells"), TEXT("red-mage"), Foes(3, 600.f), true);
	Alone(TEXT("not two"), TEXT("red-mage"), Foes(2, 600.f), false);
	Alone(TEXT("Red: somebody who throws fire"), TEXT("red-mage"), [](FMageWorld& Test, UWarUnit&) { Test.Dummy(TEXT("red-mage"), 2, 1300.f, 0.f); }, true);
	Alone(TEXT("Black: three within 6 cells"), TEXT("black-mage"), Foes(3, 1000.f), true);
	Alone(TEXT("not two either"), TEXT("black-mage"), Foes(2, 1000.f), false);
	Alone(TEXT("Black: one with mana"), TEXT("black-mage"), [](FMageWorld& Test, UWarUnit&) { Test.Combat.GiveMana(*Test.Dummy(TEXT("runelord"), 2, 1000.f, 0.f), 50.f); }, true);
	return true;
}

/** At 60 frames a second a step of the rules is three frames long: each frame plays a third of the units (T368). */
WAR_TEST(FWarCombatSpreadTest, "Combat.Spread")
bool FWarCombatSpreadTest::RunTest(const FString&)
{
	FCombatWorld Test;
	TArray<UWarUnit*> Wise;
	for (int32 Index = 0; Index < 9; ++Index)
	{
		Wise.Add(Test.Unit(TEXT("runelord"), 1, Index * 300.f, 0.f));
	}
	Test.Run(1.f);
	TArray<float> Mana;
	for (const UWarUnit* Each : Wise) { Mana.Add(Test.Combat.Mana(*Each)); }
	// How many of them a turn of combat has reached since Mana was read, and how often.
	const auto Reached = [&](int32)
	{
		float Gain = 0.f;
		for (int32 Index = 0; Index < Wise.Num(); ++Index) { Gain = FMath::Max(Gain, Test.Combat.Mana(*Wise[Index]) - Mana[Index]); }
		int32 Count = 0;
		for (int32 Index = 0; Index < Wise.Num(); ++Index) { Count += FMath::IsNearlyEqual(Test.Combat.Mana(*Wise[Index]) - Mana[Index], Gain, Gain * 0.01f) && Gain > 0.f; }
		return Count;
	};
	const auto Frame = [&] { ++GFrameCounter; Test.World->Tick(LEVELTICK_All, 1.f / 60.f); };
	const double Clock = Test.Match->Seconds();
	Frame();
	Frame();
	TestEqual(TEXT("no step yet"), Test.Match->Seconds(), Clock);
	Frame();
	TestEqual(TEXT("the step begins"), Test.Match->Seconds(), Clock + War::StepSeconds, 0.0001);
	TestEqual(TEXT("in its first frame a third of the units have their turn"), Reached(1), 3);
	Frame();
	TestEqual(TEXT("in the next another third"), Reached(1), 6);
	Frame();
	TestEqual(TEXT("then the last: each once"), Reached(1), 9);
	TestEqual(TEXT("still one step"), Test.Match->Seconds(), Clock + War::StepSeconds, 0.0001);
	Frame();
	TestEqual(TEXT("the next step begins with the first third again"), Reached(2), 3);
	Frame();
	Frame();
	TestEqual(TEXT("and all have had two turns"), Reached(2), 9);

	// A frame as long as a step has nothing to spread over: it plays all of it.
	for (int32 Index = 0; Index < Wise.Num(); ++Index) { Mana[Index] = Test.Combat.Mana(*Wise[Index]); }
	Test.Run(War::StepSeconds);
	TestEqual(TEXT("a long frame plays the whole step"), Reached(1), 9);

	IConsoleVariable* Switch = IConsoleManager::Get().FindConsoleVariable(TEXT("warlords.SpreadRules"));
	if (TestNotNull(TEXT("the switch"), Switch))
	{
		Switch->Set(0);
		for (int32 Index = 0; Index < Wise.Num(); ++Index) { Mana[Index] = Test.Combat.Mana(*Wise[Index]); }
		Frame();
		Frame();
		Frame();
		TestEqual(TEXT("off: the whole step in one frame, as before"), Reached(1), 9);
		Switch->Set(1);
	}
	return true;
}

WAR_TEST(FWarCombatCrowdTest, "Combat.Crowd")
bool FWarCombatCrowdTest::RunTest(const FString&)
{
	FCombatWorld Test;
	for (int32 Index = 0; Index < 400; ++Index)
	{
		const int32 Side = 1 + Index % 2, Row = Index / 2;
		Test.Unit(Row % 3 ? TEXT("dwarf-infantry") : TEXT("dwarf-crossbow"), Side, (Side == 1 ? -1.f : 1.f) * (500.f + Row / 25 * 150.f), (Row % 25) * 150.f);
	}
	Test.Run(2.f);
	double Rules = 0.0, Began = 0.0;
	Test.Match->On(EWarPhase::Production).AddLambda([&](float) { Began = FPlatformTime::Seconds(); });
	Test.Match->On(EWarPhase::World).AddLambda([&](float) { Rules += FPlatformTime::Seconds() - Began; });
	const double Start = FPlatformTime::Seconds();
	Test.Run(10.f);
	const double All = FPlatformTime::Seconds() - Start;
	AddInfo(FString::Printf(TEXT("400 units in battle: %.2f ms a step for combat, %.2f ms for the whole world"), Rules * 1000.0 / 200, All * 1000.0 / 200));
	UE_LOG(LogWar, Display, TEXT("400 units in battle: %.2f ms a step for combat, %.2f ms for the whole world"), Rules * 1000.0 / 200, All * 1000.0 / 200);
	int32 Alive = 0;
	for (const UWarBody* Body : Test.Match->Bodies()) { Alive += Body->IsAlive(); }
	TestTrue(FString::Printf(TEXT("they fight: %d of 400 left"), Alive), Alive < 400);
	TestTrue(TEXT("a step of combat stays well under its 50 ms"), Rules * 1000.0 / 200 < 10.0);
	return true;
}

/** To look at a fight in any map: warlords.Battle <units a side> [x y], in cm. */
static FAutoConsoleCommandWithWorldAndArgs BattleCommand(TEXT("warlords.Battle"), TEXT("Two Dwarf armies meet: <units a side> [x y] [who stands in every second row]"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarMatch* Match = World->GetSubsystem<UWarMatch>();
	if (!Match)
	{
		return;
	}
	const int32 Count = Args.IsEmpty() ? 25 : FCString::Atoi(*Args[0]);
	const FVector Middle = Args.Num() > 2 ? FVector(FCString::Atof(*Args[1]), FCString::Atof(*Args[2]), 0.f) : FVector::ZeroVector;
	const FString Shooter = Args.Num() > 3 ? Args[3] : FString(TEXT("dwarf-crossbow"));
	Match->AddSide(1);
	Match->AddSide(2);
	for (const int32 Side : {1, 2})
	{
		for (int32 Index = 0; Index < Count; ++Index)
		{
			const int32 Row = Index / 10;
			const FName Type = Index == 0 ? TEXT("dwarf-hero") : Index == 1 ? TEXT("runelord") : Index == 2 ? TEXT("catapult") : Row % 2 ? *Shooter : TEXT("dwarf-infantry");
			// Sixty rows deep, then a second block beside the first: deeper, the last rows of a large
			// army stood past the edge of the ground of L_TerrainLook and fell for ever (T368).
			constexpr int32 Deep = 60;
			FVector At = Middle + FVector((Side == 1 ? -1.f : 1.f) * (700.f + Row % Deep * 160.f), (Index % 10 - 4.5f + Row / Deep * 11) * 160.f, 0.f);
			FHitResult Ground;
			At.Z = World->LineTraceSingleByChannel(Ground, At + FVector(0.f, 0.f, 5000.f), At - FVector(0.f, 0.f, 5000.f), ECC_WorldStatic) ? Ground.Location.Z : 0.f;
			Match->SpawnUnit(Type, Side, At, Side == 1 ? 0.f : 180.f);
		}
	}
	Match->Begin();
}));

/** To look at armies on the move: warlords.March <x> <y>, in cm; each side goes to its own place, 30 m apart. */
static FAutoConsoleCommandWithWorldAndArgs MarchCommand(TEXT("warlords.March"), TEXT("Every unit of every side walks to <x> <y>, the sides beside each other"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarMatch* Match = World->GetSubsystem<UWarMatch>();
	if (!Match || Args.Num() < 2)
	{
		return;
	}
	TMap<int32, TArray<UWarUnit*>> Sides;
	for (UWarBody* Body : Match->Bodies())
	{
		if (UWarUnit* Unit = Cast<UWarUnit>(Body); Unit && Unit->IsAlive())
		{
			Sides.FindOrAdd(Unit->GetSide()).Add(Unit);
		}
	}
	int32 Index = 0;
	for (const TPair<int32, TArray<UWarUnit*>>& Side : Sides)
	{
		FWarOrder Move;
		Move.Place = FVector(FCString::Atof(*Args[0]) + (Index++ - (Sides.Num() - 1) * 0.5f) * 3000.f, FCString::Atof(*Args[1]), 0.f);
		Match->Order(Side.Key, Side.Value, Move, false);
	}
}));

#endif
