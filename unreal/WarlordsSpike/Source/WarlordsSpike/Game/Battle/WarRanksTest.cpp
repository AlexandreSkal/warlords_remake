#include "Algo/Count.h"
#include "Game/Battle/WarBench.h"
#include "Game/Buildings/WarBuildingsTest.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

#if WITH_DEV_AUTOMATION_TESTS

/**
 * Armies meet on an open field with a nav mesh and no window, and it is counted who fights and who is stuck (T713).
 * -RanksTrace writes where everybody stands, twice a second, for unreal/scripts/draw_ranks.py.
 */
namespace
{
	using FTroops = TArray<TPair<FName, int32>>;

	struct FMeeting
	{
		float Stuck = 0.f;    // share of the fighters by hand who neither reach an enemy nor get on, from first contact to the first half lost
		float Fighting = 0.f; // share of them with an enemy in reach, over the same time
		float Contact = 0.f, Seconds = 0.f;
		int32 Left[2] = {0, 0};
	};

	FMeeting Meet(const TCHAR* Name, const FTroops& One, int32 WideOne, const FTroops& Other, int32 WideOther)
	{
		FWarTestWorld Test;
		UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
		Nav->OnNavigationBoundsUpdated(Test.World->SpawnActor<AWarTestNavBounds>());
		Test.Run(0.1f);
		Test.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
		UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
		int32 Began[2] = {0, 0};
		for (int32 Side = 1; Side <= 2; ++Side)
		{
			const float Ahead = Side == 1 ? 1.f : -1.f;
			const int32 Wide = Side == 1 ? WideOne : WideOther;
			TArray<UWarUnit*> Army;
			for (const TPair<FName, int32>& Troop : Side == 1 ? One : Other)
			{
				for (int32 Index = 0; Index < Troop.Value; ++Index)
				{
					const int32 Place = Army.Num();
					Army.Add(Test.Match->SpawnUnit(Troop.Key, Side, FVector(-Ahead * (1000.f + 170.f * (Place / Wide)), (Place % Wide - (Wide - 1) * 0.5f) * 170.f, 0.f), Side == 1 ? 0.f : 180.f));
				}
			}
			Began[Side - 1] = Army.Num();
			FWarOrder Go;
			Go.Kind = EWarOrder::AttackMove;
			for (UWarUnit* Each : Army) // each on his own, as they stand
			{
				Go.Place = FVector(Ahead * 800.f, Each->Place().Y, 0.f);
				Each->Give(Go);
			}
		}
		const bool bTrace = FParse::Param(FCommandLine::Get(), TEXT("RanksTrace"));
		TMap<const UWarBody*, FVector> Were;
		int32 Samples = 0, Stuck = 0, Fighting = 0;
		FMeeting Seen;
		constexpr float Every = 0.5f;
		for (float Time = 0.f; Time < 60.f; Time += Every)
		{
			Test.Run(Every);
			int32 Alive[2] = {0, 0}, Held = 0, Strikes = 0, Hands = 0;
			for (UWarBody* Body : Test.Match->Bodies())
			{
				const UWarUnit* Unit = Cast<UWarUnit>(Body);
				if (!Unit || !Unit->IsAlive()) { continue; }
				++Alive[Unit->GetSide() - 1];
				const UWarBody* Foe = Combat.Victim(*Unit);
				const bool bReach = Foe && Combat.InReach(*Unit, *Foe);
				const FVector* Was = Were.Find(Unit);
				const bool bHeld = !bReach && Was && FVector::Dist2D(*Was, Unit->Place()) < 0.25f * Every * Unit->Speed();
				if (Unit->UnitType().Range <= 0)
				{
					++Hands;
					Held += bHeld;
					Strikes += bReach;
				}
				Were.Add(Unit, Unit->Place());
				if (bTrace)
				{
					UE_LOG(LogWar, Display, TEXT("RANKS %s %.1f %d %s %.0f %.0f %.0f %d %.0f %.0f"), Name, Time, Unit->GetSide(), *Unit->Type.ToString(), Unit->Place().X, Unit->Place().Y, Unit->Radius(),
						bReach ? 2 : bHeld ? 1 : 0, Foe ? Foe->Place().X : 0.0, Foe ? Foe->Place().Y : 0.0);
				}
			}
			Seen.Contact = Strikes && Seen.Contact == 0.f ? Time : Seen.Contact;
			if (Seen.Contact > 0.f && Alive[0] * 2 > Began[0] && Alive[1] * 2 > Began[1])
			{
				Samples += Hands;
				Stuck += Held;
				Fighting += Strikes;
			}
			Seen.Left[0] = Alive[0];
			Seen.Left[1] = Alive[1];
			Seen.Seconds = Time;
			if (!Alive[0] || !Alive[1]) { break; }
		}
		Seen.Stuck = float(Stuck) / FMath::Max(Samples, 1);
		Seen.Fighting = float(Fighting) / FMath::Max(Samples, 1);
		UE_LOG(LogWar, Display, TEXT("MEETING %s: contact %.1f s, fighting %.0f %%, stuck %.0f %%, over at %.1f s, left %d and %d"),
			Name, Seen.Contact, 100.f * Seen.Fighting, 100.f * Seen.Stuck, Seen.Seconds, Seen.Left[0], Seen.Left[1]);
		return Seen;
	}

