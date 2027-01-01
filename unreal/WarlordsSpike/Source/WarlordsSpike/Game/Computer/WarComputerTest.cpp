#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Computer/WarComputerLinks.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarMine.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"
#include "Game/WarSide.h"
#include "Algo/AnyOf.h"
#include "Components/BoxComponent.h"
#include "EngineUtils.h"
#include "Engine/CollisionProfile.h"
#include "NavMesh/NavMeshBoundsVolume.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** Two starts 100 m apart with four mines each. */
	struct FMatchField : FWarTestWorld
	{
		FMatchField()
		{
			UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
			ANavMeshBoundsVolume* Bounds = World->SpawnActor<ANavMeshBoundsVolume>();
			UBoxComponent* Box = NewObject<UBoxComponent>(Bounds); // a volume gets its brush only in the editor
			Box->SetBoxExtent(FVector(9000.f, 5000.f, 500.f));
			Box->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
			Box->RegisterComponent();
			Nav->OnNavigationBoundsUpdated(Bounds);
			// Other threads make the mesh in real time; the match runs faster than that.
			Match->On(EWarPhase::Outcome).AddLambda([Nav](float)
			{
				if (Nav->IsNavigationBuildInProgress())
				{
					FPlatformProcess::Sleep(0.002f);
				}
			});
			for (const int32 Side : {1, 2})
			{
				const FVector At = Start(Side);
				World->SpawnActor<AWarStart>(At, FRotator::ZeroRotator)->Side = Side;
				const float Out = Side == 1 ? -1.f : 1.f;
				WarLinks::PlaceMine(*World, EWarResource::Gold, 3, At + FVector(Out * 1500.f, 800.f, 0.f));
				WarLinks::PlaceMine(*World, EWarResource::Metal, 3, At + FVector(Out * 1500.f, -800.f, 0.f));
				WarLinks::PlaceMine(*World, EWarResource::Stone, 3, At + FVector(0.f, 1700.f, 0.f));
				WarLinks::PlaceMine(*World, EWarResource::Crystal, 3, At + FVector(0.f, -1700.f, 0.f));
			}
		}

		/** Before this the computer does not attack (Computer.FirstAttack); the tests of its other reasons begin later. */
		void PassFirstMinutes() { Run(121.f); }

		static FVector Start(int32 Side) { return FVector(Side == 1 ? -5000.f : 5000.f, 0.f, 0.f); }

		template <class T> TArray<T*> Of(int32 Side, FName Type = NAME_None) const
		{
			TArray<T*> Found;
			for (UWarBody* Body : Match->Bodies())
			{
				T* Each = Cast<T>(Body);
				if (Each && Each->IsAlive() && Each->GetSide() == Side && (Type.IsNone() || Each->Type == Type))
				{
					Found.Add(Each);
				}
			}
			return Found;
		}

		bool Finished(int32 Side, FName Type) const
		{
			return Of<UWarBuilding>(Side, Type).ContainsByPredicate([](const UWarBuilding* Each) { return Each->IsFinished(); });
		}

		int32 Soldiers(int32 Side) const
		{
			return Of<UWarUnit>(Side).FilterByPredicate([](const UWarUnit* Each) { return !Each->Has(TEXT("hero")) && !Each->Has(TEXT("builder")); }).Num();
		}

		UWarBuilding* Building(FName Type, int32 Side, const FVector& At, float Built = 1.f)
		{
			return World->GetSubsystem<UWarBuildings>()->SpawnBuilding(Type, Side, At, 0, Built >= 1.f);
		}

	};
}

WAR_TEST(FWarComputerEconomyTest, "Computer.Economy")
bool FWarComputerEconomyTest::RunTest(const FString&)
{
	FMatchField Test;
	AWarGameMode::Found(*Test.Match, 1, Test.Start(1), false);
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
	TestTrue(TEXT("the hero converts the four mines around his start"), Test.Until([&] { return Test.Of<UWarMine>(2).Num() == 4; }, 120.f) > 0.f);
	if (!TestTrue(TEXT("a Citadel goes up"), Test.Until([&] { return Test.Finished(2, TEXT("citadel")); }, 200.f) >= 0.f))
	{
		return false;
	}
	TestTrue(TEXT("near the start"), FVector::Dist2D(Test.Of<UWarBuilding>(2, TEXT("citadel"))[0]->Place(), Test.Start(2)) < 2500.f);
	Test.Run(20.f);
	const float Wall = Test.Of<UWarBuilding>(2, TEXT("citadel"))[0]->DistanceTo(Test.Of<UWarUnit>(2, TEXT("dwarf-hero"))[0]->Place());
	TestTrue(FString::Printf(TEXT("the idle hero stands in nobody's way, %.0f cm from the Citadel"), Wall), Wall > 300.f);
	TestTrue(TEXT("then an Armory"), Test.Until([&] { return Test.Finished(2, TEXT("armory")); }, 200.f) >= 0.f);
	TestTrue(TEXT("the player's side waits for the player"), Test.Of<UWarMine>(1).IsEmpty() && Test.Of<UWarBuilding>(1).IsEmpty() && !Test.Of<UWarUnit>(1, TEXT("dwarf-hero"))[0]->Now());
	TestTrue(TEXT("builders go into the mines"), Test.Until([&] { return Test.Of<UWarMine>(2).ContainsByPredicate([](const UWarMine* Mine) { return Mine->Workers > 0; }); }, 400.f) >= 0.f);
	UE_LOG(LogWar, Display, TEXT("a builder works in a mine after %.0f s"), Test.Match->Seconds());
	TestTrue(TEXT("and one stays out"), Test.Of<UWarUnit>(2, TEXT("dwarven-smith")).Num() > 0);
	return true;
}

WAR_TEST(FWarComputerArmyTest, "Computer.Army")
bool FWarComputerArmyTest::RunTest(const FString&)
{
	FMatchField Test;
	UWarBuilding* Enemy = Test.Building(TEXT("citadel"), 1, Test.Start(1));
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 0.f, 0.f));
	Test.Building(TEXT("foundry"), 2, Test.Start(2) + FVector(-2400.f, -1800.f, 0.f));
	Test.Run(3.f); // the nav mesh
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
	Test.Match->Side(2)->Stock = {1000, 1000, 1000, 1000};
	Test.Run(60.f);
	const int32 Early = Test.Soldiers(2);
	TestTrue(FString::Printf(TEXT("it trains soldiers, %d in the first minute"), Early), Early > 0);
	TestTrue(TEXT("and attacks the enemy's Citadel"), Test.Until([&] { return Enemy->Hits < Enemy->MaxHits; }, 600.f) > 0.f);
	const auto There = [&]
	{
		Enemy->Hits = Enemy->MaxHits; // it never falls, so the first attack goes on
		Test.Match->Side(2)->Stock = {1000, 1000, 1000, 1000};
		return Test.Of<UWarUnit>(2).FilterByPredicate([&](const UWarUnit* Each) { return Enemy->DistanceTo(Each->Place()) < 2000.f; }).Num();
	};
	TestTrue(TEXT("those trained since follow when they are enough"), Test.Until([&] { return There() >= 14; }, 600.f) > 0.f);
	return true;
}

