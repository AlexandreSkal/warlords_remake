#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/IConsoleManager.h"
#include "Misc/AutomationTest.h"
#include "RTSUnitMovement.h"

#if WITH_DEV_AUTOMATION_TESTS

using RTSUnitSpacing::FBody;

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitSpacingTest, "Warlords.RTSUnits.Spacing",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitSpacingTest::RunTest(const FString&)
{
	const float Frame = 1.f / 30.f;
	const auto Body = [](double X, double Y, double VX = 0, double VY = 0) { return FBody{FVector2D(X, Y), FVector2D(VX, VY), 40.f}; };
	const auto Walk = [&](TArray<FBody>& Bodies, int32 Frames)
	{
		double Closest = MAX_dbl;
		for (int32 i = 0; i < Frames; ++i)
		{
			const TArray<FVector2D> Steps = RTSUnitSpacing::Steps(Bodies, Frame);
			for (int32 Index = 0; Index < Bodies.Num(); ++Index)
			{
				Bodies[Index].At += Bodies[Index].Velocity * Frame + Steps[Index];
			}
			Closest = FMath::Min(Closest, FVector2D::Distance(Bodies[0].At, Bodies[1].At));
		}
		return Closest;
	};

	TArray<FBody> Apart = {Body(0, 0), Body(90, 0)};
	Walk(Apart, 30);
	TestTrue(TEXT("units with room stand still"), Apart[0].At == FVector2D(0, 0) && Apart[1].At == FVector2D(90, 0));

	TArray<FBody> Inside = {Body(0, 0), Body(30, 0)};
	Walk(Inside, 60);
	TestTrue(TEXT("units inside each other part"), FVector2D::Distance(Inside[0].At, Inside[1].At) > 75.0);
	TestTrue(TEXT("both give way"), FMath::IsNearlyEqual(Inside[0].At.X + Inside[1].At.X, 30.0, 0.1));

	TArray<FBody> Same = {Body(5, 5), Body(5, 5)};
	Walk(Same, 60);
	TestTrue(TEXT("even from the same spot"), FVector2D::Distance(Same[0].At, Same[1].At) > 75.0);

	TArray<FBody> HeadOn = {Body(0, 0, 200, 0), Body(600, 0, -200, 0)};
	const double Closest = Walk(HeadOn, 90);
	TestTrue(FString::Printf(TEXT("they pass beside each other, %.0f cm apart"), Closest), Closest > 60.0);
	TestTrue(TEXT("on opposite sides"), HeadOn[0].At.Y * HeadOn[1].At.Y < 0.0);

	TArray<FBody> Column = {Body(0, 0, 200, 0), Body(100, 0, 200, 0)};
	Walk(Column, 30);
	TestTrue(TEXT("a column stays a column"), FMath::IsNearlyZero(Column[0].At.Y) && FMath::IsNearlyZero(Column[1].At.Y));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitMovementTest, "Warlords.RTSUnits.Movement",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitMovementTest::RunTest(const FString&)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	URTSUnitMovement* Army = World->GetSubsystem<URTSUnitMovement>();

	FActorSpawnParameters Always;
	Always.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ACharacter* A = World->SpawnActor<ACharacter>(FVector(0, 0, 0), FRotator::ZeroRotator, Always);
	ACharacter* B = World->SpawnActor<ACharacter>(FVector(20, 0, 0), FRotator::ZeroRotator, Always);
	ACharacter* C = World->SpawnActor<ACharacter>(FVector(0, 20, 0), FRotator::ZeroRotator, Always);
	const auto Between = [&] { return FVector::Dist2D(A->GetActorLocation(), B->GetActorLocation()); };
	const auto Tick = [&](int32 Frames) { for (int32 i = 0; i < Frames; ++i) { Army->Tick(1.f / 30.f); } };
	A->GetCapsuleComponent()->SetGenerateOverlapEvents(true);
	for (const ACharacter* Unit : {A, B})
	{
		Unit->GetCharacterMovement()->SetMovementMode(MOVE_Walking); // on its feet; a world without a game mode leaves it at none
	}
	Army->Add(*A);
	Army->Add(*B);

	TestEqual(TEXT("follows the nav mesh"), A->GetCharacterMovement()->DefaultLandMovementMode.GetValue(), MOVE_NavWalking);
	TestFalse(TEXT("sweeps nothing"), A->GetCharacterMovement()->bSweepWhileNavWalking);
	TestFalse(TEXT("reports no overlaps"), A->GetCapsuleComponent()->GetGenerateOverlapEvents());
	TestTrue(TEXT("still found by its capsule"), A->GetCapsuleComponent()->IsQueryCollisionEnabled());

	Tick(60);
	TestTrue(TEXT("units part"), Between() > 60.0);
	TestTrue(TEXT("others are left alone"), C->GetActorLocation() == FVector(0, 20, 0));

	Army->Remove(*B);
	const FVector Alone = A->GetActorLocation();
	B->SetActorLocation(Alone);
	Tick(5);
	TestTrue(TEXT("a unit that left pushes nobody"), A->GetActorLocation() == Alone);
	Army->Add(*B);
	B->GetCharacterMovement()->DisableMovement();
	const FVector Lies = B->GetActorLocation();
	Tick(5);
	TestTrue(TEXT("a dead unit neither pushes nor is pushed"), A->GetActorLocation() == Alone && B->GetActorLocation() == Lies);
	C->Destroy();

	if (IConsoleVariable* Switch = IConsoleManager::Get().FindConsoleVariable(TEXT("warlords.LightMovement")); TestNotNull(TEXT("switch"), Switch))
	{
		Switch->Set(0);
		Tick(5);
		TestEqual(TEXT("off: the engine's walking"), A->GetCharacterMovement()->DefaultLandMovementMode.GetValue(), MOVE_Walking);
		TestTrue(TEXT("off: overlaps again"), A->GetCapsuleComponent()->GetGenerateOverlapEvents());
		TestTrue(TEXT("off: no pushing"), A->GetActorLocation() == Alone);
		Switch->Set(1);
		Tick(1);
		TestEqual(TEXT("on again"), A->GetCharacterMovement()->DefaultLandMovementMode.GetValue(), MOVE_NavWalking);
	}

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

#endif
