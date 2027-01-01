#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarRules.h"
#include "Game/Hero/WarHero.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

#if WITH_DEV_AUTOMATION_TESTS

// What the skills of a hero and the attributes of units do in a fight. Every number is from the tables of Battlecry II.exe (T723).

namespace
{
	struct FLedWorld : FWarTestWorld
	{
		UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();
		UWarWeather& Weather = *World->GetSubsystem<UWarWeather>();

		/** A hero with these skills; the others as on his sheet. */
		UWarUnit* Hero(FName Type, float X, float Y, TConstArrayView<TPair<EWarSkill, int32>> Skills, int32 Side = 1)
		{
			FWarHero Made;
			Made.Level = 2;
			for (const TPair<EWarSkill, int32>& Each : Skills)
			{
				Made.Extra[int32(Each.Key)] = Each.Value - FWarCatalog::Get().Unit(Type)->Skill(Each.Key);
			}
			return Match->SpawnUnit(Type, Side, FVector(X, Y, 0.f), 0.f, &Made);
		}
		int32 CombatOf(const UWarUnit* Unit) { return Combat.Fighter(*Unit).Combat; }
		float SpeedOf(const UWarUnit* Unit) { return Combat.Fighter(*Unit).Speed; }
		/** It stays where it is, whatever comes near. */
		UWarUnit* Post(FName Type, int32 Side, float X, float Y)
		{
			UWarUnit* Made = Unit(Type, Side, X, Y);
			Match->Teach(EWarOrder::Garrison, [](UWarUnit&, FWarOrder&, float) { return EWarStep::Going; });
			FWarOrder Wait;
			Wait.Kind = EWarOrder::Garrison;
			Made->Give(Wait);
			return Made;
		}
		/** Seconds from one recovered hit to the next; -1 when none comes in Most. */
		float SecondsForAHit(UWarUnit& Unit, float Most)
		{
			Unit.Hits = 10.f;
			Until([&] { return Unit.Hits > 10.f; }, Most);
			const float Had = Unit.Hits;
			return Had > 10.f ? Until([&] { return Unit.Hits > Had; }, Most) : -1.f;
		}
	};
}

WAR_TEST(FWarMoraleTableTest, "Combat.Morale.Table")
bool FWarMoraleTableTest::RunTest(const FString&)
{
	struct FRow { int32 Morale, Inside, Faster, Outside, FasterOutside; };
	for (const FRow& Row : {FRow{12, 3, 1, 0, 0}, FRow{13, 3, 1, 1, 0}, FRow{15, 3, 2, 2, 0}, FRow{17, 4, 3, 2, 1}, FRow{19, 5, 4, 3, 1}, FRow{22, 6, 5, 3, 2},
		FRow{23, 6, 5, 4, 2}, FRow{30, 9, 7, 5, 3}, FRow{39, 9, 7, 5, 3}, FRow{40, 10, 8, 5, 3}, FRow{50, 11, 9, 6, 4}, FRow{70, 13, 11, 7, 5}, FRow{90, 15, 13, 8, 6}})
	{
		FLedWorld Test;
		UWarUnit* Near = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f);  // Combat 5, Speed 4, and 1 Combat for the race of the hero
		UWarUnit* Far = Test.Unit(TEXT("dwarf-infantry"), 1, 6000.f, 0.f);
		UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 9000.f, 0.f);
		UWarUnit* Hero = Test.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Morale, Row.Morale}});
		const int32 His = Test.CombatOf(Hero);
		Test.Run(1.3f);
		TestTrue(FString::Printf(TEXT("Morale %d: inside %d and %g, outside %d and %g"), Row.Morale, Test.CombatOf(Near), Test.SpeedOf(Near), Test.CombatOf(Far), Test.SpeedOf(Far)),
			Test.CombatOf(Near) == 6 + Row.Inside && Test.SpeedOf(Near) == 4 + Row.Faster && Test.CombatOf(Far) == 6 + Row.Outside && Test.SpeedOf(Far) == 4 + Row.FasterOutside);
		TestTrue(TEXT("nothing for himself or the other side"), Test.CombatOf(Hero) == His && Test.CombatOf(Foe) == 5 && Test.SpeedOf(Foe) == 4);
		Hero->Hurt(100000.f, nullptr);
		Test.Run(0.3f);
		TestTrue(TEXT("and it dies with him"), Test.CombatOf(Near) == 5 && Test.SpeedOf(Near) == 4 && Test.CombatOf(Far) == 5 && Test.SpeedOf(Far) == 4);
	}
	return true;
}