WAR_TEST(FWarComputerGuardTest, "Computer.Guard")
bool FWarComputerGuardTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Match->Side(2)->bComputer = true;
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	TArray<UWarUnit*> Guards;
	for (int32 Index = 0; Index < 4; ++Index)
	{
		Guards.Add(Test.Unit(TEXT("dwarf-infantry"), 2, 3500.f, Index * 200.f));
	}
	UWarUnit* Raider = Test.Unit(TEXT("dwarf-infantry"), 1, -4000.f, 0.f);
	Test.Run(3.f);
	TestFalse(TEXT("four soldiers wait at home: they do not know of the enemy far away"), Guards.ContainsByPredicate([](const UWarUnit* Each) { return Each->Now() != nullptr; }));
	Raider->GetOwner()->SetActorLocation(FVector(4800.f, 1300.f, 70.f));
	TestTrue(TEXT("beside the Citadel it does not live long"), Test.Until([&] { return !Raider->IsAlive(); }, 60.f) > 0.f);
	return true;
}

WAR_TEST(FWarComputerRallyTest, "Computer.Rally")
bool FWarComputerRallyTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	UWarBuilding* Armory = Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 0.f, 0.f)); // where new units would wait
	Test.Match->Side(2)->bComputer = true;
	Test.Run(3.f);
	const float Edge = Armory->DistanceTo(Armory->Rally);
	TestTrue(FString::Printf(TEXT("new units wait clear of the buildings, %.0f cm from the nearest"), Edge), Armory->bHasRally && Edge > 300.f);

	// Houses all the way to the enemy do not send them there.
	for (const float Out : {1600.f, 3000.f})
	{
		Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-Out - 400.f, 0.f, 0.f));
	}
	Test.Run(3.f);
	const double Far = FVector::Dist2D(Armory->Rally, Test.Start(2));
	TestTrue(FString::Printf(TEXT("beside the houses, not beyond them: %.0f m from the start"), Far / 100.0), Far < 3300.0);

	// One that the crowd pushed in between the walls of the Armory finds its way out.
	UWarUnit* Pushed = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	Pushed->GetOwner()->SetActorLocation(Armory->Place() + FVector(-1.415f, 1.185f, 0.f) * War::BuildCell() + FVector(0.f, 0.f, 96.f));
	Test.Run(1.f);
	TestTrue(TEXT("it stands inside"), Armory->DistanceTo(Pushed->Place()) <= 0.f);
	FWarOrder Go;
	Go.Place = FVector(0.f, 2500.f, 0.f);
	Test.Match->Order(1, {Pushed}, Go, false);
	TestTrue(TEXT("a unit inside the walls walks out"), Test.Until([&] { return FVector::Dist2D(Pushed->Place(), Go.Place) < 200.f; }, 60.f) > 0.f);
	return true;
}

WAR_TEST(FWarComputerShortTest, "Computer.Short")
bool FWarComputerShortTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 0.f, 0.f));
	Test.Match->Side(2)->bComputer = true;
	Test.Match->Side(2)->Stock = {1000, 0, 0, 0}; // Infantry, which it lacks most, needs metal
	Test.Run(90.f);
	const int32 Runners = Test.Of<UWarUnit>(2, TEXT("dwarf-runner")).Num();
	TestTrue(FString::Printf(TEXT("without metal it trains what gold buys, %d Runners"), Runners), Runners >= 2);
	TestTrue(TEXT("but does not fill its army with it"), Runners <= 6);
	return true;
}

WAR_TEST(FWarComputerRichTest, "Computer.Rich")
bool FWarComputerRichTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 1000.f, 0.f));
	Test.Building(TEXT("foundry"), 2, Test.Start(2) + FVector(-2400.f, -1400.f, 0.f));
	Test.Run(3.f); // the nav mesh
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2) + FVector(-1200.f, 0.f, 0.f), true);
	Test.Match->Side(2)->Stock = {2000, 2000, 2000, 2000};
	const float Took = Test.Until([&] { return Test.Of<UWarBuilding>(2, TEXT("armory")).Num() == 2; }, 180.f);
	TestTrue(FString::Printf(TEXT("with plenty in stock it does not wait for soldiers to build on; %d soldiers then"), Test.Soldiers(2)), Took >= 0.f);
	return true;
}

WAR_TEST(FWarComputerPriceTest, "Computer.Price")
bool FWarComputerPriceTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Test.Unit(TEXT("undead-hero"), 2, 5000.f, 3000.f); // Merchant 11: all costs 98%
	Test.Unit(TEXT("dwarven-smith"), 2, 3500.f, 0.f);
	Test.Run(3.f); // the nav mesh
	Test.Match->Side(2)->bComputer = true;
	Test.Match->Side(2)->Stock = {98, 98, 0, 98};
	TestTrue(TEXT("an Armory for 98 instead of 100"), Test.Until([&] { return !Test.Of<UWarBuilding>(2, TEXT("armory")).IsEmpty(); }, 60.f) >= 0.f);

	FMatchField Other;
	Other.Building(TEXT("citadel"), 2, Other.Start(2));
	Other.Building(TEXT("armory"), 2, Other.Start(2) + FVector(-2400.f, 1000.f, 0.f));
	Other.Building(TEXT("foundry"), 2, Other.Start(2) + FVector(-2400.f, -1400.f, 0.f));
	Other.Unit(TEXT("undead-hero"), 2, 5000.f, 3000.f);
	Other.Match->Side(2)->bComputer = true;
	Other.Match->Side(2)->Stock = {39, 0, 0, 0};
	TestTrue(TEXT("a Runner for 39 instead of 40"), Other.Until([&] { return Other.Match->Side(2)->Stock.Gold == 0; }, 20.f) >= 0.f);
	return true;
}

