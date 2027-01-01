#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Tests/WarTestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A tower of side 1 in the middle, and those who go into it. */
	struct FTowerWorld : FWarTestWorld
	{
		UWarBuildings& Buildings = *World->GetSubsystem<UWarBuildings>();
		UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();
		UWarBuilding* Tower = Buildings.SpawnBuilding(TEXT("tower"), 1, FVector::ZeroVector, 0, true);
		int32 Come = 0;

		UWarUnit* Comes(FName Type)
		{
			const float Turn = 0.6f * Come++;
			return Unit(Type, 1, 500.f * FMath::Cos(Turn), 500.f * FMath::Sin(Turn));
		}
		void Click(const TArray<UWarUnit*>& Units) { Match->Click(1, Units, Tower, Tower->Place(), false); }
		/** Goes in, before the next is asked. */
		UWarUnit* Goes(FName Type)
		{
			UWarUnit* Made = Comes(Type);
			Click({Made});
			Until([&] { return Made->Inside() == Tower; }, 15.f);
			return Made;
		}
		FString Unload(const TArray<UWarUnit*>& Units = {}, int32 Side = 1)
		{
			FWarCommand Command;
			Command.Verb = TEXT("unload");
			Command.Subject = Tower;
			Command.Units = TArray<TObjectPtr<UWarBody>>(Units);
			return Match->Command(Side, Command);
		}
		FWarFighter Now() const { return Combat.Fighter(*Tower); }
	};
}

WAR_TEST(FWarGarrisonEnterTest, "Buildings.Garrison.Enter")
bool FWarGarrisonEnterTest::RunTest(const FString&)
{
	{
		FTowerWorld Test;
		TArray<UWarUnit*> Five;
		for (int32 Index = 0; Index < 5; ++Index) { Five.Add(Test.Comes(TEXT("dwarf-crossbow"))); }
		Test.Run(0.1f);
		const int32 Army = Test.Match->Side(1)->ArmyUsed;
		Test.Click(Five);
		Test.Run(15.f);
		const auto In = [&](const UWarUnit* Unit) { return Unit->Inside() == Test.Tower; };
		TestEqual(TEXT("four fit, the fifth stays outside"), Five.FilterByPredicate(In).Num(), 4);
		TestEqual(TEXT("they still count for the army"), Test.Match->Side(1)->ArmyUsed, Army);
		UWarUnit* Inside = *Five.FindByPredicate(In);
		const float Hits = Inside->Hits;
		Inside->Hurt(20.f, nullptr);
		TestEqual(TEXT("nobody hurts them there"), Inside->Hits, Hits);
		const FVector Was = Inside->Place();
		FWarOrder Move;
		Move.Place = FVector(3000.f, 0.f, 0.f);
		Test.Match->Order(1, {Inside}, Move, false);
		Test.Run(3.f);
		TestTrue(TEXT("nor do they hear an order"), In(Inside) && FVector::Dist2D(Was, Inside->Place()) < 1.f && !Inside->Now());
	}
	{
		FTowerWorld Test;
		// Infantry too, not only who shoots: so it is in WBC2.
		for (const TCHAR* Type : {TEXT("dwarf-infantry"), TEXT("runelord"), TEXT("dwarf-hero")})
		{
			TestTrue(FString(Type) + TEXT(" goes in"), Test.Goes(Type)->Inside() == Test.Tower);
		}
		for (const TCHAR* Type : {TEXT("griffon"), TEXT("ballista"), TEXT("dwarven-smith"), TEXT("knight"), TEXT("sheep")})
		{
			UWarUnit* Big = Test.Comes(Type);
			Test.Click({Big});
			Test.Run(4.f);
			TestTrue(FString(Type) + TEXT(" does not"), !Big->Inside());
		}
	}
	{
		FTowerWorld Test;
		UWarUnit* Enemy = Test.Unit(TEXT("dwarf-infantry"), 2, 500.f, 0.f);
		Test.Match->Click(2, {Enemy}, Test.Tower, Test.Tower->Place(), false);
		Test.Run(3.f);
		TestTrue(TEXT("an enemy attacks it"), !Enemy->Inside() && Enemy->Doing(EWarOrder::Attack));
		Test.Tower->Built = 0.5f;
		UWarUnit* Own = Test.Comes(TEXT("dwarf-crossbow"));
		Test.Click({Own});
		Test.Run(3.f);
		TestTrue(TEXT("nobody goes into a site"), !Own->Inside());
	}
	return true;
}