	const FName Axe(TEXT("dwarf-infantry")), Orc(TEXT("orc")), Ogre(TEXT("ogre")), Goblin(TEXT("goblin")), Lord(TEXT("runelord")), Ballista(TEXT("ballista"));
}

WAR_TEST(FWarRanksTest, "Battle.Ranks.Equal")
bool FWarRanksTest::RunTest(const FString&)
{
	const FMeeting Seen = Meet(TEXT("equal"), {{Axe, 30}}, 10, {{Orc, 30}}, 10);
	TestTrue(FString::Printf(TEXT("few are stuck: %.0f %%"), 100.f * Seen.Stuck), Seen.Stuck < 0.2f);
	return true;
}

WAR_TEST(FWarRanksDeepTest, "Battle.Ranks.Deep")
bool FWarRanksDeepTest::RunTest(const FString&)
{
	const FMeeting Seen = Meet(TEXT("deep"), {{Axe, 40}}, 5, {{Orc, 40}}, 10);
	TestTrue(FString::Printf(TEXT("few are stuck: %.0f %%"), 100.f * Seen.Stuck), Seen.Stuck < 0.2f);
	return true;
}

WAR_TEST(FWarRanksMixedTest, "Battle.Ranks.Mixed")
bool FWarRanksMixedTest::RunTest(const FString&)
{
	const FMeeting Seen = Meet(TEXT("mixed"), {{Axe, 20}, {Ballista, 3}, {Lord, 6}}, 10, {{Ogre, 10}, {Goblin, 20}}, 10);
	TestTrue(FString::Printf(TEXT("few are stuck: %.0f %%"), 100.f * Seen.Stuck), Seen.Stuck < 0.2f);
	return true;
}

