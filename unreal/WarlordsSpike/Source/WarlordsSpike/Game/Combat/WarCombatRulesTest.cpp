#include "Game/Combat/WarRules.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	FWarFighter Unit(const TCHAR* Id) { return WarRules::OnPaper(*FWarCatalog::Get().Unit(Id)); }
	FWarFighter Building(const TCHAR* Id) { return WarRules::OnPaper(*FWarCatalog::Get().Building(Id), true); }
}

// Expected numbers: content/mechanics-map/combat.json.
WAR_TEST(FWarRulesMeleeTest, "Combat.Rules.Melee")
bool FWarRulesMeleeTest::RunTest(const FString&)
{
	TestEqual(TEXT("armor 0 lets 150% through"), WarRules::Through(10, 0), 15);
	TestEqual(TEXT("armor 2 lets all through"), WarRules::Through(10, 2), 10);
	TestEqual(TEXT("armor 8 lets 20% through"), WarRules::Through(10, 8), 2);
	TestEqual(TEXT("at least 1"), WarRules::Through(1, 8), 1);
	TestEqual(TEXT("9 is immune"), WarRules::Through(100, 9), 0);
	TestEqual(TEXT("Combat above 30 counts half"), WarRules::MeleeCombat(36, false), 33);
	TestEqual(TEXT("above 40 a quarter"), WarRules::MeleeCombat(44, false), 36);
	TestEqual(TEXT("a shooter fights with a quarter"), WarRules::MeleeCombat(20, true), 5);

	FWarFighter Infantry = Unit(TEXT("dwarf-infantry"));
	const auto Is = [&](const FWarFighter& By, const FWarFighter& Against, int32 Roll, EWarBlow Expected)
	{
		TestTrue(FString::Printf(TEXT("a roll of %d"), Roll), WarRules::Blow(By, Against, Roll) == Expected);
	};
	Is(Infantry, Infantry, 2, EWarBlow::Death);
	Is(Infantry, Infantry, 5, EWarBlow::Critical);
	Is(Infantry, Infantry, 25, EWarBlow::Good);
	Is(Infantry, Infantry, 50, EWarBlow::Marginal);
	Is(Infantry, Infantry, 51, EWarBlow::Miss);
	FWarFighter Master = Infantry;
	Master.Combat = 30; // 25 better counts as 20
	Is(Master, Infantry, 80, EWarBlow::Good);
	Is(Infantry, Master, 31, EWarBlow::Miss);

	TestEqual(TEXT("a death blow does four times"), WarRules::BlowDamage(Infantry, Infantry, EWarBlow::Death), 40);
	TestEqual(TEXT("a marginal hit half"), WarRules::BlowDamage(Infantry, Infantry, EWarBlow::Marginal), 5);
	TestEqual(TEXT("a miss still 1"), WarRules::BlowDamage(Infantry, Infantry, EWarBlow::Miss), 1);
	TestEqual(TEXT("three times to an elf in armor 2"), WarRules::BlowDamage(Infantry, Unit(TEXT("dark-infantry")), EWarBlow::Good), 30);
	TestEqual(TEXT("the Ram does 80 x 4 at 80% to the Citadel"), WarRules::BlowDamage(Unit(TEXT("battering-ram")), Building(TEXT("citadel")), EWarBlow::Good), 256);
	return true;
}

