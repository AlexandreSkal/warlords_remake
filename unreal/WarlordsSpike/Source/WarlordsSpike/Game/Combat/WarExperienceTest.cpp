#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	struct FSchool : FWarTestWorld
	{
		UWarExperience& School = *World->GetSubsystem<UWarExperience>();
		UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();
		UWarBuildings& Buildings = *World->GetSubsystem<UWarBuildings>();
	};
}

WAR_TEST(FWarExperienceLevelsTest, "Combat.Levels")
bool FWarExperienceLevelsTest::RunTest(const FString&)
{
	FSchool Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	Axe->Hurt(20.f, nullptr);
	Test.School.Give(*Axe, 4);
	TestTrue(TEXT("4 points are no level"), Axe->Level == 1 && Axe->Experience == 4 && Test.School.Next(*Axe) == 5);

	struct FRow { int32 Points, Level, Combat, Speed, Hits, Resistance; };
	// Combat 5, Speed 4, 80 hits and Resistance 15 through the tables of WBC2.
	for (const FRow& Row : {FRow{5, 2, 7, 5, 90, 16}, {10, 3, 9, 6, 100, 17}, {20, 4, 10, 7, 110, 18}, {40, 5, 11, 8, 120, 20}, {80, 6, 13, 10, 140, 22}, {160, 7, 15, 12, 150, 24}, {320, 8, 17, 14, 200, 28}})
	{
		Test.School.Give(*Axe, Row.Points - Axe->Experience);
		const FWarFighter Now = Test.Combat.Fighter(*Axe);
		TestTrue(FString::Printf(TEXT("level %d: %d Combat %d Speed %g hits %g Resistance %g"), Row.Level, Axe->Level, Now.Combat, Now.Speed, Axe->MaxHits, Test.Combat.Resistance(*Axe)),
			Axe->Level == Row.Level && Now.Combat == Row.Combat && Now.Speed == Row.Speed && Axe->MaxHits == Row.Hits && Test.Combat.Resistance(*Axe) == Row.Resistance);
		TestEqual(TEXT("the new hits are there at once, the lost stay lost"), Axe->Hits, Axe->MaxHits - 20.f);
		TestEqual(TEXT("damage never grows"), Now.Damage, 10);
	}
	TestEqual(TEXT("there is no ninth"), Test.School.Next(*Axe), 0);
	Test.School.Give(*Axe, 1000);
	TestEqual(TEXT("nor with more points"), Axe->Level, 8);
	Test.Run(0.2f);
	TestEqual(TEXT("he walks as fast as that"), Axe->Speed(), WarPace(14.f));

	UWarUnit* Lord = Test.Unit(TEXT("dwarf-lord"), 1, 500.f, 0.f);
	Test.School.Give(*Lord, 35);
	TestTrue(TEXT("many points are many levels"), Lord->Level == 4 && Lord->MaxHits == 310.f);
	for (const FName Type : {FName(TEXT("dwarf-hero")), FName(TEXT("titan-dwarf"))})
	{
		UWarUnit* Great = Test.Unit(Type, 2, 5000.f, 0.f);
		const float Hits = Great->MaxHits;
		Test.School.Give(*Great, 100);
		TestTrue(TEXT("a hero or a titan does not learn"), Great->Level == 1 && Great->Experience == 0 && Great->MaxHits == Hits);
	}
	return true;
}