WAR_TEST(FWarRanksFliersTest, "Battle.Ranks.Fliers")
bool FWarRanksFliersTest::RunTest(const FString&)
{
	// The fight of the owner on the bench: 120 Dwarves with 20 Griffons are told to attack, and all of them must go (T718).
	for (const bool bBoth : {false, true})
	{
		FWarTestWorld Test;
		UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
		Nav->OnNavigationBoundsUpdated(Test.World->SpawnActor<AWarTestNavBounds>());
		Test.Run(0.1f);
		Test.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
		UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
		UWarBench& Bench = *Test.World->GetSubsystem<UWarBench>();
		Bench.Open(TEXT("?Bench=1?Army1=dwarves_dwarf-berserker.10_ballista.10_dwarf-crossbow.20_dwarf-runner.20_dwarf-lord.20_runelord.20_griffon.20?Army2=orcs_goblin.10_orc.10_giant.10_gobshooter.10_ogre.20"), false);
		Test.Run(1.f);
		TMap<const UWarUnit*, FVector> Were;
		TMap<const UWarUnit*, float> Still;
		int32 Began = 0, Most = 0;
		for (const UWarUnit* Each : Bench.Alive(1)) { Were.Add(Each, Each->Place()); }
		Bench.Order(bBoth ? 0 : 1, EWarBenchOrder::Attack);
		for (int32 Second = 1; Second <= 30 && !Bench.Alive(1).IsEmpty() && !Bench.Alive(2).IsEmpty(); ++Second)
		{
			Test.Run(1.f);
			TMap<FName, int32> Idle, All;
			FString One;
			for (const UWarUnit* Each : Bench.Alive(1))
			{
				const UWarBody* Foe = Combat.Victim(*Each);
				const bool bReach = Foe && Combat.InReach(*Each, *Foe);
				const bool bStill = !bReach && FVector::Dist2D(Were[Each], Each->Place()) < 0.15f * Each->Speed();
				float& Long = Still.FindOrAdd(Each);
				Long = bStill ? Long + 1.f : 0.f;
				All.FindOrAdd(Each->Type)++;
				if (Long >= 2.f)
				{
					Idle.FindOrAdd(Each->Type)++;
					One += Each->Type == TEXT("griffon") && One.Len() < 700 ? FString::Printf(TEXT(" [%.0f %.0f order %d muster %d foe %s %.0f]"), Each->Place().X, Each->Place().Y, Each->Now() ? int32(Each->Now()->Kind) : -1,
						Each->Now() ? Each->Now()->Muster : 0, Foe ? *Foe->Type.ToString() : TEXT("-"), Foe ? FVector::Dist2D(Foe->Place(), Each->Place()) : 0.0) : FString();
				}
				Were[Each] = Each->Place();
			}
			Began += Second == 5 ? Algo::CountIf(Bench.Alive(1), [&](const UWarUnit* Each) { return Still[Each] >= 2.f; }) : 0;
			Most = FMath::Max(Most, Second > 5 ? Idle.FindRef(TEXT("griffon")) : 0);
			UE_LOG(LogWar, Display, TEXT("MEETING fliers both %d, %d s: %d and %d; still 2 s: %s%s"), bBoth, Second, Bench.Alive(1).Num(), Bench.Alive(2).Num(),
				*FString::JoinBy(Idle, TEXT(", "), [&](const auto& Pair) { return FString::Printf(TEXT("%s %d/%d"), *Pair.Key.ToString(), Pair.Value, All[Pair.Key]); }), *One);
		}
		TestTrue(FString::Printf(TEXT("they stood in formation, so they set out at once: %d still wait after 5 s"), Began), Began < 12);
		TestTrue(FString::Printf(TEXT("the Griffons fly over their own to the enemy: %d stand still at most"), Most), Most <= 3);
	}
	return true;
}