WAR_TEST(FWarComputerResearchTest, "Computer.Research")
bool FWarComputerResearchTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 1000.f, 0.f));
	Test.Building(TEXT("foundry"), 2, Test.Start(2) + FVector(-2400.f, -1400.f, 0.f));
	AWarSide& Side = *Test.Match->Side(2);
	Side.bComputer = true;
	Side.Stock = {300, 300, 300, 300};
	Test.Run(20.f);
	const auto Asked = [&]
	{
		return !Side.Known.IsEmpty() || Test.Of<UWarBuilding>(2).ContainsByPredicate([](const UWarBuilding* Each)
			{ return Each->Queue.ContainsByPredicate([&](const FWarWork& Work) { return Each->Plan().Research(Work.What) != nullptr; }); });
	};
	TestFalse(TEXT("the first soldiers come before any research"), Asked());
	Test.Until([&]
	{
		Side.Stock = {1000, 1000, 1000, 1000};
		return Side.Known.Contains(TEXT("weaponsmith-2")) && Side.Known.Contains(TEXT("armorer-2"));
	}, 600.f);
	TestTrue(TEXT("with stock left it learns better weapons and armour, both levels"), Side.Known.Contains(TEXT("weaponsmith-2")) && Side.Known.Contains(TEXT("armorer-2")));
	return true;
}

WAR_TEST(FWarComputerSavesTest, "Computer.Saves")
bool FWarComputerSavesTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2))->Level = 3;
	int32 Out = 0;
	for (const TCHAR* Type : {TEXT("armory"), TEXT("armory"), TEXT("armory"), TEXT("armory"), TEXT("foundry"), TEXT("workshop"), TEXT("brewery")})
	{
		Test.Building(Type, 2, Test.Start(2) + FVector(2400.f, -5400.f + 1800.f * Out++, 0.f));
	}
	for (int32 Index = 0; Index < 10; ++Index)
	{
		Test.Unit(TEXT("dwarf-infantry"), 2, 3000.f, -700.f + 150.f * Index);
	}
	AWarSide& Side = *Test.Match->Side(2);
	Side.bComputer = true;
	Side.Stock = {0, 1000, 0, 0};
	int32 Steps = 0;
	const float Took = Test.Until([&]
	{
		Side.Stock.Gold += ++Steps % 5 == 0; // 240 in a minute, which new soldiers can use up
		return Side.Known.Contains(TEXT("weaponsmith-1"));
	}, 240.f);
	TestTrue(FString::Printf(TEXT("with enough soldiers it saves for better weapons, known after %.0f s"), Took), Took >= 0.f);
	return true;
}

WAR_TEST(FWarComputerFullTest, "Computer.Full")
bool FWarComputerFullTest::RunTest(const FString&)
{
	FMatchField Test;
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Citadel->Level = 3;
	int32 Out = 0;
	for (const TCHAR* Type : {TEXT("armory"), TEXT("armory"), TEXT("foundry"), TEXT("workshop"), TEXT("brewery")})
	{
		Test.Building(Type, 2, Test.Start(2) + FVector(-2400.f, -3600.f + 1800.f * Out++, 0.f));
	}
	Test.Run(3.f); // the nav mesh
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2) + FVector(-1200.f, 0.f, 0.f), true);
	AWarSide& Side = *Test.Match->Side(2);
	// The stock is full, and level 4 costs half of what it can hold: three times the price never fits.
	const auto Full = [&](TFunctionRef<bool()> Done)
	{
		return [&Side, Done]
		{
			Side.Stock = {Side.StockLimit, Side.StockLimit, Side.StockLimit, Side.StockLimit};
			return Done();
		};
	};
	TestTrue(TEXT("with a full stock the Citadel goes on to level 4 without waiting for soldiers"), Test.Until(Full([&] { return Citadel->Level == 4; }), 180.f) >= 0.f);
	TestTrue(TEXT("and more Armories go up"), Test.Until(Full([&] { return Test.Of<UWarBuilding>(2, TEXT("armory")).Num() >= 4; }), 300.f) >= 0.f);
	TestTrue(TEXT("up to level 5, for the Dwarf Lords"), Test.Until(Full([&] { return Test.Of<UWarUnit>(2, TEXT("dwarf-lord")).Num() >= 1; }), 400.f) >= 0.f);
	TestTrue(TEXT("most of the army limit is used"), Test.Until(Full([&] { return Side.ArmyUsed >= 0.8f * Side.ArmyLimit; }), 600.f) >= 0.f);
	UE_LOG(LogWar, Display, TEXT("army %d of %d after %.0f s"), Side.ArmyUsed, Side.ArmyLimit, Test.Match->Seconds());
	return true;
}

WAR_TEST(FWarComputerTradeTest, "Computer.Trade")
bool FWarComputerTradeTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2))->Level = 3;
	Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 1000.f, 0.f));
	Test.Building(TEXT("trading-post"), 2, Test.Start(2) + FVector(-2400.f, -1800.f, 0.f));
	AWarSide& Side = *Test.Match->Side(2);
	Side.bComputer = true;
	Side.Stock = {0, 0, 1500, 1500};
	int32 Crystal = 1500, Stone = 1500;
	const float Took = Test.Until([&]
	{
		Crystal = FMath::Min(Crystal, Side.Stock.Crystal);
		Stone = FMath::Min(Stone, Side.Stock.Stone);
		return Test.Soldiers(2) >= 4;
	}, 120.f);
	TestTrue(FString::Printf(TEXT("without gold and metal it trades for them and trains four soldiers in %.0f s"), Took), Took >= 0.f);
	TestTrue(FString::Printf(TEXT("some of what piled up stays: %d crystal, %d stone"), Crystal, Stone), Crystal >= 300 && Stone >= 300 && Crystal + Stone < 3000);
	return true;
}

