#include "Game/Buildings/WarBuilding.h"
#include "Game/Computer/WarComputerLinks.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarMine.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"
#if WAR_HAS_BUILDINGS
#include "Game/Buildings/WarBuildings.h"
#endif

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** Two starts 100 m apart with four mines each, and plain verbs for the systems that are not there. */
	struct FMatchField : FWarTestWorld
	{
		FMatchField()
		{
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
#if !WAR_HAS_ECONOMY
			StandInEconomy();
#endif
#if !WAR_HAS_BUILDINGS
			StandInBuildings();
#endif
#if !WAR_HAS_COMBAT
			StandInCombat();
#endif
		}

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
#if WAR_HAS_BUILDINGS
			return World->GetSubsystem<UWarBuildings>()->SpawnBuilding(Type, Side, At, 0, Built >= 1.f);
#else
			UWarBuilding* Made = NewObject<UWarBuilding>(World->SpawnActor<AStaticMeshActor>(At, FRotator::ZeroRotator));
			Made->Setup(*FWarCatalog::Get().Building(Type), Side);
			Made->Built = Built;
			Made->RegisterComponent();
			return Made;
#endif
		}

	private:
		void StandInEconomy()
		{
			Match->Teach(EWarOrder::Convert, [this](UWarUnit& Unit, FWarOrder& Order, float Seconds)
			{
				if (Order.Target->DistanceTo(Unit.Place()) > 2000.f)
				{
					Unit.WalkTo(*Order.Target, 1500.f);
					Order.Seconds = 0.f;
				}
				for (UWarBody* Body : Order.Seconds >= 10.f ? Match->Bodies() : TArray<TObjectPtr<UWarBody>>())
				{
					if (Body->IsA<UWarMine>() && Body->DistanceTo(Unit.Place()) <= 2000.f)
					{
						Body->SetSide(Unit.GetSide());
					}
				}
				return Order.Seconds >= 10.f ? EWarStep::Done : EWarStep::Going;
			});
			Match->Teach(EWarOrder::Work, [](UWarUnit& Unit, FWarOrder& Order, float)
			{
				if (Unit.WalkTo(*Order.Target, 50.f) != EWarWalk::Arrived)
				{
					return EWarStep::Going;
				}
				CastChecked<UWarMine>(Order.Target)->Workers += 2;
				Unit.GetOwner()->Destroy();
				return EWarStep::Going;
			});
			Match->On(EWarPhase::Economy).AddLambda([this](float Seconds)
			{
				if ((Paid += Seconds) >= 1.f)
				{
					Paid -= 1.f;
					for (int32 Side : {1, 2})
					{
						for (const UWarMine* Mine : Of<UWarMine>(Side))
						{
							Match->Side(Side)->Receive(Mine->Kind, 2 + Mine->Workers / 4);
						}
					}
				}
			});
		}

		void StandInBuildings()
		{
			Match->TeachCommand(TEXT("place"), [this](AWarSide& Side, const FWarCommand& Command)
			{
				const FString Why = WarLinks::WhyNotPlace(*World, Side, Command.What, Command.Place);
				if (Why.IsEmpty() && Side.Pay(FWarCatalog::Get().Building(Command.What)->Cost))
				{
					FWarOrder Order;
					Order.Kind = EWarOrder::Build;
					Order.Target = Building(Command.What, Side.Number, Command.Place, 0.01f);
					CastChecked<UWarUnit>(Command.Units[0])->Give(Order);
				}
				return Why;
			});
			Match->Teach(EWarOrder::Build, [](UWarUnit& Unit, FWarOrder& Order, float Seconds)
			{
				UWarBuilding* Site = CastChecked<UWarBuilding>(Order.Target);
				if (Unit.WalkTo(*Site, 800.f) == EWarWalk::Arrived)
				{
					Site->Built = FMath::Min(Site->Built + Seconds / 10.f, 1.f);
				}
				return Site->IsFinished() || !Site->IsAlive() ? EWarStep::Done : EWarStep::Going;
			});
			const auto Make = [this](AWarSide& Side, const FWarCommand& Command, const FWarCost& Price)
			{
				if (!Side.Pay(Price))
				{
					return FString(TEXT("Too dear"));
				}
				CastChecked<UWarBuilding>(Command.Subject)->Queue.Add({Command.What, Price, 10.f, 0.f});
				return FString();
			};
			Match->TeachCommand(TEXT("train"), [Make](AWarSide& Side, const FWarCommand& Command) { return Make(Side, Command, FWarCatalog::Get().Unit(Command.What)->Cost); });
			Match->TeachCommand(TEXT("upgrade"), [Make](AWarSide& Side, FWarCommand Command)
			{
				Command.What = Command.Subject->Type;
				return Make(Side, Command, {300, 0, 0, 100});
			});
			Match->TeachCommand(TEXT("rally"), [](AWarSide&, const FWarCommand& Command)
			{
				CastChecked<UWarBuilding>(Command.Subject)->Rally = Command.Place;
				return FString();
			});
			Match->On(EWarPhase::Production).AddLambda([this](float Seconds)
			{
				for (int32 Side : {1, 2})
				{
					for (UWarBuilding* Each : Of<UWarBuilding>(Side))
					{
						if (!Each->Queue.IsEmpty() && (Each->Queue[0].Done += Seconds) >= Each->Queue[0].Seconds)
						{
							const FName What = Each->Queue[0].What;
							Each->Queue.RemoveAt(0);
							if (What == Each->Type)
							{
								++Each->Level;
							}
							else
							{
								Match->SpawnUnit(What, Side, Each->Place() + FVector(0.f, -900.f, 0.f));
							}
						}
					}
				}
			});
		}

		void StandInCombat()
		{
			const auto Fight = [this](UWarUnit& Unit, FWarOrder& Order, float Seconds)
			{
				UWarBody* Best = nullptr;
				for (UWarBody* Body : Match->Bodies())
				{
					if (Body->IsAlive() && Body->IsEnemyOf(Unit) && Body->DistanceTo(Unit.Place()) < (Best ? Best->DistanceTo(Unit.Place()) : 2400.f))
					{
						Best = Body;
					}
				}
				if (!Best)
				{
					return Order.Kind == EWarOrder::AttackMove && Unit.Walk(Order.Place, 150.f) == EWarWalk::Walking ? EWarStep::Going : EWarStep::Done;
				}
				if (Unit.WalkTo(*Best, 150.f) != EWarWalk::Walking)
				{
					Best->Hurt(Unit.UnitType().Damage * Seconds, &Unit);
				}
				return EWarStep::Going;
			};
			Match->Teach(EWarOrder::Attack, Fight);
			Match->Teach(EWarOrder::AttackMove, Fight);
		}

		float Paid = 0.f;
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
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
	UWarBuilding* Enemy = Test.Building(TEXT("citadel"), 1, Test.Start(1));
	Test.Building(TEXT("citadel"), 2, Test.Start(2));
	Test.Building(TEXT("armory"), 2, Test.Start(2) + FVector(-2400.f, 0.f, 0.f));
	Test.Building(TEXT("foundry"), 2, Test.Start(2) + FVector(-2400.f, -1800.f, 0.f));
	Test.Match->Side(2)->Stock = {1000, 1000, 1000, 1000};
	Test.Run(60.f);
	const int32 Early = Test.Soldiers(2);
	TestTrue(FString::Printf(TEXT("it trains soldiers, %d in the first minute"), Early), Early > 0);
	TestTrue(TEXT("and attacks the enemy's Citadel"), Test.Until([&] { return Enemy->Hits < Enemy->MaxHits; }, 600.f) > 0.f);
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

WAR_TEST(FWarComputerMatchTest, "Computer.Match")
bool FWarComputerMatchTest::RunTest(const FString&)
{
	FMatchField Test;
	AWarGameMode::Found(*Test.Match, 1, Test.Start(1), true);
	AWarGameMode::Found(*Test.Match, 2, Test.Start(2), true);
	UWarVictory* Victory = Test.World->GetSubsystem<UWarVictory>();
	Victory->Watch();
	const float Took = Test.Until([&] { return !Test.Match->IsRunning(); }, 3600.f);
	TestTrue(FString::Printf(TEXT("two computers play a match to its end in %.0f s; soldiers now %d and %d"), Took, Test.Soldiers(1), Test.Soldiers(2)), Took > 0.f);
	TestTrue(TEXT("and one of them has lost"), Test.Match->Side(1)->bLost != Test.Match->Side(2)->bLost);
	UE_LOG(LogWar, Display, TEXT("the match took %.0f s"), Took);
	return true;
}

#endif