WAR_TEST(FWarRulesMissileTest, "Combat.Rules.Missile")
bool FWarRulesMissileTest::RunTest(const FString&)
{
	const FWarFighter Bow = Unit(TEXT("dwarf-crossbow")), Infantry = Unit(TEXT("dwarf-infantry")), Lord = Unit(TEXT("dwarf-lord"));
	FWarFighter Archer = Bow, Still = Infantry, Fast = Infantry;
	Archer.Combat = 10;
	Still.Speed = 0.f;
	Fast.Speed = 6.f;
	TestTrue(TEXT("the bolt of a Ballista leaves on frame 32 of 51, as its clip shows it"), FMath::IsNearlyEqual(Unit(TEXT("ballista")).Arms->Contact, 31.f / 50.f, 0.001f));
	TestTrue(TEXT("the stone of a Catapult leaves on frame 21 of 51"), FMath::IsNearlyEqual(Unit(TEXT("catapult")).Arms->Contact, 20.f / 50.f, 0.001f));
	TestTrue(TEXT("from its sling, high over the machine"), Unit(TEXT("catapult")).Arms->Leaves.Equals(FVector2f(75.f, 530.f)));
	TestTrue(TEXT("the fire of a Dragon leaves on frame 18 of 44"), FMath::IsNearlyEqual(Unit(TEXT("dragon")).Arms->Contact, 17.f / 43.f, 0.001f));
	TestTrue(TEXT("from the corner of its mouth, where verify.py of its clips finds it"), Unit(TEXT("dragon")).Arms->Leaves.Equals(FVector2f(102.f, 267.f)));
	TestTrue(TEXT("it breathes, it does not throw a ball"), Unit(TEXT("dragon")).Arms->Missile->Id == TEXT("breath"));
	TestEqual(TEXT("over at most 8 around the one it hits"), Unit(TEXT("dragon")).Arms->Missile->Around, 8);
	TestEqual(TEXT("a RuneLord still throws a ball for one"), Unit(TEXT("runelord")).Arms->Missile->Around, 0);
	TestTrue(TEXT("and it reaches who flies"), Unit(TEXT("dragon")).Arms->bAir);
	TestTrue(TEXT("a bolt from the height of its bow, as told by the body"), Unit(TEXT("ballista")).Arms->Leaves.IsZero());
	TestTrue(TEXT("the log of a Battering Ram lands on frame 30 of 51"), FMath::IsNearlyEqual(Unit(TEXT("battering-ram")).Arms->Contact, 29.f / 50.f, 0.001f));
	TestTrue(TEXT("the second paw of a Griffon lands on frame 17 of 32"), FMath::IsNearlyEqual(Unit(TEXT("griffon")).Arms->Contact, 16.f / 31.f, 0.001f));
	TestTrue(TEXT("the ball of fire of a Firebat hits on frame 15 of 34"), FMath::IsNearlyEqual(Unit(TEXT("firebat")).Arms->Contact, 14.f / 33.f, 0.001f));
	TestTrue(TEXT("a blow from beside its enemy, no missile of the match"), !Unit(TEXT("firebat")).Arms->Missile);
	TestTrue(TEXT("the bite of a Giant Bat lands on frame 15 of 34"), FMath::IsNearlyEqual(Unit(TEXT("giant-bat")).Arms->Contact, 14.f / 33.f, 0.001f));
	TestTrue(TEXT("it bites, no missile"), !Unit(TEXT("giant-bat")).Arms->Missile);
	TestTrue(TEXT("the feet of a Harpy land on frame 16 of 34"), FMath::IsNearlyEqual(Unit(TEXT("harpy")).Arms->Contact, 15.f / 33.f, 0.001f));
	TestTrue(TEXT("she strikes with her claws, no missile"), !Unit(TEXT("harpy")).Arms->Missile);
	TestTrue(TEXT("the hammer of the Dwarf Hero lands on frame 24 of 43"), FMath::IsNearlyEqual(Unit(TEXT("dwarf-hero")).Arms->Contact, 23.f / 42.f, 0.001f));
	TestTrue(TEXT("the magic of a Titan leaves on frame 13 of 26"), FMath::IsNearlyEqual(Unit(TEXT("titan-dwarf")).Arms->Contact, 12.f / 25.f, 0.001f));
	TestTrue(TEXT("from the hammer of the king, over his bearers"), Unit(TEXT("titan-dwarf")).Arms->Leaves.Equals(FVector2f(63.f, 294.f)));
	TestTrue(TEXT("a missile of lightning"), Unit(TEXT("titan-dwarf")).Arms->Missile && Unit(TEXT("titan-dwarf")).Arms->Missile->Id == TEXT("lightning"));
	TestTrue(TEXT("the whip of a Daemon lands on frame 28 of 56"), FMath::IsNearlyEqual(Unit(TEXT("daemon")).Arms->Contact, 27.f / 55.f, 0.001f));
	TestTrue(TEXT("the ball of a Minotaur lands on frame 20 of 44"), FMath::IsNearlyEqual(Unit(TEXT("minotaur")).Arms->Contact, 19.f / 43.f, 0.001f));
	TestTrue(TEXT("the hammer of a Peasant lands on frame 16 of 35"), FMath::IsNearlyEqual(Unit(TEXT("peasant")).Arms->Contact, 15.f / 34.f, 0.001f));
	TestTrue(TEXT("the blade of a Berserker hits on frame 22 of 44"), FMath::IsNearlyEqual(Unit(TEXT("dwarf-berserker")).Arms->Contact, 21.f / 43.f, 0.001f));
	TestEqual(TEXT("Combat 10 hits 60%"), WarRules::ShotChance(Archer, Still, false), 60);
	TestEqual(TEXT("a sixth of the target's Speed off"), WarRules::ShotChance(Archer, Fast, false), 55);
	TestEqual(TEXT("half the Combat next to it"), WarRules::ShotChance(Archer, Still, true), 35);
	Archer.HitLoss = 20.f;
	TestEqual(TEXT("fear takes 20 points"), WarRules::ShotChance(Archer, Still, false), 40);

	TestEqual(TEXT("a bolt of 15 at armor 2"), WarRules::ShotDamage(Bow, Infantry), 15);
	TestEqual(TEXT("one eighth on a Dwarf Lord, at least 1"), WarRules::ShotDamage(Bow, Lord), 1);
	TestEqual(TEXT("and on a building"), WarRules::ShotDamage(Bow, Building(TEXT("citadel"))), 1);
	TestEqual(TEXT("a stone hurts a building in full: 60 at 80%"), WarRules::ShotDamage(Unit(TEXT("catapult")), Building(TEXT("citadel"))), 48);
	TestEqual(TEXT("but not a Dwarf Lord: 48 / 8"), WarRules::ShotDamage(Unit(TEXT("catapult")), Lord), 6);
	TestEqual(TEXT("nor does fire spare him: 30 at 80%"), WarRules::ShotDamage(Unit(TEXT("runelord")), Lord), 24);
	return true;
}