WAR_TEST(FWarComputerTradeSavesTest, "Computer.TradeSaves")
bool FWarComputerTradeSavesTest::RunTest(const FString&)
{
	// All stands that comes before Citadel level 5, for 1000 gold and 500 of the others.
	struct FCase { int32 Crystal; int32 Least, Most; const TCHAR* What; };
	for (const FCase& Case : {FCase{750, 750, 750, TEXT("750 crystal: 500 of it is saved for, nothing is traded")}, {1600, 800, 1500, TEXT("1600 crystal: some is traded, never the 500")}})
	{
		FMatchField Test;
		Test.Building(TEXT("citadel"), 2, Test.Start(2))->Level = 4;
		int32 Out = 0;
		for (const TCHAR* Type : {TEXT("armory"), TEXT("armory"), TEXT("armory"), TEXT("armory"), TEXT("foundry"), TEXT("foundry"), TEXT("workshop"), TEXT("brewery"), TEXT("college"), TEXT("trading-post")})
		{
			Test.Building(Type, 2, Test.Start(2) + FVector(2400.f + 2400.f * (Out / 5), -3600.f + 1800.f * (Out % 5), 0.f));
			++Out;
		}
		for (int32 Index = 0; Index < 20; ++Index)
		{
			Test.Unit(TEXT("dwarf-infantry"), 2, 3000.f + 150.f * (Index / 10), -700.f + 150.f * (Index % 10));
		}
		AWarSide& Side = *Test.Match->Side(2);
		for (const TArray<FString>& Row : FWarCatalog::Get().Table(TEXT("computer-player"), TEXT("research"))->Rows)
		{
			Side.Known.Add(*Row[0]);
		}
		Side.bComputer = true;
		Side.Stock = {0, 0, Case.Crystal, 0};
		Test.Run(10.f);
		TestTrue(FString::Printf(TEXT("%s; %d are left"), Case.What, Side.Stock.Crystal), Side.Stock.Crystal >= Case.Least && Side.Stock.Crystal <= Case.Most);
	}
	return true;
}

WAR_TEST(FWarComputerPostTest, "Computer.TradingPost")
bool FWarComputerPostTest::RunTest(const FString&)
{
	for (const bool bPiled : {true, false})
	{
		FMatchField Test;
		Test.Building(TEXT("citadel"), 2, Test.Start(2))->Level = 2;
		Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 1000.f, 0.f));
		Test.Building(TEXT("foundry"), 2, Test.Start(2) + FVector(-2400.f, -1400.f, 0.f));
		Test.Unit(TEXT("dwarven-smith"), 2, 3500.f, 0.f);
		Test.Run(3.f); // the nav mesh
		AWarSide& Side = *Test.Match->Side(2);
		Side.bComputer = true;
		Side.Stock = bPiled ? FWarCost{0, 0, 1400, 1400} : FWarCost{0, 0, 100, 100};
		int32 Steps = 0;
		const float Took = Test.Until([&]
		{
			Side.Stock.Gold += ++Steps % 5 == 0; // 240 in a minute
			return !Test.Of<UWarBuilding>(2, TEXT("trading-post")).IsEmpty();
		}, 150.f);
		TestEqual(FString::Printf(TEXT("with %d crystal and stone a Trading Post comes before 14 soldiers, after %.0f s; %d soldiers"), bPiled ? 1400 : 100, Took, Test.Soldiers(2)), Took >= 0.f, bPiled);
	}
	return true;
}

WAR_TEST(FWarComputerPatienceTest, "Computer.Patience")
bool FWarComputerPatienceTest::RunTest(const FString&)
{
	FMatchField Test;
	const FVector Enemy = Test.Building(TEXT("citadel"), 1, Test.Start(1))->Place(); // it may fall in the test
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	for (const float Out : {-1800.f, 1800.f})
	{
		Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(0.f, Out, 0.f)); // its army is far from its limit
	}
	Test.PassFirstMinutes();
	Test.Match->Side(2)->bComputer = true;
	const auto Attack = [&](float Seconds)
	{
		for (int32 Index = 0; Index < 10; ++Index)
		{
			Test.Unit(TEXT("dwarf-infantry"), 2, 3300.f + 150.f * (Index % 5), -300.f + 150.f * (Index / 5));
		}
		const float Took = Test.Until([&] { return Test.Of<UWarUnit>(2).FilterByPredicate([&](const UWarUnit* Each) { return Each->Now() && FVector::Dist2D(Each->Now()->Place, Enemy) < 2000.f; }).Num() >= 9; }, Seconds);
		for (UWarUnit* Each : Test.Of<UWarUnit>(2))
		{
			Each->Hurt(100000.f, nullptr);
		}
		Test.Run(5.f);
		return Took;
	};
	TestTrue(TEXT("ten soldiers attack"), Attack(60.f) >= 0.f);
	const float Again = Attack(400.f);
	TestTrue(FString::Printf(TEXT("after an attack that failed it waits for more, but not for ever: ten go again after %.0f s"), Again), Again > 60.f);
	return true;
}

/** Units bought with set-up points make an army from the first second: it still waits for the Citadel (owner, 2027-01-01). */
WAR_TEST(FWarComputerBaseFirstTest, "Computer.BaseFirst")
bool FWarComputerBaseFirstTest::RunTest(const FString&)
{
	const auto Army = [](FMatchField& Test)
	{
		for (int32 Index = 0; Index < 12; ++Index)
		{
			Test.Unit(TEXT("dwarf-infantry"), 2, 3600.f + 150.f * (Index % 3), -300.f + 150.f * (Index / 3));
		}
	};
	const auto Marches = [](const FMatchField& Test)
	{
		return Test.Of<UWarUnit>(2).ContainsByPredicate([](const UWarUnit* Each) { return Each->Doing(EWarOrder::AttackMove) && Each->Now()->Place.X < 0.0; });
	};
	{
		FMatchField Test;
		Test.PassFirstMinutes();
		AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
		Army(Test);
		TWeakObjectPtr<UWarUnit> Raider; // the dead are cleared away
		bool bCame = false;
		bool bEarly = false;
		const double Began = Test.Match->Seconds();
		const float Stands = Test.Until([&]
		{
			if (!bCame && Test.Match->Seconds() > Began + 10.0)
			{
				Raider = Test.Unit(TEXT("dwarf-infantry"), 1, 4000.f, 1300.f);
				bCame = true;
			}
			bEarly |= Marches(Test);
			return Test.Finished(2, TEXT("citadel"));
		}, 200.f);
		TestTrue(TEXT("a Citadel goes up"), Stands > 20.f);
		TestFalse(TEXT("no soldier sets out before it stands"), bEarly);
		TestTrue(TEXT("who comes to the base falls before that"), bCame && !(Raider.IsValid() && Raider->IsAlive()));
		TestTrue(TEXT("the hero converts mines before that"), Test.Of<UWarMine>(2).Num() > 0);
		TestTrue(TEXT("then they set out at the next look"), Test.Until([&] { return Marches(Test); }, 17.f) >= 0.f);
	}

	struct FCase
	{
		const TCHAR* What;
		TFunction<void(FMatchField&)> Do;
		bool bGoes;
	};
	const auto Kill = [](FMatchField& Test, FName Type)
	{
		for (UWarBody* Each : Test.Of<UWarBody>(2, Type))
		{
			Each->Hurt(100000.f, nullptr);
		}
	};
	const FCase Cases[] = {
		{TEXT("with a builder and the price it waits"), [](FMatchField&) {}, false},
		{TEXT("without a builder the hero builds: it waits"), [&](FMatchField& Test) { Kill(Test, TEXT("dwarven-smith")); }, false},
		{TEXT("nobody left who builds"), [&](FMatchField& Test) { Kill(Test, TEXT("dwarven-smith")); Kill(Test, TEXT("dwarf-hero")); }, true},
		{TEXT("no price and no mine"), [&](FMatchField& Test) { Kill(Test, TEXT("dwarf-hero")); Test.Match->Side(2)->Stock = {}; }, true},
		{TEXT("no price, but mines that give it"), [&](FMatchField& Test)
		{
			Kill(Test, TEXT("dwarf-hero"));
			Test.Match->Side(2)->Stock = {};
			for (UWarMine* Mine : Test.Of<UWarMine>(War::Neutral))
			{
				if (Mine->Place().X > 0.0) { Mine->SetSide(2); }
			}
		}, false},
		{TEXT("a site that nobody can finish"), [&](FMatchField& Test) { Test.Building(TEXT("citadel"), 2, Test.Start(2) + FVector(1500.f, 0.f, 0.f), 0.f); Kill(Test, TEXT("dwarven-smith")); }, true},
		{TEXT("a Citadel that stood and fell"), [&](FMatchField& Test) { Test.Building(TEXT("citadel"), 2, Test.Start(2) + FVector(1500.f, 0.f, 0.f)); Test.Run(1.f); Kill(Test, TEXT("citadel")); }, true},
	};
	for (const FCase& Case : Cases)
	{
		FMatchField Test;
		Test.PassFirstMinutes();
		AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
		Army(Test);
		Case.Do(Test);
		bool bGoes = false;
		Test.Until([&] { bGoes |= Marches(Test); return bGoes; }, 20.f); // it looks after 15 s
		TestFalse(FString::Printf(TEXT("no Citadel yet: %s"), Case.What), Test.Finished(2, TEXT("citadel")));
		TestEqual(FString::Printf(TEXT("it attacks: %s"), Case.What), bGoes, Case.bGoes);
	}
	return true;
}