WAR_TEST(FWarMoraleRadiusTest, "Combat.Morale.Radius")
bool FWarMoraleRadiusTest::RunTest(const FString&)
{
	// Morale 9: +2 Combat inside, nothing outside. From middle to middle, 19 cells at most.
	const auto Reaches = [](int32 Command, float Cells)
	{
		FLedWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, Cells * War::Cell, 0.f);
		Test.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Command, Command}});
		Test.Run(1.3f);
		return Test.CombatOf(Axe) == 8;
	};
	TestTrue(TEXT("Command 10: 9.8 cells"), Reaches(10, 9.8f));
	TestFalse(TEXT("not 10.2"), Reaches(10, 10.2f));
	TestTrue(TEXT("Command 30: 18.8 cells"), Reaches(30, 18.8f));
	TestFalse(TEXT("not 19.3"), Reaches(30, 19.3f));

	// Who leaves it keeps it for half of Command and 1 s more, from the first look that misses him.
	FLedWorld Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
	UWarUnit* Hero = Test.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Command, 10}});
	Test.Run(1.3f);
	TestEqual(TEXT("inside"), Test.CombatOf(Axe), 8);
	Axe->GetOwner()->SetActorLocation(Axe->GetOwner()->GetActorLocation() + FVector(5000.f, 0.f, 0.f));
	const float Kept = Test.Until([&] { return Test.CombatOf(Axe) == 6; }, 12.f);
	TestTrue(FString::Printf(TEXT("it lasts 6 to 7 s: %.1f"), Kept), Kept > 5.9f && Kept < 7.2f);
	TestTrue(TEXT("he lives"), Hero->IsAlive());
	return true;
}

WAR_TEST(FWarMoraleUndeadTest, "Combat.Morale.Undead")
bool FWarMoraleUndeadTest::RunTest(const FString&)
{
	FLedWorld Test;
	Test.Match->Side(1)->Race = TEXT("undead");
	UWarUnit* Bones = Test.Unit(TEXT("skeleton"), 1, 300.f, 0.f);
	UWarUnit* Far = Test.Unit(TEXT("skeleton"), 1, 6000.f, 0.f);
	const int32 Own = Test.CombatOf(Bones);
	const float Pace = Test.SpeedOf(Bones);
	Test.Hero(TEXT("undead-hero"), 0.f, 0.f, {{EWarSkill::Morale, 23}});
	Test.Run(1.3f);
	TestEqual(TEXT("half of 6, and 1 for the race"), Test.CombatOf(Bones), Own + 4);
	TestEqual(TEXT("half of 5 Speed"), Test.SpeedOf(Bones), Pace + 2.f);
	TestEqual(TEXT("half of 4 outside, and 1"), Test.CombatOf(Far), Own + 3);
	TestEqual(TEXT("half of 2 Speed"), Test.SpeedOf(Far), Pace + 1.f);
	return true;
}

WAR_TEST(FWarMoraleKnightLordsTest, "Combat.Morale.KnightLords")
bool FWarMoraleKnightLordsTest::RunTest(const FString&)
{
	FLedWorld Test;
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
	const UWarUnit* Hero = Test.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Morale, 9}});
	UWarUnit* Lord = Test.Unit(TEXT("knight-lord"), 1, 9000.f, 0.f);
	Test.Unit(TEXT("knight-lord"), 2, 9000.f, 9000.f);
	Test.Run(1.3f);
	TestEqual(TEXT("one of them: Morale 10, +2"), Test.CombatOf(Axe), 8);
	Test.Unit(TEXT("knight-lord"), 1, 9000.f, 1000.f);
	Test.Run(1.3f);
	TestEqual(TEXT("two: Morale 11, +3, wherever they are"), Test.CombatOf(Axe), 9);
	TestEqual(TEXT("as his panel says"), Test.World->GetSubsystem<UWarCombat>()->MoraleOf(*Hero), 11);
	Lord->Hurt(100000.f, nullptr);
	Test.Run(1.3f);
	TestEqual(TEXT("only those that live"), Test.CombatOf(Axe), 8);
	return true;
}

