#include "Game/Combat/WarCombat.h"
#include "Game/WarCatalog.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarStones.h"
#include "Game/Effects/WarThrown.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The Gobshooter throws a goblin on the last frame he sits there, 21 of 51, and he bursts as a stone (T675). */
WAR_TEST(FWarGobshooterShotTest, "Gobshooter.Shot")
bool FWarGobshooterShotTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarUnit* Machine = Test.Unit(TEXT("gobshooter"), 1, 0.f, 0.f);
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Machine);
	TestTrue(TEXT("he leaves with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 20.f / 50.f, 0.001f));
	if (!TestTrue(TEXT("a goblin is what flies"), Now.Arms->Missile && Now.Arms->Missile->Id == TEXT("goblin"))) { return false; }
	TestTrue(TEXT("7 cells a second, in an arc"), FMath::IsNearlyEqual(Now.Arms->Missile->Speed, 7.f * War::Cell, 0.1f) && Now.Arms->Missile->Arc > 0.f);
	TestTrue(TEXT("he hurts those around him too, and nobody who flies"), Now.Arms->Missile->bBursts && !Now.Arms->bAir);
	TestTrue(TEXT("from over the bow"), Now.Arms->Leaves.Equals(FVector2f(95.f, 140.f)));
	TestFalse(TEXT("also at who stands before it, as in WBC2"), Now.Arms->bLeastRange);

	UWarUnit* Near = Test.Unit(TEXT("dwarf-infantry"), 2, 2000.f, 0.f);
	UWarUnit* Beside = Test.Unit(TEXT("dwarf-infantry"), 2, 2000.f, 130.f);
	for (UWarUnit* Each : {Near, Beside}) { Each->Hits = Each->MaxHits = 100000.f; Each->Stance = EWarStance::StandGround; }
	Machine->Stance = EWarStance::StandGround;
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	const UWarThrown& Thrown = *Test.World->GetSubsystem<UWarThrown>();
	const UWarEffects& Effects = *Test.World->GetSubsystem<UWarEffects>();
	TestEqual(TEXT("no dust yet"), Effects.NextPlace(), 0);
	TestTrue(TEXT("it shoots"), Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 8.f) >= 0.f);
	TestTrue(TEXT("he is seen on his way, and lies nowhere yet"), Thrown.Flying() == 1 && Thrown.Lying() == 0);
	const int32 Kicked = Effects.NextPlace();
	TestTrue(FString::Printf(TEXT("dust under both wheels, %d"), Kicked), Kicked >= 22);
	Test.Run(1.f);
	TestTrue(TEXT("he carries some off, a little"), Effects.NextPlace() > Kicked && Effects.NextPlace() <= Kicked + 9);
	TestTrue(TEXT("he hurts nobody before he is there"), Near->Hits == Near->MaxHits);
	Test.Until([&] { return Missiles.InTheAir().IsEmpty(); }, 5.f);
	TestTrue(TEXT("both feel him"), Near->Hits < Near->MaxHits && Beside->Hits < Beside->MaxHits);
	TestTrue(TEXT("then he lies there"), Thrown.Flying() == 0 && Thrown.Lying() == 1);
	const int32 Before = Effects.NextPlace();
	const int32 Clods = Test.World->GetSubsystem<UWarStones>()->Seen();
	Test.Run(0.8f);
	TestTrue(TEXT("earth flies up under him once he is down"), Effects.NextPlace() >= Before + 30);
	TestTrue(TEXT("and clods lie about"), Test.World->GetSubsystem<UWarStones>()->Seen() >= Clods + 10);
	Machine->Hurt(100000.f, nullptr);
	Test.Run(16.f);
	TestEqual(TEXT("in the end the ground is clean"), Thrown.Lying(), 0);
	return true;
}

/** Nothing else is thrown like him, and a stone still looks as before. */
WAR_TEST(FWarThrownKindsTest, "Gobshooter.OnlyGoblins")
bool FWarThrownKindsTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const UWarThrown& Thrown = *Test.World->GetSubsystem<UWarThrown>();
	TestTrue(TEXT("a goblin"), Thrown.IsThrown(TEXT("goblin")));
	for (const TCHAR* Kind : {TEXT("stone"), TEXT("rock"), TEXT("arrow"), TEXT("bolt"), TEXT("fire"), TEXT("runestone")}) { TestFalse(Kind, Thrown.IsThrown(Kind)); }
	const FWarMissileKind* Goblin = FWarArms::Of(*FWarCatalog::Get().Unit(TEXT("gobshooter"))).Missile;
	for (int32 Index = 0; Index < 200; ++Index)
	{
		FWarShot Shot;
		Shot.Kind = Goblin;
		Shot.Side = 1;
		Shot.From = FVector(0.f, Index * 200.f, 150.f);
		Shot.To = FVector(900.f, Index * 200.f, 0.f);
		Test.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	}
	Test.Run(0.2f);
	TestTrue(TEXT("a long battle keeps only the newest"), Thrown.Flying() > 10 && Thrown.Flying() <= 100);
	Test.Run(4.f);
	TestTrue(TEXT("on the ground too"), Thrown.Flying() == 0 && Thrown.Lying() <= 100);

	// One in eight lives (T666): he is a unit now, and no body lies in the same place.
	FWarTestWorld Free;
	const UWarThrown& There = *Free.World->GetSubsystem<UWarThrown>();
	const FWarFighter By = Free.World->GetSubsystem<UWarCombat>()->Fighter(*Free.Unit(TEXT("gobshooter"), 1, -9000.f, 0.f));
	for (int32 Index = 0; Index < 40; ++Index)
	{
		FWarShot Shot;
		Shot.By = By;
		Shot.Kind = Goblin;
		Shot.Side = 1;
		Shot.To = FVector(Index % 8 * 400.f, 1000.f + Index / 8 * 400.f, 0.f);
		Shot.From = Shot.To + FVector(-500.f, 0.f, 100.f);
		Free.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	}
	Free.Run(3.f);
	const int32 Alive = Free.World->GetSubsystem<UWarMatch>()->Bodies().FilterByPredicate([](const UWarBody* Body) { return Body->Type == TEXT("goblin") && Body->IsAlive(); }).Num();
	TestEqual(FString::Printf(TEXT("%d live, the others lie there"), Alive), There.Lying(), 40 - Alive);
	return true;
}

#endif