WAR_TEST(FWarRanksOverTest, "Battle.Ranks.Over")
bool FWarRanksOverTest::RunTest(const FString&)
{
	// Who flies and who walks never touch: a Griffon goes over three ranks and stops over the last; one of them walks off below it (T719).
	for (const int32 Side : {1, 2})
	{
		FWarTestWorld Test;
		UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
		Nav->OnNavigationBoundsUpdated(Test.World->SpawnActor<AWarTestNavBounds>());
		Test.Run(0.1f);
		Test.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
		TArray<UWarUnit*> Ranks;
		TArray<FVector> Stood;
		for (int32 Index = 0; Index < 21; ++Index)
		{
			Ranks.Add(Test.Unit(Axe, Side, 600.f + 120.f * (Index / 7), 95.f * (Index % 7 - 3)));
		}
		UWarUnit* Flier = Test.Unit(TEXT("griffon"), 1, -400.f, 20.f);
		if (Side == 2) { Flier->Stance = EWarStance::StandGround; } // it is to fly, not to fight
		Test.Run(1.f);
		for (const UWarUnit* Each : Ranks) { Stood.Add(Each->Place()); }
		const double Lane = Flier->Place().Y;
		double Off = 0.0, Moved = 0.0;
		FWarOrder Go;
		Go.Kind = EWarOrder::Move;
		Go.Place = FVector(840.f, Lane, 0.f);
		Flier->Give(Go);
		for (int32 Step = 0; Step < 120; ++Step)
		{
			Test.Run(0.05f);
			Off = FMath::Max(Off, FMath::Abs(Flier->Place().Y - Lane));
			for (int32 Index = 0; Index < Ranks.Num(); ++Index) { Moved = FMath::Max(Moved, FVector::Dist2D(Ranks[Index]->Place(), Stood[Index])); }
		}
		TestTrue(FString::Printf(TEXT("side %d: it gets there: %.0f"), Side, Flier->Place().X), FMath::Abs(Flier->Place().X - 840.0) < 60.0);
		TestTrue(FString::Printf(TEXT("side %d: in a straight line: %.1f cm off"), Side, Off), Off < 1.0);
		TestTrue(FString::Printf(TEXT("side %d: and moves nobody below, flying or hanging there: %.1f cm"), Side, Moved), Moved < 1.0);
		const FVector Hangs = Flier->Place();
		Go.Place = FVector(1500.f, 0.f, 0.f);
		Ranks[17]->Give(Go);
		Test.Run(3.f);
		TestTrue(FString::Printf(TEXT("side %d: nor is it moved by who walks below: %.1f cm"), Side, FVector::Dist2D(Hangs, Flier->Place())), FVector::Dist2D(Hangs, Flier->Place()) < 1.0);
	}
	return true;
}

WAR_TEST(FWarRanksFlightTest, "Battle.Ranks.Flight")
bool FWarRanksFlightTest::RunTest(const FString&)
{
	// Whether they fly straight at whom they are after, or wind round others as men on foot do (T719).
	FWarTestWorld Test;
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
	Nav->OnNavigationBoundsUpdated(Test.World->SpawnActor<AWarTestNavBounds>());
	Test.Run(0.1f);
	Test.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	UWarBench& Bench = *Test.World->GetSubsystem<UWarBench>();
	Bench.Open(TEXT("?Bench=1?Army1=dwarves_dwarf-berserker.10_ballista.10_dwarf-crossbow.20_dwarf-runner.20_dwarf-lord.20_runelord.20_griffon.20?Army2=orcs_goblin.10_orc.10_giant.10_gobshooter.10_ogre.20"), false);
	Test.Run(1.f);
	Bench.Order(0, EWarBenchOrder::Attack);
	TMap<const UWarUnit*, FVector> Were;
	FString Lives;
	int32 Ways = 0, Aside = 0, Waits = 0, Blows = 0, All = 0;
	for (float Time = 0.f; Time < 20.f; Time += 0.2f)
	{
		Test.Run(0.2f);
		const int32 Living = Algo::CountIf(Bench.Alive(1), [](const UWarUnit* Each) { return Each->Type == TEXT("griffon"); });
		Lives += FMath::IsNearlyZero(FMath::Fmod(Time + 0.1f, 2.f), 0.15f) ? FString::Printf(TEXT(" %d"), Living) : FString();
		for (const UWarUnit* Each : Bench.Alive(1))
		{
			if (Each->Type != TEXT("griffon")) { continue; }
			const UWarBody* Foe = Combat.Victim(*Each);
			const FVector* Was = Were.Find(Each);
			if (Foe && Was)
			{
				const FVector Went = Each->Place() - *Was, To = Foe->Place() - *Was;
				++All;
				if (Combat.InReach(*Each, *Foe)) { ++Blows; }
				else if (Went.Size2D() < 15.0) { ++Waits; }
				else { ++Ways; Aside += (Went.GetSafeNormal2D() | To.GetSafeNormal2D()) < 0.82; } // 35 degrees
			}
			Were.Add(Each, Each->Place());
		}
	}
	const float Off = 100.f * Aside / FMath::Max(Ways, 1), Wait = 100.f * Waits / FMath::Max(All, 1);
	UE_LOG(LogWar, Display, TEXT("MEETING flight: of %d looks %d in reach, %d waiting, %d on the way, %d of these aside; left %d and %d; Griffons each 2 s:%s"), All, Blows, Waits, Ways, Aside, Bench.Alive(1).Num(), Bench.Alive(2).Num(), *Lives);
	TestTrue(FString::Printf(TEXT("they fly straight at their enemy: %.0f %% of their way goes aside"), Off), Off < 10.f);
	TestTrue(FString::Printf(TEXT("and hardly wait: %.0f %%"), Wait), Wait < 15.f);
	return true;
}