WAR_TEST(FWarMoraleDreadTest, "Combat.Morale.Dread")
bool FWarMoraleDreadTest::RunTest(const FString&)
{
	// Who is afraid has no more of it than those outside; in chaos nothing raises him, but a disease is made up for first.
	const auto Meet = [&](FName Beast, FName Effect, int32 Combat)
	{
		FLedWorld Test;
		Test.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Morale, 30}, {EWarSkill::Resistance, 9}});
		UWarUnit* Axe = Test.Post(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
		Axe->Hits = Axe->MaxHits = 100000.f;
		Test.Run(1.3f);
		TestEqual(TEXT("5, 9 of Morale and 1 of the race"), Test.CombatOf(Axe), 15);
		UWarUnit* Foe = Test.Post(Beast, 2, 300.f, 500.f);
		Foe->Hits = Foe->MaxHits = 100000.f;
		Test.Until([&] { return !Test.Combat.Dread(*Axe).IsNone(); }, 900.f);
		TestEqual(TEXT("the effect"), Test.Combat.Dread(*Axe), Effect);
		TestEqual(*(Effect.ToString() + TEXT(": its Combat")), Test.CombatOf(Axe), Combat);
	};
	Meet(TEXT("archon"), TEXT("awe"), 11);
	Meet(TEXT("daemon"), TEXT("chaos"), 5);
	return true;
}

WAR_TEST(FWarRecoveryTest, "Combat.Recovery")
bool FWarRecoveryTest::RunTest(const FString&)
{
	struct FRow { int32 Health; float Seconds; };
	for (const FRow& Row : {FRow{9, 11.f}, FRow{14, 6.f}, FRow{19, 3.3f}, FRow{30, 2.f}, FRow{40, 1.5f}, FRow{60, 1.f}})
	{
		FLedWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 6000.f, 0.f);
		Test.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Health, Row.Health}});
		Test.Run(1.3f);
		const float Took = Test.SecondsForAHit(*Axe, 25.f);
		TestTrue(FString::Printf(TEXT("Health %d: a hit in %.2f s, not %.2f"), Row.Health, Row.Seconds, Took), FMath::IsNearlyEqual(Took, Row.Seconds, 0.21f));
	}
	{
		FLedWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 6000.f, 0.f);
		UWarUnit* Troll = Test.Unit(TEXT("troll"), 1, 6000.f, 3000.f);
		const float Took = Test.SecondsForAHit(*Axe, 25.f), His = Test.SecondsForAHit(*Troll, 25.f);
		TestTrue(FString::Printf(TEXT("without a hero 18 s, not %.2f; a Troll 4.5, not %.2f"), Took, His), FMath::IsNearlyEqual(Took, 18.f, 0.21f) && FMath::IsNearlyEqual(His, 4.5f, 0.21f));
	}
	{
		FLedWorld Test;
		UWarUnit* Bones = Test.Unit(TEXT("skeleton"), 1, 6000.f, 0.f);
		UWarUnit* Hero = Test.Hero(TEXT("undead-hero"), 0.f, 0.f, {{EWarSkill::Health, 14}});
		Test.Weather.SetTime(EWarTime::Day);
		Hero->Hits = 10.f;
		TestEqual(TEXT("the Undead recover nothing by day"), Test.SecondsForAHit(*Bones, 25.f), -1.f);
		TestEqual(TEXT("nor does their hero"), Hero->Hits, 10.f);
		Test.Weather.SetTime(EWarTime::Night);
		const float Took = Test.SecondsForAHit(*Bones, 25.f);
		TestTrue(FString::Printf(TEXT("by night in half of 6 s, not %.2f"), Took), FMath::IsNearlyEqual(Took, 3.f, 0.21f));
		TestTrue(TEXT("he too"), Hero->Hits > 10.f);
	}
	return true;
}

