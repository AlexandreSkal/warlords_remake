#include "Game/Combat/WarCombat.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarUnit.h"
#include "RTSUnitClips.h"
#include "RTSUnitRenderer.h"

#include "Animation/AnimSequence.h"

#if WITH_DEV_AUTOMATION_TESTS

/** The mace of the Giant lands on the frame both his clips show it, 29 of 53 (T674, T727). */
WAR_TEST(FWarGiantBlowTest, "Giant.Blow")
bool FWarGiantBlowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*Test.Unit(TEXT("giant"), 1, 0.f, 0.f));
	TestTrue(TEXT("strikes with its clip"), FMath::IsNearlyEqual(Now.Arms->Contact, 28.f / 52.f, 0.001f));
	TestTrue(TEXT("the mace is not thrown"), Now.Arms->Missile == nullptr);
	return true;
}

/** His blow hurts all around the one it hits, so the ground shows it: dust and a dent (T674). */
WAR_TEST(FWarGiantDustTest, "Giant.Dust")
bool FWarGiantDustTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarEffects& Effects = *Test.World->GetSubsystem<UWarEffects>();
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	const UWarUnit* Giant = Test.Unit(TEXT("giant"), 1, 0.f, 0.f);
	const UWarUnit* Orc = Test.Unit(TEXT("orc"), 1, 0.f, 400.f);
	const UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 150.f, 0.f);
	Combat.OnBlow.Broadcast(*Orc, *Foe);
	TestEqual(TEXT("a sword leaves the ground alone"), Effects.Stains(EWarStain::Dent), 0);
	const int32 Before = Effects.NextPlace();
	Combat.OnBlow.Broadcast(*Giant, *Foe);
	TestEqual(TEXT("the mace dents it"), Effects.Stains(EWarStain::Dent), 1);
	TestTrue(TEXT("and throws up dust"), Effects.NextPlace() > Before);
	return true;
}

/** Blow follows blow as one movement, to and fro; a new fight begins with the first again (T727). */
WAR_TEST(FWarGiantRowTest, "Giant.Row")
bool FWarGiantRowTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarUnit* Giant = Test.Unit(TEXT("giant"), 1, 0.f, 0.f);
	UWarUnit* Foe = Test.Unit(TEXT("giant"), 2, 300.f, 0.f);
	URTSUnitClips* Clips = Giant->Clips();
	if (!TestTrue(TEXT("has both blows"), Clips && Clips->Attack && Clips->AttackBack))
	{
		return false;
	}
	TArray<const UAnimSequence*> Row;
	int32 Times = Clips->ActionTimes, Gaps = 0;
	const auto Watch = [&](float Seconds)
	{
		for (float Time = 0.f; Time < Seconds; Time += War::StepSeconds)
		{
			Test.Run(War::StepSeconds);
			Gaps += !Row.IsEmpty() && !Clips->Action;
			if (Clips->ActionTimes != Times && Clips->Action) { Row.Add(Clips->Action); }
			Times = Clips->ActionTimes;
		}
	};
	Watch(6.f);
	TestTrue(FString::Printf(TEXT("strikes on and on: %d blows"), Row.Num()), Row.Num() >= 4);
	TestEqual(TEXT("without standing between them"), Gaps, 0);
	for (int32 Index = 0; Index < Row.Num(); ++Index)
	{
		TestTrue(FString::Printf(TEXT("blow %d comes from the other side"), Index), Row[Index] == (Index % 2 ? Clips->AttackBack : Clips->Attack));
	}
	if (Row.Num() % 2 == 0)
	{
		Watch(1.1f); // so that the last was the first of the two
	}
	Foe->GetOwner()->SetActorLocation(FVector(6000.f, 0.f, Foe->Place().Z));
	Test.Run(2.5f);
	Row.Reset();
	Times = Clips->ActionTimes;
	Giant->GetOwner()->SetActorLocation(Foe->Place() - FVector(300.f, 0.f, 0.f));
	Watch(1.5f);
	TestTrue(TEXT("a new fight begins with the first"), !Row.IsEmpty() && Row[0] == Clips->Attack);
	return true;
}

/** The mace scrapes the ground before it strikes and throws up earth behind it, where it is drawn (T727). */
WAR_TEST(FWarGiantSweepTest, "Giant.Sweep")
bool FWarGiantSweepTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarEffects& Effects = *Test.World->GetSubsystem<UWarEffects>();
	const URTSUnitRenderer& Renderer = *Test.World->GetSubsystem<URTSUnitRenderer>();
	const UWarUnit* Giant = Test.Unit(TEXT("giant"), 1, 0.f, 0.f);
	Test.Unit(TEXT("giant"), 2, 300.f, 0.f);
	const float Ground = UWarCombat::GroundOf(*Giant);
	float Least = 1000.f, Most = 0.f;
	int32 Raised = 0;
	for (float Time = 0.f; Time < 3.f; Time += War::StepSeconds)
	{
		const int32 Before = Effects.Scraped();
		Test.Run(War::StepSeconds);
		FVector Ball;
		if (Effects.Swept(*Giant, Ball))
		{
			Least = FMath::Min(Least, float(Ball.Z) - Ground);
			Most = FMath::Max(Most, float(Ball.Z) - Ground);
		}
		Raised += Effects.Scraped() > Before;
	}
	TestTrue(FString::Printf(TEXT("its ball comes down to the ground: %.0f cm"), Least), Least > 20.f && Least < 80.f);
	TestTrue(FString::Printf(TEXT("from over his shoulder: %.0f cm"), Most), Most > 250.f);
	TestTrue(FString::Printf(TEXT("raises dust only while it scrapes: %d steps of 60"), Raised), Raised >= 2 && Raised <= 20);
	return Renderer.Num(Giant->Character()->GetMesh()->GetSkeletalMeshAsset()) > 0;
}

/** Where his knees and his face strike the ground dust rolls out, when they do and not before (T727). */
WAR_TEST(FWarGiantFallTest, "Giant.Fall")
bool FWarGiantFallTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarEffects& Effects = *Test.World->GetSubsystem<UWarEffects>();
	UWarUnit* Giant = Test.Unit(TEXT("giant"), 1, 0.f, 0.f);
	Giant->Hurt(100000.f, nullptr);
	TestEqual(TEXT("he is still to fall twice"), Effects.Falls(), 2);
	Test.Run(1.7f);
	TestEqual(TEXT("his knees struck"), Effects.Falls(), 1);
	const int32 Before = Effects.NextPlace();
	Test.Run(0.5f);
	TestEqual(TEXT("then his face"), Effects.Falls(), 0);
	TestTrue(TEXT("with dust"), Effects.NextPlace() > Before);
	return true;
}

#endif