/** At least two minutes of the match before its first attack, whatever it has (owner, 2027-01-01). */
WAR_TEST(FWarComputerFirstAttackTest, "Computer.FirstAttack")
bool FWarComputerFirstAttackTest::RunTest(const FString&)
{
	for (const bool bCitadel : {true, false})
	{
		const auto Say = [&](const TCHAR* What) { return FString(bCitadel ? TEXT("with a Citadel: ") : TEXT("with nobody to build one: ")) + What; };
		FMatchField Test;
		if (bCitadel)
		{
			Test.Building(TEXT("citadel"), 2, Test.Start(2));
		}
		for (int32 Index = 0; Index < 12; ++Index)
		{
			Test.Unit(TEXT("dwarf-infantry"), 2, 3600.f + 150.f * (Index % 3), -300.f + 150.f * (Index / 3));
		}
		Test.Match->Side(2)->bComputer = true;
		TWeakObjectPtr<UWarUnit> Raider; // the dead are cleared away
		bool bCame = false;
		Test.Until([&]
		{
			if (!bCame && Test.Match->Seconds() > 20.0)
			{
				Raider = Test.Unit(TEXT("dwarf-infantry"), 1, 4000.f, 1300.f);
				bCame = true;
			}
			return Test.Of<UWarUnit>(2).ContainsByPredicate([](const UWarUnit* Each) { return Each->Doing(EWarOrder::AttackMove) && Each->Now()->Place.X < 0.0; });
		}, 200.f);
		const double At = Test.Match->Seconds();
		TestTrue(Say(*FString::Printf(TEXT("it sets out at the first look after 120 s, at %.0f s"), At)), At >= 120.0 && At < 137.0);
		TestTrue(Say(TEXT("who comes to the base falls before that")), bCame && !(Raider.IsValid() && Raider->IsAlive()));
	}
	return true;
}

WAR_TEST(FWarComputerCallBackTest, "Computer.CallBack")
bool FWarComputerCallBackTest::RunTest(const FString&)
{
	struct FCase
	{
		const TCHAR* What;
		FVector At;    // where sixteen enemies turn up
		float Gone;    // when the attack has come as far as this
		bool bGoesOn;
	};
	const FCase Cases[] = {
		{TEXT("not for a mine far out"), FVector(0.f, 4300.f, 0.f), 3000.f, true},
		{TEXT("not when it is nearer to the enemy than to its home"), FMatchField::Start(2) + FVector(0.f, -900.f, 0.f), -1000.f, true},
		{TEXT("but for its home while it is near"), FMatchField::Start(2) + FVector(0.f, -900.f, 0.f), 3000.f, false},
	};
	for (const FCase& Case : Cases)
	{
		FMatchField Test;
		UWarBuilding* Enemy = Test.Building(TEXT("citadel"), 1, Test.Start(1));
		Test.Building(TEXT("citadel"), 2, Test.Start(2));
		WarLinks::PlaceMine(*Test.World, EWarResource::Gold, 3, FVector(0.f, 4300.f, 0.f));
		for (UWarMine* Mine : Test.Of<UWarMine>(War::Neutral))
		{
			if (FMath::Abs(Mine->Place().X) < 100.f)
			{
				Mine->SetSide(2);
			}
		}
		for (int32 Index = 0; Index < 12; ++Index)
		{
			Test.Unit(TEXT("dwarf-infantry"), 2, 3600.f + 150.f * (Index % 3), -300.f + 150.f * (Index / 3));
		}
		Test.PassFirstMinutes();
		Test.Match->Side(2)->bComputer = true;
		const auto Marching = [&]
		{
			return Test.Of<UWarUnit>(2).FilterByPredicate([&](const UWarUnit* Each) { return Each->Now() && FVector::Dist2D(Each->Now()->Place, Enemy->Place()) < 2000.f; }).Num();
		};
		if (!TestTrue(TEXT("twelve soldiers attack"), Test.Until([&] { return Marching() >= 10 && Test.Of<UWarUnit>(2)[0]->Place().X < Case.Gone; }, 200.f) >= 0.f))
		{
			return false;
		}
		for (int32 Index = 0; Index < 16; ++Index)
		{
			Test.Unit(TEXT("dwarf-infantry"), 1, Case.At.X + 150.f * (Index % 4), Case.At.Y + 150.f * (Index / 4));
		}
		Test.Run(2.f);
		TestEqual(FString::Printf(TEXT("the attack is called back: %s (%d go on)"), Case.What, Marching()), Marching() >= 10, Case.bGoesOn);
	}
	return true;
}

