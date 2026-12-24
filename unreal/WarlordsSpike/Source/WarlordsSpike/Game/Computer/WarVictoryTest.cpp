#include "Game/Buildings/WarBuilding.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarMine.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A plain block that is a building, without the rules of construction. */
	UWarBuilding* Block(FWarTestWorld& Test, FName Type, int32 Side, float X, float Built = 1.f)
	{
		AStaticMeshActor* Actor = Test.World->SpawnActor<AStaticMeshActor>(FVector(X, 0.f, 0.f), FRotator::ZeroRotator);
		UWarBuilding* Building = NewObject<UWarBuilding>(Actor);
		Building->Setup(*FWarCatalog::Get().Building(Type), Side);
		Building->Built = Built;
		Building->RegisterComponent();
		return Building;
	}

	UWarMine* Mine(FWarTestWorld& Test, int32 Side, float X)
	{
		AStaticMeshActor* Actor = Test.World->SpawnActor<AStaticMeshActor>(FVector(X, 2000.f, 0.f), FRotator::ZeroRotator);
		UWarMine* Made = NewObject<UWarMine>(Actor);
		Made->SetupMine(EWarResource::Gold, 3, Side);
		Made->RegisterComponent();
		return Made;
	}
}

WAR_TEST(FWarVictoryTest, "Computer.Victory")
bool FWarVictoryTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarVictory* Victory = Test.World->GetSubsystem<UWarVictory>();
	AWarSide& First = *Test.Match->Side(1);
	AWarSide& Second = *Test.Match->Side(2);
	AWarSide* Winner = nullptr;
	int32 Losses = 0;
	Victory->OnLost.AddLambda([&](AWarSide&) { ++Losses; });
	Victory->OnWon.AddLambda([&](AWarSide* Side) { Winner = Side; });

	UWarUnit* Mine1 = Test.Unit(TEXT("griffon"), 1, 0.f, 0.f);
	Test.Run(0.2f);
	TestFalse(TEXT("nobody loses in a world where no match is watched"), Second.bLost);

	UWarUnit* Last = Test.Unit(TEXT("griffon"), 2, 3000.f, 0.f);
	UWarBuilding* Citadel = Block(Test, TEXT("citadel"), 2, 5000.f);
	UWarBuilding* Workshop = Block(Test, TEXT("workshop"), 2, 7000.f);
	UWarBuilding* Site = Block(Test, TEXT("armory"), 2, 9000.f, 0.5f);
	UWarMine* Gold = Mine(Test, 2, 5000.f);
	Victory->Watch();
	Test.Run(0.2f);
	TestFalse(TEXT("a unit and a Citadel keep it in"), Second.bLost);
	Last->Hurt(10000.f, Mine1);
	Test.Run(0.2f);
	TestFalse(TEXT("the Citadel alone does too"), Second.bLost);

	Citadel->Hurt(10000.f, Mine1);
	Test.Run(War::StepSeconds);
	TestTrue(TEXT("a workshop, a mine and a site do not: it has lost at once"), Second.bLost);
	TestTrue(TEXT("its buildings and mines turn neutral"), Workshop->GetSide() == War::Neutral && Site->GetSide() == War::Neutral && Gold->GetSide() == War::Neutral);
	TestTrue(TEXT("the other side has won"), Winner == &First && Losses == 1 && !First.bLost);
	TestFalse(TEXT("and the match is over"), Test.Match->IsRunning());
	return true;
}

WAR_TEST(FWarResignTest, "Computer.Resign")
bool FWarResignTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarVictory* Victory = Test.World->GetSubsystem<UWarVictory>();
	Test.Match->AddSide(3);
	for (const int32 Side : {1, 2, 3})
	{
		Test.Unit(TEXT("griffon"), Side, Side * 1000.f, 0.f);
	}
	UWarBuilding* Tower = Block(Test, TEXT("tower"), 2, 9000.f);
	Victory->Watch();
	FWarCommand Resign;
	Resign.Verb = TEXT("resign");
	TestTrue(TEXT("a side may give up"), Test.Match->Command(2, Resign).IsEmpty());
	TestTrue(TEXT("and has lost"), Test.Match->Side(2)->bLost && Tower->GetSide() == War::Neutral);
	Test.Run(0.2f);
	TestEqual(TEXT("its units vanish, the others stay"), Test.Match->Bodies().FilterByPredicate([](const UWarBody* Body) { return Body->IsA<UWarUnit>(); }).Num(), 2);
	TestTrue(TEXT("two sides still play"), Test.Match->IsRunning() && !Test.Match->Side(1)->bLost && !Test.Match->Side(3)->bLost);
	TestFalse(TEXT("the loser commands nothing"), Test.Match->Command(2, Resign).IsEmpty());
	return true;
}

#endif