WAR_TEST(FWarGarrisonBonusTest, "Buildings.Garrison.Bonus")
bool FWarGarrisonBonusTest::RunTest(const FString&)
{
	const auto Check = [&](const FTowerWorld& Test, const TCHAR* What, int32 Speed, int32 Combat, int32 Damage, int32 Range)
	{
		const FWarFighter Now = Test.Now();
		TestTrue(FString::Printf(TEXT("%s: %g, %d, %d, %d"), What, Now.Speed, Now.Combat, Now.Damage, Now.Range), Now.Speed == Speed && Now.Combat == Combat && Now.Damage == Damage && Now.Range == Range);
	};
	{
		FTowerWorld Test;
		Check(Test, TEXT("empty"), 1, 13, 30, 12);
		Test.Goes(TEXT("dwarf-infantry"));
		Check(Test, TEXT("infantry: Speed 1, Combat 3"), 2, 16, 30, 12);
		Test.Goes(TEXT("dwarf-berserker"));
		Check(Test, TEXT("advanced: 2 and 6 more"), 4, 22, 30, 12);
		Test.Goes(TEXT("squire"));
		Check(Test, TEXT("a shooter: Damage 10, Range 1"), 4, 22, 40, 13);
		Test.Goes(TEXT("dwarf-crossbow"));
		Check(Test, TEXT("an advanced one: 20 and 1"), 4, 22, 60, 14);
	}
	{
		FTowerWorld Test;
		Test.Goes(TEXT("dwarf-hero"));
		Check(Test, TEXT("a hero: 2, 6, 20 and 2"), 3, 19, 50, 14);
		TestEqual(TEXT("at Speed 3 it shoots every 1.9 s"), WarRules::BlowSeconds(Test.Now()), 1.9f);
	}
	{
		// On the side of a computer each who fights by hand gives 1 Combat more (0x520520).
		FTowerWorld Test;
		Test.Match->Side(1)->bComputer = true;
		Test.Goes(TEXT("dwarf-infantry"));
		Check(Test, TEXT("infantry of a computer"), 2, 17, 30, 12);
		Test.Goes(TEXT("dwarf-berserker"));
		Check(Test, TEXT("and advanced"), 4, 24, 30, 12);
		Test.Goes(TEXT("dwarf-crossbow"));
		Check(Test, TEXT("but no shooter"), 4, 24, 50, 13);
	}
	return true;
}

WAR_TEST(FWarGarrisonTypeTest, "Buildings.Garrison.DamageType")
bool FWarGarrisonTypeTest::RunTest(const FString&)
{
	// Checked in WBC2: neither the first nor the most, but the highest Combat inside.
	FTowerWorld Test;
	const auto Type = [&] { return Test.Now().DamageType; };
	TestTrue(TEXT("empty: its own"), Type() == EWarDamage::Piercing);
	UWarUnit* Axe = Test.Goes(TEXT("dwarf-infantry"));
	TestTrue(TEXT("Infantry makes it slashing"), Type() == EWarDamage::Slashing);
	Test.Goes(TEXT("white-mage"));
	TestTrue(TEXT("a White Mage of Combat 10 makes it magic"), Type() == EWarDamage::Magic);
	UWarUnit* Red = Test.Goes(TEXT("red-mage"));
	TestTrue(TEXT("a Red Mage of 10 too changes nothing: the first stays"), Type() == EWarDamage::Magic);
	Red->MoreCombat = 1;
	TestTrue(TEXT("one who has learned more does"), Type() == EWarDamage::Fire);
	Axe->MoreCombat = 20;
	TestTrue(TEXT("also one who fights by hand"), Type() == EWarDamage::Slashing);

	const auto Thrown = [&]
	{
		UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
		Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 10.f);
		return Missiles.InTheAir().IsEmpty() ? NAME_None : Missiles.InTheAir()[0].Kind->Id;
	};
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 0.f, 1800.f);
	Foe->Hits = Foe->MaxHits = 100000.f;
	TestEqual(TEXT("the missile is that of the best shooter"), Thrown(), FName(TEXT("fire")));
	Test.Unload();
	return true;
}