WAR_TEST(FWarRanksChargeTest, "Battle.Ranks.Charge")
bool FWarRanksChargeTest::RunTest(const FString&)
{
	// The owner's fight, Humans against Dwarves: the Knights march with the Catapults and charge at their own speed (T721).
	FWarTestWorld Test;
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
	Nav->OnNavigationBoundsUpdated(Test.World->SpawnActor<AWarTestNavBounds>());
	Test.Run(0.1f);
	Test.Until([&] { return !Nav->IsNavigationBuildInProgress(); }, 60.f);
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	UWarBench& Bench = *Test.World->GetSubsystem<UWarBench>();
	Bench.Open(TEXT("?Bench=1?Army1=humans_knight.12_pikeman.20_mercenary.10_catapult.3?Army2=dwarves_dwarf-infantry.30_dwarf-crossbow.10_ballista.3"), false);
	Test.Run(1.f);
	Bench.Order(1, EWarBenchOrder::Attack);
	const FName Rider(TEXT("knight"));
	TMap<const UWarUnit*, FVector> Were;
	for (const UWarUnit* Each : Bench.Alive(1)) { Were.Add(Each, Each->Place()); }
	constexpr float Every = 0.5f;
	double March = 0.0, Charge = 0.0;
	int32 Marches = 0, Charges = 0;
	float Contact = 0.f, Time = 0.f;
	for (; Time < 60.f && !Bench.Alive(1).IsEmpty() && !Bench.Alive(2).IsEmpty(); Time += Every)
	{
		Test.Run(Every);
		for (const UWarUnit* Each : Bench.Alive(1))
		{
			if (Each->Type != Rider) { continue; }
			double Near = MAX_dbl;
			for (const UWarUnit* Foe : Bench.Alive(2)) { Near = FMath::Min(Near, FVector::Dist2D(Foe->Place(), Each->Place())); }
			const double Went = FVector::Dist2D(Were[Each], Each->Place()) / Every;
			Were[Each] = Each->Place();
			const UWarBody* Foe = Combat.Victim(*Each);
			if (Contact == 0.f && Foe && Combat.InReach(*Each, *Foe)) { Contact = Time; }
			if (Contact == 0.f && Went > 50.0)
			{
				if (Near > 3600.0) { March += Went; ++Marches; }
				else if (Near < 1800.0) { Charge += Went; ++Charges; }
			}
		}
	}
	March /= FMath::Max(Marches, 1);
	Charge /= FMath::Max(Charges, 1);
	UE_LOG(LogWar, Display, TEXT("MEETING charge: march %.0f cm/s (%d), charge %.0f cm/s (%d), contact %.1f s, over at %.1f s, left %d and %d"), March, Marches, Charge, Charges, Contact, Time, Bench.Alive(1).Num(), Bench.Alive(2).Num());
	TestTrue(FString::Printf(TEXT("they charge faster than they march: %.0f and %.0f cm/s"), Charge, March), Marches > 0 && Charges > 0 && Charge > 1.4 * March);
	return true;
}

#endif