WAR_TEST(FWarExperienceKillsTest, "Combat.Experience")
bool FWarExperienceKillsTest::RunTest(const FString&)
{
	FSchool Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	const auto Kill = [&](UWarBody* Foe, UWarBody* By)
	{
		const int32 Was = Axe->Experience;
		Foe->Hurt(1000000.f, By);
		return Axe->Experience - Was;
	};
	TestEqual(TEXT("1 for a unit"), Kill(Test.Unit(TEXT("dwarf-lord"), 2, 9000.f, 0.f), Axe), 1);
	TestEqual(TEXT("5 for a hero"), Kill(Test.Unit(TEXT("dwarf-hero"), 2, 9000.f, 500.f), Axe), 5);
	TestEqual(TEXT("3 for a building"), Kill(Test.Buildings.SpawnBuilding(TEXT("armory"), 2, FVector(9000.f, 3000.f, 0.f), 0, true), Axe), 3);
	TestEqual(TEXT("4 for one that shoots"), Kill(Test.Buildings.SpawnBuilding(TEXT("tower"), 2, FVector(9000.f, 6000.f, 0.f), 0, true), Axe), 4);
	TestEqual(TEXT("nothing for its own"), Kill(Test.Unit(TEXT("dwarf-runner"), 1, 9000.f, 0.f), Axe), 0);
	TestEqual(TEXT("nothing for what another did"), Kill(Test.Unit(TEXT("dwarf-runner"), 2, 9000.f, 0.f), nullptr), 0);
	TestTrue(TEXT("13 points: level 3"), Axe->Experience == 13 && Axe->Level == 3);
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-runner"), 2, 9000.f, 0.f);
	Axe->Hurt(100000.f, nullptr);
	TestEqual(TEXT("the dead learn nothing"), Kill(Foe, Axe), 0);
	return true;
}

WAR_TEST(FWarTrainingTest, "Combat.Training")
bool FWarTrainingTest::RunTest(const FString&)
{
	FSchool Test;
	Test.Match->Side(1)->Stock = {1000, 1000, 1000, 1000};
	Test.Buildings.SpawnBuilding(TEXT("citadel"), 1, FVector(0.f, 0.f, 0.f), 0, true);
	UWarBuilding* Armory = Test.Buildings.SpawnBuilding(TEXT("armory"), 1, FVector(4000.f, 0.f, 0.f), 0, true);
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 3000.f);
	UWarUnit* Old = Test.Unit(TEXT("dwarf-infantry"), 1, 500.f, 3000.f);
	const auto Train = [&]
	{
		UWarUnit* Made = nullptr;
		const FDelegateHandle Heard = Test.Match->OnAdded.AddLambda([&](UWarBody& Body) { Made = Cast<UWarUnit>(&Body); });
		FWarWork Work;
		Work.What = TEXT("dwarf-runner");
		Work.Seconds = 1.f;
		Work.Done = 0.5f;
		Armory->Queue = {Work};
		Test.Until([&] { return Made != nullptr; }, 5.f);
		Test.Match->OnAdded.Remove(Heard);
		return Made;
	};
	const UWarUnit* First = Train();
	TestTrue(TEXT("Training 11: 3 points"), First && First->Experience == 3 && First->Level == 1);
	TestEqual(TEXT("those that exist gain nothing"), Old->Experience, 0);
	TestEqual(TEXT("nor the other side"), Test.School.Start(2), 0);
	Test.Unit(TEXT("human-hero"), 2, 9000.f, 3000.f);
	TestEqual(TEXT("Training 10: 2 points"), Test.School.Start(2), 2);
	Hero->Hurt(100000.f, nullptr);
	const UWarUnit* Second = Train();
	TestTrue(TEXT("without him none"), Second && Second->Experience == 0);
	return true;
}

WAR_TEST(FWarResistanceTest, "Combat.Resistance")
bool FWarResistanceTest::RunTest(const FString&)
{
	FSchool Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* Pike = Test.Unit(TEXT("pikeman"), 1, 500.f, 0.f); // no row in the table: 10
	TestTrue(TEXT("their own"), Test.Combat.Resistance(*Axe) == 15.f && Test.Combat.Resistance(*Pike) == 10.f);
	UWarUnit* Hero = Test.Unit(TEXT("undead-hero"), 1, 1000.f, 0.f); // Resistance 12
	Test.Run(1.1f);
	TestTrue(TEXT("the hero's where it is better"), Test.Combat.Resistance(*Axe) == 15.f && Test.Combat.Resistance(*Pike) == 12.f);
	UWarUnit* Foe = Test.Unit(TEXT("pikeman"), 2, 9000.f, 0.f);
	TestEqual(TEXT("not for the other side"), Test.Combat.Resistance(*Foe), 10.f);
	Hero->Hurt(100000.f, nullptr);
	TestEqual(TEXT("and only while he lives"), Test.Combat.Resistance(*Pike), 10.f);
	return true;
}

#endif