WAR_TEST(FWarGarrisonLeaveTest, "Buildings.Garrison.Leave")
bool FWarGarrisonLeaveTest::RunTest(const FString&)
{
	FTowerWorld Test;
	TArray<UWarUnit*> Crew;
	for (int32 Index = 0; Index < 4; ++Index) { Crew.Add(Test.Goes(TEXT("dwarf-crossbow"))); }
	TestFalse(TEXT("the enemy cannot empty it"), Test.Unload({}, 2).IsEmpty());
	TestTrue(TEXT("one is let out"), Test.Unload({Crew[1]}).IsEmpty() && !Crew[1]->Inside() && Crew[0]->Inside() && Crew[2]->Inside() && Crew[3]->Inside());
	TestEqual(TEXT("and what he gave is gone"), Test.Now().Damage, 90);
	TestTrue(TEXT("he stands beside it"), Test.Tower->DistanceTo(Crew[1]->Place()) > 0.f && Test.Tower->DistanceTo(Crew[1]->Place()) < 400.f);
	TestTrue(TEXT("then all"), Test.Unload().IsEmpty() && !Crew.ContainsByPredicate([](const UWarUnit* Each) { return Each->Inside() != nullptr; }));
	TestEqual(TEXT("it is as it was"), Test.Now().Damage, 30);
	TestFalse(TEXT("nobody is left to let out"), Test.Unload().IsEmpty());
	const FVector Stands = Crew[0]->Place();
	Test.Run(3.f);
	TestTrue(TEXT("they wait where they came out"), FVector::Dist2D(Stands, Crew[0]->Place()) < 50.f);
	Test.Click({Crew[0]});
	TestTrue(TEXT("and may go in again"), Test.Until([&] { return Crew[0]->Inside() == Test.Tower; }, 10.f) >= 0.f);
	return true;
}

WAR_TEST(FWarGarrisonFallTest, "Buildings.Garrison.Fall")
bool FWarGarrisonFallTest::RunTest(const FString&)
{
	FTowerWorld Test;
	UWarUnit* Bow = Test.Goes(TEXT("dwarf-crossbow"));
	UWarUnit* Weak = Test.Goes(TEXT("dwarf-crossbow"));
	Bow->Hits = 40.f;
	Weak->Hits = 25.f;
	Test.Tower->Hurt(10000.f, nullptr);
	TestTrue(TEXT("out of the ruins with 30 less"), !Bow->Inside() && Bow->Hits == 10.f);
	TestTrue(TEXT("who had no more dies"), !Weak->Inside() && !Weak->IsAlive());
	return true;
}

WAR_TEST(FWarGarrisonHealTest, "Buildings.Garrison.Heal")
bool FWarGarrisonHealTest::RunTest(const FString&)
{
	FTowerWorld Test;
	UWarUnit* In = Test.Goes(TEXT("dwarf-infantry"));
	UWarUnit* Out = Test.Unit(TEXT("dwarf-infantry"), 1, 3000.f, 0.f);
	In->Hits = Out->Hits = 40.f;
	Test.Run(37.f);
	TestEqual(TEXT("1 hit every 18 s outside"), Out->Hits, 42.f);
	TestEqual(TEXT("every 9 s inside"), In->Hits, 44.f);
	return true;
}

#endif
