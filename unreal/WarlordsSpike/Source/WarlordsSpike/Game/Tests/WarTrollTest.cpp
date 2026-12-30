#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarBoulders.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The boulder of the Troll leaves his hand on the frame his clip shows it, 23 of 56, from where the hand is then (T679). */
WAR_TEST(FWarTrollBlowTest, "Troll.Blow")
bool FWarTrollBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("troll"), 1, 0.f, 0.f));
	TestTrue(TEXT("throws with his clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 22.f / 55.f, 0.001f));
	TestTrue(TEXT("what he throws is a rock"), Now.Arms->Missile && Now.Arms->Missile->Id == TEXT("rock"));
	TestTrue(TEXT("from his hand, stretched out before him"), Now.Arms->Leaves.Equals(FVector2f(204.f, 194.f)));
	return true;
}

/** What flies is his boulder: it falls where it strikes, lies there and sinks. The tower of the Orcs keeps its own stone. */
WAR_TEST(FWarTrollBoulderTest, "Troll.Boulder")
bool FWarTrollBoulderTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const UWarBoulders& Boulders = *Test.World->GetSubsystem<UWarBoulders>();
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	UWarUnit* Troll = Test.Unit(TEXT("troll"), 1, 0.f, 0.f);
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 750.f, 0.f);
	Foe->Hits = Foe->MaxHits = 100000.f;
	Troll->Stance = Foe->Stance = EWarStance::StandGround;
	Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 6.f);
	if (!TestFalse(TEXT("he throws"), Missiles.InTheAir().IsEmpty()))
	{
		return false;
	}
	FWarShot Shot = Missiles.InTheAir()[0];
	TestTrue(TEXT("his boulder is drawn"), Boulders.Draws(Shot));
	Test.Run(0.1f);
	TestEqual(TEXT("one boulder for one throw"), Boulders.Seen(), 1);
	TestEqual(TEXT("it hurts only where it strikes"), Foe->Hits, 100000.f);
	Shot.By.Sheet = nullptr;
	TestFalse(TEXT("a rock of a tower is not his"), Boulders.Draws(Shot));
	Test.Until([&] { return Missiles.InTheAir().IsEmpty(); }, 4.f);
	TestTrue(TEXT("it struck"), Foe->Hits < 100000.f);
	Troll->Hurt(1000000.f, nullptr);
	Test.Run(1.f);
	TestTrue(TEXT("it lies there for a moment"), Boulders.Seen() >= 1);
	Test.Run(6.f);
	TestEqual(TEXT("and then the ground is clean"), Boulders.Seen(), 0);
	return true;
}

/** One after the other at the same enemy: a boulder that lands pushes aside the one that lies there. */
WAR_TEST(FWarTrollHeapTest, "Troll.Heap")
bool FWarTrollHeapTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const UWarBoulders& Boulders = *Test.World->GetSubsystem<UWarBoulders>();
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 750.f, 0.f);
	Foe->Hits = Foe->MaxHits = 100000.f;
	Foe->Stance = EWarStance::StandGround;
	for (const float Y : {-120.f, 120.f}) { Test.Unit(TEXT("troll"), 1, 0.f, Y)->Stance = EWarStance::StandGround; }
	float Deepest = 0.f;
	int32 Together = 0;
	Test.Until([&] { Deepest = FMath::Max(Deepest, Boulders.Overlap()); Together = FMath::Max(Together, Boulders.Seen()); return false; }, 14.f);
	TestTrue(TEXT("several lie there at a time"), Together >= 3);
	TestTrue(FString::Printf(TEXT("none goes through another: %.1f cm"), Deepest), Deepest < 6.f);
	return true;
}

/** One that hits nobody flies on to the ground, and only there its dust rises. */
WAR_TEST(FWarTrollMissTest, "Troll.Miss")
bool FWarTrollMissTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const UWarBoulders& Boulders = *Test.World->GetSubsystem<UWarBoulders>();
	FWarShot Shot;
	Shot.Side = 1;
	Shot.By = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("troll"), 1, 0.f, 3000.f));
	Shot.Kind = Shot.By.Missile;
	Shot.From = FVector(200.f, 0.f, 194.f);
	Shot.To = FVector(900.f, 0.f, 85.f); // the height of a breast, where the rule ends it
	Test.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	TestTrue(TEXT("no dust before"), Boulders.Landed() < 0.f);
	Test.Until([&] { return Boulders.Landed() >= 0.f; }, 3.f);
	TestTrue(FString::Printf(TEXT("dust where it meets the ground: %.1f cm from it"), Boulders.Landed()), Boulders.Landed() >= 0.f && Boulders.Landed() < 15.f && Boulders.Seen() == 1);
	return true;
}

/** At somebody who stands at his knees the boulder starts before that one, not behind. */
WAR_TEST(FWarTrollNearTest, "Troll.Near")
bool FWarTrollNearTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	UWarUnit* Troll = Test.Unit(TEXT("troll"), 1, 0.f, 0.f);
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 150.f, 0.f);
	Foe->Hits = Foe->MaxHits = 100000.f;
	Troll->Stance = Foe->Stance = EWarStance::StandGround;
	Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 6.f);
	if (!TestFalse(TEXT("he throws"), Missiles.InTheAir().IsEmpty()))
	{
		return false;
	}
	const FWarShot Shot = Missiles.InTheAir()[0];
	const FVector From = Troll->Place(), At = Foe->Place();
	TestTrue(TEXT("on this side of him"), FVector::Dist2D(From, Shot.From) < FVector::Dist2D(From, At));
	Test.Until([&] { return Foe->Hits < 100000.f; }, 4.f);
	TestTrue(TEXT("and it strikes him"), Foe->Hits < 100000.f);
	return true;
}

#endif