WAR_TEST(FWarRaceBonusTest, "Combat.RaceBonus")
bool FWarRaceBonusTest::RunTest(const FString&)
{
	const auto Gains = [](FName Side, FName HeroType, FName Type)
	{
		FLedWorld Test;
		Test.Match->Side(1)->Race = Side;
		UWarUnit* Unit = Test.Unit(Type, 1, 6000.f, 0.f); // outside: only the race counts
		const int32 Own = Test.CombatOf(Unit);
		Test.Hero(HeroType, 0.f, 0.f, {});
		Test.Run(1.3f);
		return Test.CombatOf(Unit) - Own;
	};
	TestEqual(TEXT("an Ogre who serves Dwarves is led as a Dwarf"), Gains(TEXT("dwarves"), TEXT("dwarf-hero"), TEXT("ogre")), 1);
	TestEqual(TEXT("a dragon too"), Gains(TEXT("dwarves"), TEXT("dwarf-hero"), TEXT("dragon")), 1);
	TestEqual(TEXT("a Dwarf under a Human among Orcs as an Orc"), Gains(TEXT("orcs"), TEXT("human-hero"), TEXT("dwarf-infantry")), -1);
	TestEqual(TEXT("Dwarves under a Human"), Gains(TEXT("dwarves"), TEXT("human-hero"), TEXT("dwarf-infantry")), 1);
	TestEqual(TEXT("Humans under an Orc"), Gains(TEXT("humans"), TEXT("orc-hero"), TEXT("knight")), -1);
	TestEqual(TEXT("a Dark Dwarf with his own"), UWarCombat::RaceCombat(TEXT("dark-dwarves"), TEXT("dark-dwarves"), false), 1);
	TestEqual(TEXT("with High Elves"), UWarCombat::RaceCombat(TEXT("high-elves"), TEXT("dark-dwarves"), false), -1);
	TestEqual(TEXT("but with their engines"), UWarCombat::RaceCombat(TEXT("high-elves"), TEXT("dark-dwarves"), true), 1);
	TestEqual(TEXT("as with those of Humans"), UWarCombat::RaceCombat(TEXT("humans"), TEXT("dark-dwarves"), true), 1);
	TestEqual(TEXT("which another hero leads like the rest"), UWarCombat::RaceCombat(TEXT("humans"), TEXT("orcs"), true), -1);
	return true;
}

WAR_TEST(FWarOwnResistanceTest, "Combat.OwnResistance")
bool FWarOwnResistanceTest::RunTest(const FString&)
{
	FLedWorld Test;
	float X = 0.f;
	struct FRow { const TCHAR* Unit; float Resistance; };
	for (const FRow& Row : {FRow{TEXT("knight"), 20.f}, FRow{TEXT("knight-lord"), 24.f}, FRow{TEXT("white-mage"), 20.f}, FRow{TEXT("red-mage"), 18.f}, FRow{TEXT("black-mage"), 18.f},
		FRow{TEXT("runelord"), 12.f}, FRow{TEXT("peasant"), 6.f}, FRow{TEXT("dwarf-infantry"), 15.f}, FRow{TEXT("battering-ram"), 1.f}, FRow{TEXT("doom-knight"), 25.f}})
	{
		TestEqual(Row.Unit, Test.Combat.Resistance(*Test.Unit(Row.Unit, 1, X += 500.f, 3000.f)), Row.Resistance);
	}
	for (const TPair<FName, FWarUnitType>& Each : FWarCatalog::Get().Units)
	{
		const FWarTable* Table = FWarCatalog::Get().Table(TEXT("fear-effect"), TEXT("resistance"));
		TestTrue(*(Each.Key.ToString() + TEXT(" has its own")), Each.Value.Tags.Contains(TEXT("hero"))
			|| Table->Rows.ContainsByPredicate([&](const TArray<FString>& Row) { return FName(*Row[0]) == Each.Key; }));
	}
	TestEqual(TEXT("a hero has his skill, even before he leads"), Test.Combat.Resistance(*Test.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Resistance, 17}})), 17.f);

	// In chaos his hero's does not count.
	FLedWorld Chaos;
	Chaos.Hero(TEXT("dwarf-hero"), 0.f, 0.f, {{EWarSkill::Resistance, 17}});
	UWarUnit* Axe = Chaos.Post(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
	Axe->Hits = Axe->MaxHits = 100000.f;
	Chaos.Run(1.3f);
	TestEqual(TEXT("the hero's while he is himself"), Chaos.Combat.Resistance(*Axe), 17.f);
	UWarUnit* Foe = Chaos.Post(TEXT("daemon"), 2, 300.f, 500.f);
	Foe->Hits = Foe->MaxHits = 100000.f;
	Chaos.Until([&] { return !Chaos.Combat.Dread(*Axe).IsNone(); }, 900.f);
	TestTrue(TEXT("in chaos his own"), Chaos.Combat.Dread(*Axe) == TEXT("chaos") && Chaos.Combat.Resistance(*Axe) == 15.f);
	return true;
}