WAR_TEST(FWarRulesHeightTest, "Combat.Rules.Height")
bool FWarRulesHeightTest::RunTest(const FString&)
{
	// T248, 8. A cell of a shot is 140 cm (T724); a unit strikes at its range and one cell more.
	const FWarFighter Bow = Unit(TEXT("dwarf-crossbow")), Infantry = Unit(TEXT("dwarf-infantry"));
	FWarFighter High = Bow, Low = Infantry, Mound = Bow;
	High.Height = 300.f;
	Mound.Height = 250.f;
	TestEqual(TEXT("level: 11 cells"), WarRules::Reach(Bow, Infantry), 1540.f);
	TestEqual(TEXT("from above: 12"), WarRules::Reach(High, Infantry), 1680.f);
	TestEqual(TEXT("+20% damage"), WarRules::ShotDamage(High, Infantry), 18);
	Low.Height = 300.f;
	TestEqual(TEXT("from below: 10"), WarRules::Reach(Bow, Low), 1400.f);
	TestEqual(TEXT("-10% damage: 13.5"), WarRules::ShotDamage(Bow, Low), 13);
	TestEqual(TEXT("less than a level is level"), WarRules::ShotDamage(Mound, Infantry), 15);

	FWarFighter Catapult = Unit(TEXT("catapult")), Mage = Unit(TEXT("runelord"));
	Catapult.Height = Mage.Height = 300.f;
	TestEqual(TEXT("a stone flies farther: 14 + 1 + 1"), WarRules::Reach(Catapult, Infantry), 2240.f);
	TestEqual(TEXT("but hurts the same"), WarRules::ShotDamage(Catapult, Infantry), 60);
	TestEqual(TEXT("fire does neither"), WarRules::Reach(Mage, Infantry), 1260.f);
	TestEqual(TEXT("fire: 30"), WarRules::ShotDamage(Mage, Infantry), 30);
	TestEqual(TEXT("a tower counts from its middle, 12 cells: as far from its wall as a Crossbow"), WarRules::Reach(Building(TEXT("tower")), Infantry), 1680.f);
	TestEqual(TEXT("a Ballista: 15 cells"), WarRules::Reach(Unit(TEXT("ballista")), Infantry), 2100.f);
	TestEqual(TEXT("a Dragon: 3, as in WBC2"), WarRules::Reach(Unit(TEXT("dragon")), Infantry), 420.f);
	TestEqual(TEXT("an axe still 80 cm"), WarRules::Reach(Infantry, Infantry), 80.f);
	TestEqual(TEXT("a tower shoots from above"), WarRules::ShotDamage(Building(TEXT("tower")), Infantry), 36);

	TestEqual(TEXT("a Catapult needs 6 cells"), WarRules::LeastReach(Catapult), 840.f);
	Catapult.Range = 18;
	TestEqual(TEXT("and 8 from range 15"), WarRules::LeastReach(Catapult), 1120.f);
	TestEqual(TEXT("others need none"), WarRules::LeastReach(Bow), 0.f);
	TestEqual(TEXT("nor does a Gobshooter: only ASCA and ADNX in WBC2"), WarRules::LeastReach(Unit(TEXT("gobshooter"))), 0.f);
	const FWarFighter Griffon = Unit(TEXT("griffon"));
	TestTrue(TEXT("axes do not reach fliers"), !WarRules::CanStrike(Infantry, Griffon));
	TestTrue(TEXT("nor do stones"), !WarRules::CanStrike(Unit(TEXT("catapult")), Griffon));
	TestTrue(TEXT("bolts and fliers do"), WarRules::CanStrike(Bow, Griffon) && WarRules::CanStrike(Griffon, Griffon));
	return true;
}