WAR_TEST(FWarComputerOutpostTest, "Computer.Outpost")
bool FWarComputerOutpostTest::RunTest(const FString&)
{
	struct FCase
	{
		const TCHAR* What;
		FVector At;
		int32 Raiders;
		bool bGo;
	};
	const FCase Cases[] = {
		{TEXT("a mine far out, against 1"), FVector(300.f, 3800.f, 0.f), 1, true},
		{TEXT("a mine far out, against 6"), FVector(300.f, 3800.f, 0.f), 6, false},
		{TEXT("a place 10 cells from the Citadel, against 6: they gather first"), FMatchField::Start(2) + FVector(0.f, 2500.f, 0.f), 6, false},
		{TEXT("the Citadel itself, against 6"), FMatchField::Start(2) + FVector(0.f, 1100.f, 0.f), 6, true},
	};
	for (const FCase& Case : Cases)
	{
		FMatchField Test;
		Test.Building(TEXT("citadel"), 2, Test.Start(2))->Level = 4; // it sees 15 cells
		WarLinks::PlaceMine(*Test.World, EWarResource::Gold, 3, FVector(0.f, 4300.f, 0.f));
		for (UWarMine* Mine : Test.Of<UWarMine>(War::Neutral))
		{
			if (FMath::Abs(Mine->Place().X) < 100.f)
			{
				Mine->SetSide(2);
			}
		}
		TArray<UWarUnit*> Guards;
		for (int32 Index = 0; Index < 3; ++Index)
		{
			Guards.Add(Test.Unit(TEXT("dwarf-infantry"), 2, 3600.f, -2000.f + 150.f * Index));
		}
		Test.Run(3.f); // the nav mesh
		for (int32 Index = 0; Index < Case.Raiders; ++Index)
		{
			Test.Unit(TEXT("dwarf-infantry"), 1, Case.At.X + 150.f * Index, Case.At.Y);
		}
		Test.Match->Side(2)->bComputer = true;
		Test.Run(1.f); // before the six come nearer by themselves
		const bool bGo = Guards.ContainsByPredicate([](const UWarUnit* Each) { return Each->Now() != nullptr; });
		TestEqual(FString::Printf(TEXT("three soldiers go to %s"), Case.What), bGo, Case.bGo);
	}
	return true;
}

WAR_TEST(FWarComputerPlaceTest, "Computer.Place")
bool FWarComputerPlaceTest::RunTest(const FString&)
{
	FMatchField Test;
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Test.Run(3.f); // the nav mesh
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
	Test.Match->Side(2)->Stock = {200, 200, 200, 200}; // enough for one building at a time
	Test.Unit(TEXT("dwarven-smith"), 2, 3500.f, 0.f);
	TArray<UWarUnit*> Sent;
	TArray<FVector> Places;
	for (int32 Index = 0; Index < 2; ++Index)
	{
		UWarUnit* Builder = nullptr;
		Test.Until([&]
		{
			UWarUnit** Found = Test.Of<UWarUnit>(2).FindByPredicate([](const UWarUnit* Each) { return Each->Doing(EWarOrder::Build) && !Each->Now()->Target; });
			Builder = Found ? *Found : nullptr;
			return Builder != nullptr;
		}, 10.f);
		if (!TestNotNull(TEXT("a builder is sent to a place for the Armory"), Builder))
		{
			return false;
		}
		Sent.Add(Builder);
		Places.Add(Builder->Now()->Place);
		FWarOrder Stop; // as if the way was closed
		Stop.Place = Builder->Place();
		Test.Match->Order(2, {Builder}, Stop, false);
		Test.Run(0.1f);
	}
	TestTrue(TEXT("when he does not get there, the next place is another"), Places[0] != Places[1]);
	TestTrue(TEXT("and another builder goes, for he may be shut in"), Sent[0] != Sent[1]);
	return true;
}

WAR_TEST(FWarComputerCrowdedTest, "Computer.Crowded")
bool FWarComputerCrowdedTest::RunTest(const FString&)
{
	// Starting towers of two matches on L_Match, seen from the start, after which side 1 never built its Foundry.
	const TArray<FVector> Matches[] = {
		{FVector(-720.f, 1290.f, 0.f), FVector(-1600.f, 660.f, 0.f), FVector(-1060.f, -1100.f, 0.f)},
		{FVector(-980.f, -2100.f, 0.f), FVector(-940.f, 950.f, 0.f), FVector(-2350.f, -520.f, 0.f)}};
	for (const TArray<FVector>& Towers : Matches)
	{
		for (const int32 Side : {1, 2})
		{
			FMatchField Test;
			const FVector Start = Test.Start(Side);
			AStaticMeshActor* Floor = *TActorIterator<AStaticMeshActor>(Test.World);
			Floor->SetActorScale3D(FVector(68.f, 68.f, 1.f)); // on the map the ground is open for 34 m
			Floor->SetActorLocation(Start - FVector(0.f, 0.f, 50.f));
			for (const FVector& Out : Towers)
			{
				Test.Building(TEXT("tower"), Side, Start + (Side == 2 ? Out : -Out));
			}
			Test.Run(3.f); // the nav mesh
			AWarGameMode::Found(*Test.Match, Side, Start, true);
			for (const TCHAR* Type : {TEXT("citadel"), TEXT("armory"), TEXT("foundry")})
			{
				TestTrue(FString::Printf(TEXT("side %d finds room for its %s among towers and mines"), Side, Type), Test.Until([&] { return Test.Finished(Side, Type); }, 150.f) >= 0.f);
			}
			TestTrue(TEXT("then a second builder"), Test.Until([&] { return Test.Of<UWarUnit>(Side, TEXT("dwarven-smith")).Num() >= 2; }, 200.f) >= 0.f);
		}
	}
	return true;
}