WAR_TEST(FWarGolemsTest, "Combat.Golems")
bool FWarGolemsTest::RunTest(const FString&)
{
	FLedWorld Test;
	UWarUnit* Golem = Test.Post(TEXT("stone-golem"), 1, 300.f, 0.f);
	UWarUnit* Axe = Test.Post(TEXT("dwarf-infantry"), 1, -300.f, 0.f);
	UWarUnit* Foe = Test.Post(TEXT("archon"), 2, 0.f, 500.f);
	for (UWarUnit* Each : {Golem, Axe, Foe}) { Each->Hits = Each->MaxHits = 100000.f; }
	bool bFelt = false;
	Test.Until([&] { bFelt |= !Test.Combat.Dread(*Golem).IsNone(); return false; }, 100.f);
	TestFalse(TEXT("a golem is a machine and feels nothing"), bFelt);
	return true;
}

WAR_TEST(FWarArmorStepsTest, "Combat.Rules.Armor")
bool FWarArmorStepsTest::RunTest(const FString&)
{
	const int32 Passes[] = {150, 120, 100, 80, 60, 50, 40, 30, 20, 0};
	for (int32 Armor = 0; Armor < 10; ++Armor)
	{
		TestEqual(*FString::Printf(TEXT("of 100 through armor %d"), Armor), WarRules::Through(100, Armor), Passes[Armor]);
		TestEqual(*FString::Printf(TEXT("of 1 through armor %d"), Armor), WarRules::Through(1, Armor), Armor < 9 ? 1 : 0);
	}
	return true;
}

WAR_TEST(FWarSkillTablesTest, "Combat.SkillTables")
bool FWarSkillTablesTest::RunTest(const FString&)
{
	const FWarCatalog& Values = FWarCatalog::Get();
	const FWarTable* Training = Values.Table(TEXT("training"), TEXT("training"));
	struct FRow { int32 Skill, Hero, Points, Unit; };
	for (const FRow& Row : {FRow{30, 80, 3, 35}, FRow{40, 100, 3, 45}, FRow{42, 102, 4, 47}, FRow{46, 106, 4, 51}, FRow{60, 120, 4, 65}, FRow{79, 139, 5, 84}, FRow{90, 150, 5, 95}, FRow{98, 158, 6, 103}, FRow{99, 159, 7, 104}})
	{
		TestTrue(*FString::Printf(TEXT("Training %d"), Row.Skill), Training->At(double(Row.Skill), 1) == Row.Hero && Training->At(double(Row.Skill), 2) == Row.Points && Training->At(double(Row.Skill), 3) == Row.Unit);
	}
	const FWarTable* Convert = Values.Table(TEXT("conversion"), TEXT("time-to-convert"));
	const int32 Seconds[][2] = {{30, 12}, {39, 12}, {40, 11}, {50, 10}, {60, 9}, {70, 8}, {80, 7}, {89, 7}, {90, 6}, {99, 6}};
	for (const auto& Row : Seconds) { TestEqual(*FString::Printf(TEXT("Conversion %d"), Row[0]), Convert->At(double(Row[0])), double(Row[1])); }
	const FWarTable* Command = Values.Table(TEXT("morale-aura"), TEXT("command"));
	TestTrue(TEXT("Command 31 and 60"), Command->At(31.0, 1) == 21 && Command->At(31.0, 3) == 16 && Command->At(60.0, 1) == 50 && Command->At(60.0, 3) == 31);
	return true;
}

#endif