WAR_TEST(FWarRulesRateTest, "Combat.Rules.Rate")
bool FWarRulesRateTest::RunTest(const FString&)
{
	const FWarFighter Infantry = Unit(TEXT("dwarf-infantry"));
	TestEqual(TEXT("Speed 4 strikes every 1.9 s"), WarRules::BlowSeconds(Infantry), 1.9f);
	TestEqual(TEXT("Speed 10 every 1.1 s"), WarRules::ClipSeconds(10.f), 1.1f);
	TestEqual(TEXT("a Crossbow at Speed 4 every 2.7 s"), WarRules::BlowSeconds(Unit(TEXT("dwarf-crossbow"))), 2.7f);
	// Even Combat: 2% x 40, 3% x 20, 20% x 10, 25% x 5, 50% x 1 = 5.15 a blow.
	TestTrue(TEXT("what Infantry does to its like in a second"), FMath::IsNearlyEqual(WarRules::DamagePerSecond(Infantry, Infantry), 5.15f / 1.9f, 0.001f));
	// Combat 3 less 4/6: 25% of 15 every 2.7 s.
	TestTrue(TEXT("a Crossbow"), FMath::IsNearlyEqual(WarRules::DamagePerSecond(Unit(TEXT("dwarf-crossbow")), Infantry), 0.25f * 15.f / 2.7f, 0.001f));
	TestEqual(TEXT("nothing to a flier"), WarRules::DamagePerSecond(Infantry, Unit(TEXT("griffon"))), 0.f);
	return true;
}

WAR_TEST(FWarRulesBuildingTest, "Combat.Rules.Building")
bool FWarRulesBuildingTest::RunTest(const FString&)
{
	// Buildings have tables of their own in WBC2: 0x620ec8 for the time between two shots, 0x620eec for the chance (T724).
	FWarFighter Tower = Building(TEXT("tower")), Still = Unit(TEXT("dwarf-infantry"));
	Still.Speed = 0.f;
	TestEqual(TEXT("an empty tower shoots every 3 s"), WarRules::BlowSeconds(Tower), 3.f);
	for (const TPair<float, float>& Each : TArray<TPair<float, float>>{{0.f, 6.f}, {2.f, 2.4f}, {4.f, 1.6f}, {7.f, 1.f}, {12.f, 0.5f}, {16.f, 0.3f}, {20.f, 0.3f}})
	{
		Tower.Speed = Each.Key;
		TestEqual(FString::Printf(TEXT("seconds at Speed %.0f"), Each.Key), WarRules::BlowSeconds(Tower), Each.Value);
	}
	TestEqual(TEXT("Combat 13 hits 78%"), WarRules::ShotChance(Tower, Still, false), 78);
	TestEqual(TEXT("half of it, 6, next to it"), WarRules::ShotChance(Tower, Still, true), 45);
	for (const TPair<int32, int32>& Each : TArray<TPair<int32, int32>>{{-2, 10}, {0, 10}, {1, 20}, {10, 65}, {19, 94}, {24, 99}, {40, 99}})
	{
		Tower.Combat = Each.Key;
		TestEqual(FString::Printf(TEXT("percent at Combat %d"), Each.Key), WarRules::ShotChance(Tower, Still, false), Each.Value);
	}

	// Neither its Speed nor standing next to it makes a building harder to hit (0x51a670 asks it of units only).
	FWarFighter Archer = Unit(TEXT("dwarf-crossbow")), Target = Building(TEXT("tower"));
	Archer.Combat = 10;
	Target.Speed = 12.f;
	TestEqual(TEXT("Combat 10 at a building: 60%"), WarRules::ShotChance(Archer, Target, false), 60);
	TestEqual(TEXT("also right before its wall"), WarRules::ShotChance(Archer, Target, true), 60);
	return true;
}

#endif