WAR_TEST(FWarComputerNoRoomTest, "Computer.NoRoom")
bool FWarComputerNoRoomTest::RunTest(const FString&)
{
	FMatchField Test;
	const FVector Start = Test.Start(2);
	AStaticMeshActor* Floor = *TActorIterator<AStaticMeshActor>(Test.World);
	Floor->SetActorScale3D(FVector(44.f, 44.f, 1.f)); // only the Citadel fits on this ground
	Floor->SetActorLocation(Start - FVector(0.f, 0.f, 50.f));
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 2, Start);
	Citadel->Level = 2;
	for (const TCHAR* Type : {TEXT("armory"), TEXT("foundry"), TEXT("workshop")})
	{
		Test.Building(Type, 2, Start + FVector(4000.f, FCString::Strlen(Type) * 2000.f, 0.f));
	}
	Test.Unit(TEXT("dwarven-smith"), 2, Start.X, Start.Y + 1200.f);
	for (int32 Index = 0; Index < 10; ++Index)
	{
		Test.Unit(TEXT("dwarf-infantry"), 2, Start.X - 1500.f, Start.Y - 700.f + 150.f * Index);
	}
	Test.Run(3.f); // the nav mesh
	Test.Match->Side(2)->bComputer = true;
	Test.Match->Side(2)->Stock = {0, 1000, 0, 600};
	int32 Steps = 0;
	const float Took = Test.Until([&]
	{
		Test.Match->Side(2)->Stock.Gold += ++Steps % 5 == 0; // 240 in a minute, which new soldiers can use up
		return !Citadel->Queue.IsEmpty() || Citadel->Level > 2;
	}, 240.f);
	TestTrue(FString::Printf(TEXT("when a second Armory finds no room, the next in the order comes: Citadel level 3 after %.0f s"), Took), Took >= 0.f);
	return true;
}

WAR_TEST(FWarComputerReachTest, "Computer.Reach")
bool FWarComputerReachTest::RunTest(const FString&)
{
	// Where the first building goes, and then the same with that place inside a closed ring of walls.
	const float Ring = 4.5f * War::BuildCell();
	FVector First = FVector::ZeroVector;
	for (const bool bRing : {false, true})
	{
		FMatchField Test;
		Test.Building(TEXT("citadel"), 2, Test.Start(2));
		for (float Out = -Ring; bRing && Out <= Ring; Out += War::BuildCell())
		{
			for (const float Way : {-Ring, Ring})
			{
				Test.Building(TEXT("wall"), 1, First + FVector(Out, Way, 0.f));
				Test.Building(TEXT("wall"), 1, First + FVector(Way, Out, 0.f));
			}
		}
		Test.Run(3.f); // the nav mesh
		Test.Match->Side(2)->bComputer = true;
		Test.Match->Side(2)->Stock = {200, 200, 200, 200};
		UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 2, 5000.f, 3000.f);
		if (!TestTrue(TEXT("a builder is sent"), Test.Until([&] { return Smith->Doing(EWarOrder::Build); }, 10.f) >= 0.f))
		{
			return false;
		}
		const FVector At = Smith->Now()->Place;
		TestTrue(TEXT("not to a place without a way"), !bRing || FVector::Dist2D(At, First) > Ring);
		First = At;
	}
	return true;
}

WAR_TEST(FWarComputerExitTest, "Computer.Exit")
bool FWarComputerExitTest::RunTest(const FString&)
{
	FMatchField Test;
	UWarBuilding* Site = Test.Building(TEXT("armory"), 1, FVector::ZeroVector, 0.f);
	Site->Built = 0.95f;
	Site->Hits = Site->MaxHits * 0.95f;
	// A closed yard before its gate, two cells deep.
	const float Cell = War::BuildCell();
	const float Edge = 3.f * Cell;
	for (float Y = -4.5f; Y <= 4.5f; Y += 1.f)
	{
		Test.Building(TEXT("wall"), 1, FVector(Edge + 2.5f * Cell, Y * Cell, 0.f));
	}
	for (const float Way : {-1.f, 1.f})
	{
		Test.Building(TEXT("wall"), 1, FVector(Edge + 0.5f * Cell, Way * 4.5f * Cell, 0.f));
		Test.Building(TEXT("wall"), 1, FVector(Edge + 1.5f * Cell, Way * 4.5f * Cell, 0.f));
		for (float Y = 1.5f; Y <= 4.5f; Y += 1.f)
		{
			Test.Building(TEXT("wall"), 1, FVector(Edge - 0.5f * Cell, Way * Y * Cell, 0.f)); // up to the corner of the Armory
		}
	}
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, -1500.f, 0.f);
	Test.Run(3.f); // the nav mesh
	FWarOrder Build;
	Build.Kind = EWarOrder::Build;
	Build.Target = Site;
	Test.Match->Order(1, {Smith}, Build, false);
	if (!TestTrue(TEXT("the site is finished"), Test.Until([&] { return Site->IsFinished() && Smith->IsOnMap(); }, 60.f) > 0.f))
	{
		return false;
	}
	FWarOrder Go;
	Go.Place = FVector(-2500.f, 0.f, 0.f);
	Test.Match->Order(1, {Smith}, Go, false);
	TestTrue(TEXT("the builder comes out where a way leads on"), Test.Until([&] { return FVector::Dist2D(Smith->Place(), Go.Place) < 200.f; }, 60.f) > 0.f);
	return true;
}

WAR_TEST(FWarStartingTowersTest, "Computer.Towers")
bool FWarStartingTowersTest::RunTest(const FString&)
{
	FMatchField Test;
	AWarGameMode::Found(*Test.Match, 1, Test.Start(1), false);
	AWarGameMode::PlaceTowers(*Test.Match, 1, Test.Start(1));
	const TArray<UWarBuilding*> Towers = Test.Of<UWarBuilding>(1, TEXT("tower"));
	TestEqual(TEXT("three towers"), Towers.Num(), 3);
	for (const UWarBuilding* Each : Towers)
	{
		const double Cells = FVector::Dist2D(Each->Place(), Test.Start(1)) / War::Cell;
		TestTrue(FString::Printf(TEXT("finished, %.1f cells from the start"), Cells), Each->IsFinished() && Cells > 6.0 && Cells < 15.0);
	}
	TestTrue(TEXT("for nothing"), Test.Match->Side(1)->Stock == FWarCost{300, 300, 300, 300});
	return true;
}

WAR_TEST(FWarComputerHeroTest, "Computer.Hero")
bool FWarComputerHeroTest::RunTest(const FString&)
{
	FMatchField Test;
	AWarGameMode::Found(*Test.Match, 1, Test.Start(1), false);
	AWarGameMode::PlaceTowers(*Test.Match, 1, Test.Start(1));
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
	UWarUnit* Hero = Test.Of<UWarUnit>(2, TEXT("dwarf-hero"))[0];
	double Closest = MAX_dbl;
	Test.Until([&]
	{
		Closest = FMath::Min(Closest, FVector::Dist2D(Hero->Place(), Test.Start(1)));
		return !Hero->IsAlive();
	}, 200.f);
	TestTrue(FString::Printf(TEXT("its Hero leaves the free mines under enemy towers alone; he came as near as %.0f m"), Closest / 100.0), Hero->IsAlive() && Closest > 5200.0);
	TestEqual(TEXT("and takes his own four"), Test.Of<UWarMine>(2).Num(), 4);
	return true;
}

