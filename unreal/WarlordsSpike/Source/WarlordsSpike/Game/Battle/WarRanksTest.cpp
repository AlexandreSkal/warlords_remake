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
	TestTrue(FString::Printf(TEXT("few are stuck: %.0f %%"), 100.f * Seen.Stuck), Seen.Stuck < 0.15f);
	return true;
}

WAR_TEST(FWarRanksDeepTest, "Battle.Ranks.Deep")
bool FWarRanksDeepTest::RunTest(const FString&)
{
	const FMeeting Seen = Meet(TEXT("deep"), {{Axe, 40}}, 5, {{Orc, 40}}, 10);
	TestTrue(FString::Printf(TEXT("few are stuck: %.0f %%"), 100.f * Seen.Stuck), Seen.Stuck < 0.15f);
	return true;
}

WAR_TEST(FWarRanksMixedTest, "Battle.Ranks.Mixed")
bool FWarRanksMixedTest::RunTest(const FString&)
{
	const FMeeting Seen = Meet(TEXT("mixed"), {{Axe, 20}, {Ballista, 3}, {Lord, 6}}, 10, {{Ogre, 10}, {Goblin, 20}}, 10);
	TestTrue(FString::Printf(TEXT("few are stuck: %.0f %%"), 100.f * Seen.Stuck), Seen.Stuck < 0.15f);
	return true;
}

#endif