WAR_TEST(FWarComputerLevelAttackTest, "Computer.Level.Attack")
bool FWarComputerLevelAttackTest::RunTest(const FString&)
{
	// Ten soldiers make the first attack: a Squire is content with 4, an Emperor waits for 16.
	struct FRow { const TCHAR* Level; int32 Goes; };
	for (const FRow& Row : {FRow{TEXT("squire"), 4}, {TEXT("knight"), 6}, {TEXT(""), 10}, {TEXT("emperor"), 16}})
	{
		for (const int32 Soldiers : {Row.Goes - 1, Row.Goes})
		{
			FMatchField Test;
			Test.PassFirstMinutes();
			Test.Match->Side(2)->bComputer = true;
			Test.Match->Side(2)->Level = Row.Level;
			for (int32 Index = 0; Index < Soldiers; ++Index)
			{
				Test.Unit(TEXT("dwarf-infantry"), 2, 4000.f, (Index - Soldiers / 2) * 150.f);
			}
			Test.Run(18.f); // it looks after 15 s
			const bool bGoes = Test.Of<UWarUnit>(2).ContainsByPredicate([](const UWarUnit* Each) { return Each->Doing(EWarOrder::AttackMove); });
			TestEqual(FString::Printf(TEXT("'%s' attacks with %d"), Row.Level, Soldiers), bGoes, Soldiers == Row.Goes);
		}
	}
	return true;
}

WAR_TEST(FWarComputerLevelRepairTest, "Computer.Level.Repair")
bool FWarComputerLevelRepairTest::RunTest(const FString&)
{
	int32 Looks[2] = {0, 0};
	for (const int32 Index : {0, 1})
	{
		for (int32 Seed = 1; Seed <= 8; ++Seed)
		{
			FMatchField Test;
			Test.Match->Dice.Initialize(Seed);
			AWarSide& Side = *Test.Match->Side(2);
			UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 2, Test.Start(2));
			Side.bComputer = true;
			Side.Level = Index ? TEXT("emperor") : TEXT("squire");
			Side.Stock = {900, 900, 900, 900};
			Citadel->Hits = Citadel->MaxHits * 0.5f;
			Test.Run(25.f); // it looks after 20 s
			Looks[Index] += Citadel->Hits > Citadel->MaxHits * 0.5f;
		}
	}
	TestTrue(FString::Printf(TEXT("an Emperor repairs at once, a Squire seldom: %d and %d of 8"), Looks[1], Looks[0]), Looks[1] == 8 && Looks[0] <= 3);
	return true;
}

/** It sees as far as a player's units and buildings do (content/mechanics/sight.json), not farther. */
WAR_TEST(FWarComputerSightTest, "Computer.Sight")
bool FWarComputerSightTest::RunTest(const FString&)
{
	struct FRow { const TCHAR* Type; float Cells; bool bSees; };
	for (const FRow& Row : {FRow{TEXT("dwarf-infantry"), 6.5f, true}, {TEXT("dwarf-infantry"), 8.f, false}, {TEXT("dwarf-crossbow"), 9.5f, true}, {TEXT("dwarf-crossbow"), 11.f, false}})
	{
		FMatchField Test;
		Test.Match->Side(2)->bComputer = true;
		UWarUnit* Guard = Test.Unit(Row.Type, 2, 5000.f, 0.f);
		Guard->Stance = EWarStance::StandGround;
		UWarUnit* Raider = Test.Unit(TEXT("dwarf-runner"), 1, 5000.f - Row.Cells * War::Cell, 0.f);
		Raider->Stance = EWarStance::StandGround;
		// Who stands by the enemy fights by himself; the computer sends this one, who is too far to see it.
		UWarUnit* Sent = Test.Unit(TEXT("dwarf-infantry"), 2, 5000.f - (Row.Cells - 15.f) * War::Cell, 0.f);
		TestEqual(FString::Printf(TEXT("%s, an enemy %.1f cells away"), Row.Type, Row.Cells), Test.Until([&] { return Sent->Doing(EWarOrder::AttackMove); }, 2.f) >= 0.f, Row.bSees);
	}
	return true;
}

WAR_TEST(FWarComputerMatchTest, "Computer.Match")
bool FWarComputerMatchTest::RunTest(const FString&)
{
	FMatchField Test;
	AWarGameMode::Found(*Test.Match, 1, Test.Start(1), true);
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
	AWarGameMode::PlaceTowers(*Test.Match, 1, Test.Start(1));
	AWarGameMode::PlaceTowers(*Test.Match, 2, Test.Start(2));
	UWarVictory* Victory = Test.World->GetSubsystem<UWarVictory>();
	Victory->Watch();
	const float Took = Test.Until([&] { return !Test.Match->IsRunning(); }, 5400.f);
	if (Took < 0.f)
	{
		// Who still stands, and what he does: a match that does not end has somebody stuck.
		const UWarCombat* Combat = Test.World->GetSubsystem<UWarCombat>();
		for (const UWarBody* Body : Test.Match->Bodies())
		{
			const UWarUnit* Unit = Cast<UWarUnit>(Body);
			const UWarBody* Foe = Unit ? Combat->Victim(*Unit) : nullptr;
			const FWarOrder* Now = Unit ? Unit->Now() : nullptr;
			UE_LOG(LogWar, Display, TEXT("MEETING left: side %d %s at %.0f %.0f, hits %.0f, order %d to %.0f %.0f muster %d, foe %s at %.0f %.0f"), Body->GetSide(), *Body->Type.ToString(), Body->Place().X, Body->Place().Y, Body->Hits,
				Now ? int32(Now->Kind) : -1, Now ? Now->Place.X : 0.0, Now ? Now->Place.Y : 0.0, Now ? Now->Muster : 0, Foe ? *Foe->Type.ToString() : TEXT("-"), Foe ? Foe->Place().X : 0.0, Foe ? Foe->Place().Y : 0.0);
		}
	}
	TestTrue(FString::Printf(TEXT("two computers play a match to its end in %.0f s; soldiers now %d and %d"), Took, Test.Soldiers(1), Test.Soldiers(2)), Took > 0.f);
	TestTrue(TEXT("and one of them has lost"), Test.Match->Side(1)->bLost != Test.Match->Side(2)->bLost);
	UE_LOG(LogWar, Display, TEXT("the match took %.0f s"), Took);
	return true;
}

#endif
