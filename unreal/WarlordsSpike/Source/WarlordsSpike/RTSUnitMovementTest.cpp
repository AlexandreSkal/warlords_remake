#include "AIController.h"
#include "Components/CapsuleComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/IConsoleManager.h"
#include "Misc/AutomationTest.h"
#include "Navigation/PathFollowingComponent.h"
#include "NavigationPath.h"
#include "AITypes.h"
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

	// The walker has just advanced 15 cm into a large defender's space.
	// Correct that step once, without bouncing back past the point of contact.
	TArray<FBody> Contact = {Body(15, 0, 300, 0), Body(110, 0)};
	Contact[0].Side = 1;
	Contact[0].Radius = 45.f;
	Contact[1].Side = 2;
	Contact[1].Radius = 65.f;
	Contact[1].bStands = true;
	const auto Correction = RTSUnitSpacing::Steps(Contact, 0.05f);
	TestTrue(TEXT("a walker at a solid front does not bounce or sink into it"), FMath::IsNearlyEqual(Correction[0].X, -15.0, 0.1));
	TestTrue(TEXT("the defender stays put"), Correction[1].IsNearlyZero());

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

	TArray<FBody> Guarded = {Body(0, 0, 200, 0), Body(200, 0)};
	Guarded[0].Side = 1;
	Guarded[1].Side = 2;
	Guarded[1].bStands = true;
	const double Edge = Walk(Guarded, 30);
	TestTrue(FString::Printf(TEXT("one of another side keeps its place, and nobody walks into it: %.0f cm"), Edge), Guarded[1].At == FVector2D(200, 0) && Edge > 70.0);
	TArray<FBody> Friends = {Body(0, 0, 200, 0), Body(200, 0)};
	Friends[0].Side = Friends[1].Side = 1;
	Friends[1].bStands = true;
	Walk(Friends, 30);
	TestTrue(TEXT("an idle one of the same side gives way"), Friends[1].At != FVector2D(200, 0));
	Friends = {Body(0, 0, 200, 0), Body(200, 0)};
	Friends[0].Side = Friends[1].Side = 1;
	Friends[1].bStands = true;
	Friends[1].bIdle = false;
	Walk(Friends, 30);
	TestTrue(TEXT("one with something to do does not"), Friends[1].At == FVector2D(200, 0));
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

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitSleepTest, "Warlords.RTSUnits.Sleep",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitSleepTest::RunTest(const FString&)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	URTSUnitMovement* Army = World->GetSubsystem<URTSUnitMovement>();

	FActorSpawnParameters Always;
	Always.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	const auto Spawn = [&](double X)
	{
		ACharacter* Unit = World->SpawnActor<ACharacter>(FVector(X, 0, 0), FRotator::ZeroRotator, Always);
		Unit->SpawnDefaultController();
		Unit->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
		Army->Add(*Unit);
		return Unit;
	};
	const auto Tick = [&](int32 Frames) { for (int32 i = 0; i < Frames; ++i) { Army->Tick(1.f / 30.f); } };
	ACharacter* A = Spawn(0);
	AAIController* Mind = Cast<AAIController>(A->GetController());
	if (!TestNotNull(TEXT("it has a mind"), Mind))
	{
		return false;
	}
	const auto Ticks = [&] { return A->IsActorTickEnabled() || A->GetCharacterMovement()->IsComponentTickEnabled() || Mind->IsActorTickEnabled() || Mind->GetPathFollowingComponent()->IsComponentTickEnabled(); };

	const auto Parts = [&] { return TArray<bool>{A->IsActorTickEnabled(), A->GetCharacterMovement()->IsComponentTickEnabled(), Mind->IsActorTickEnabled(), Mind->GetPathFollowingComponent()->IsComponentTickEnabled()}; };
	// As in a running game; the path follower ticks by itself only while it has a way.
	A->SetActorTickEnabled(true);
	Mind->SetActorTickEnabled(true);
	const TArray<bool> Before = Parts();
	TestTrue(TEXT("the unit, its movement and its mind tick"), Before[0] && Before[1] && Before[2]);
	Tick(5);
	TestFalse(TEXT("it does not sleep at once"), Army->IsAsleep(*A));
	Tick(25);
	TestTrue(TEXT("after standing a while it sleeps"), Army->IsAsleep(*A) && Army->Asleep() == 1);
	TestFalse(TEXT("asleep, the engine visits none of its parts"), Ticks());

	// A straight way: this world has no nav mesh to ask.
	const FVector Goal(800, 0, 0);
	FAIMoveRequest Wanted(Goal);
	Wanted.SetUsePathfinding(false);
	const FNavPathSharedPtr Way = MakeShared<FNavigationPath, ESPMode::ThreadSafe>(TArray<FVector>{A->GetActorLocation(), Goal});
	TestTrue(TEXT("the way is taken"), Mind->GetPathFollowingComponent()->RequestMove(Wanted, Way).IsValid());
	Tick(1);
	TestFalse(TEXT("asked to walk, it wakes"), Army->IsAsleep(*A));
	TestTrue(TEXT("awake, its parts tick as before"), Parts()[0] && Parts()[1] && Parts()[2]);
	Tick(60);
	TestFalse(TEXT("on its way it stays awake"), Army->IsAsleep(*A));
	Mind->StopMovement();
	Tick(30);
	TestTrue(TEXT("at rest it sleeps again"), Army->IsAsleep(*A));

	A->SetActorLocation(FVector(300, 300, 0));
	Tick(1);
	TestFalse(TEXT("moved from outside, it wakes"), Army->IsAsleep(*A));
	Tick(30);

	ACharacter* B = Spawn(310);
	B->SetActorLocation(A->GetActorLocation() + FVector(10, 0, 0));
	Tick(1);
	TestFalse(TEXT("pushed by a neighbour, it wakes"), Army->IsAsleep(*A));
	Tick(90);
	TestTrue(TEXT("apart and at rest, both sleep"), Army->Asleep() == 2 && FVector::Dist2D(A->GetActorLocation(), B->GetActorLocation()) > 60.0);

	B->GetCharacterMovement()->DisableMovement();
	Tick(1);
	TestFalse(TEXT("one that falls dead wakes, for the engine to end it"), Army->IsAsleep(*B));
	Tick(60);
	TestTrue(TEXT("and then sleeps for good: a field of dead costs nothing"), Army->IsAsleep(*B));

	if (IConsoleVariable* Switch = IConsoleManager::Get().FindConsoleVariable(TEXT("warlords.SleepingUnits")); TestNotNull(TEXT("switch"), Switch))
	{
		Switch->Set(0);
		Tick(60);
		TestTrue(TEXT("off: nobody sleeps"), Army->Asleep() == 0 && Ticks());
		Switch->Set(1);
		Tick(30);
		TestTrue(TEXT("on again"), Army->IsAsleep(*A));
	}
	Army->Remove(*A);
	TestTrue(TEXT("one that leaves the army ticks again"), Ticks());

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSUnitWalkTest, "Warlords.RTSUnits.Walk",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSUnitWalkTest::RunTest(const FString&)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	URTSUnitMovement* Army = World->GetSubsystem<URTSUnitMovement>();

	FActorSpawnParameters Always;
	Always.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	const auto Spawn = [&](double X, double Y)
	{
		ACharacter* Unit = World->SpawnActor<ACharacter>(FVector(X, Y, 0), FRotator::ZeroRotator, Always);
		Unit->SpawnDefaultController();
		Unit->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
		Unit->GetCharacterMovement()->MaxWalkSpeed = 300.f;
		Unit->GetCharacterMovement()->bOrientRotationToMovement = true;
		Unit->SetActorTickEnabled(true);
		Unit->GetController()->SetActorTickEnabled(true);
		Army->Add(*Unit);
		return Unit;
	};
	const float Frame = 1.f / 30.f;
	const auto Tick = [&](int32 Frames) { for (int32 i = 0; i < Frames; ++i) { Army->Tick(Frame); } };
	ACharacter* A = Spawn(0, 0);
	AAIController* Mind = Cast<AAIController>(A->GetController());
	const auto Ticks = [&] { return A->IsActorTickEnabled() || A->GetCharacterMovement()->IsComponentTickEnabled() || Mind->IsActorTickEnabled() || Mind->GetPathFollowingComponent()->IsComponentTickEnabled(); };
	TestFalse(TEXT("it stands"), Army->IsWalking(*A));

	// No nav mesh in this world: straight there.
	const FVector Goal(900, 0, 0);
	TestTrue(TEXT("it takes the way"), Army->Walk(*A, Goal, 5.f, false) == ERTSWalk::Walking);
	TestTrue(TEXT("and walks"), Army->IsWalking(*A));
	TestFalse(TEXT("at once the engine visits none of its parts"), Ticks());
	// Its true place moves in every frame; its actor follows a few times a second.
	int32 Moved = 0, Followed = 0;
	double Behind = 0.0;
	for (int32 i = 0; i < 30; ++i)
	{
		const FVector Was = URTSUnitMovement::Where(*A), Stood = A->GetActorLocation();
		Tick(1);
		Moved += !URTSUnitMovement::Where(*A).Equals(Was, 0.01);
		Followed += !A->GetActorLocation().Equals(Stood, 0.01);
		Behind = FMath::Max(Behind, FVector::Dist2D(URTSUnitMovement::Where(*A), A->GetActorLocation()));
	}
	TestEqual(TEXT("its place moves in every frame"), Moved, 30);
	TestTrue(FString::Printf(TEXT("its actor follows a few times a second: %d"), Followed), Followed >= 2 && Followed <= 6);
	TestTrue(FString::Printf(TEXT("never far behind: %.0f cm"), Behind), Behind > 1.0 && Behind < 100.0);
	const FVector Halfway = URTSUnitMovement::Where(*A);
	TestTrue(FString::Printf(TEXT("after a second at 300 cm/s it is near 300 cm: %.0f"), Halfway.X), Halfway.X > 240.0 && Halfway.X < 301.0 && FMath::IsNearlyZero(Halfway.Y));
	TestTrue(TEXT("others see its speed"), FMath::IsNearlyEqual(A->GetVelocity().X, 300.0, 1.0));
	TestTrue(TEXT("the engine sleeps all the way"), Army->IsAsleep(*A) && !Ticks() && Mind->GetMoveStatus() == EPathFollowingStatus::Idle);
	TArray<FVector> Left;
	TestTrue(TEXT("what is left of its way"), Army->Way(*A, Left) && Left.Num() == 1 && FVector::Dist2D(Left[0], Goal) < 1.0);
	Tick(90);
	TestTrue(FString::Printf(TEXT("it arrives: %.0f"), A->GetActorLocation().X), FVector::Dist2D(A->GetActorLocation(), Goal) <= 5.0);
	TestTrue(TEXT("where it stops its actor is"), A->GetActorLocation().Equals(URTSUnitMovement::Where(*A), 0.01));
	TestTrue(TEXT("stops and stands"), !Army->IsWalking(*A) && A->GetVelocity().IsNearlyZero() && Army->IsAsleep(*A));
	TestFalse(TEXT("no way is left"), Army->Way(*A, Left));
	// A short last step must not play at full running speed.
	const FVector Start = URTSUnitMovement::Where(*A);
	Army->Walk(*A, Start + FVector(1.5, 0, 0), 0.1f, false);
	Tick(1);
	const double Step = FVector::Dist2D(Start, URTSUnitMovement::Where(*A));
	TestTrue(TEXT("the stride follows the actual distance on the last step"), Step > 0.0 && FMath::IsNearlyEqual(A->GetVelocity().Size2D() * Frame, Step, 0.01));
	Army->Stop(*A);

	TestTrue(TEXT("a way to the side"), Army->Walk(*A, Goal + FVector(0, 600, 0), 5.f, false) == ERTSWalk::Walking);
	Tick(30);
	TestTrue(TEXT("it turns to its way"), FMath::IsNearlyEqual(FRotator::NormalizeAxis(URTSUnitMovement::Facing(*A).Yaw), 90.0, 1.0) && URTSUnitMovement::Where(*A).Y > 200.0);
	Army->Stop(*A);
	const FVector Stopped = A->GetActorLocation();
	Tick(10);
	TestTrue(TEXT("told to stop, it stands there"), !Army->IsWalking(*A) && A->GetActorLocation().Equals(Stopped, 0.01) && A->GetVelocity().IsNearlyZero());

	// A new way while it walks replaces the old one.
	Army->Walk(*A, FVector(0, 0, 0), 5.f, false);
	Tick(10);
	Army->Walk(*A, Stopped + FVector(300, 0, 0), 5.f, false);
	Tick(60);
	TestTrue(TEXT("the last way counts"), FVector::Dist2D(A->GetActorLocation(), Stopped + FVector(300, 0, 0)) <= 5.0);

	// Something from outside moves it: it goes on from there.
	Army->Walk(*A, FVector(0, 0, 0), 5.f, false);
	Tick(5);
	A->SetActorLocation(FVector(300, 0, 0));
	TestTrue(TEXT("moved from outside, it is there at once"), URTSUnitMovement::Where(*A).Equals(FVector(300, 0, 0), 0.01));
	Tick(1);
	TestTrue(TEXT("and walks on from there"), Army->IsWalking(*A) && FVector::Dist2D(URTSUnitMovement::Where(*A), FVector(300, 0, 0)) < 15.0);
	Tick(60);
	TestTrue(TEXT("moved on its way, it still gets there"), FVector::Dist2D(A->GetActorLocation(), FVector::ZeroVector) <= 5.0);

	// Held where it is, it gives up.
	A->GetCharacterMovement()->MaxWalkSpeed = 0.f;
	Army->Walk(*A, Goal, 5.f, false);
	Tick(30);
	TestTrue(TEXT("held, it still tries"), Army->IsWalking(*A));
	Tick(180);
	TestFalse(TEXT("after a while it gives up"), Army->IsWalking(*A));
	A->GetCharacterMovement()->MaxWalkSpeed = 300.f;

	// One that walks keeps apart from one that stands in its way.
	ACharacter* B = Spawn(450, 0);
	Tick(30);
	Army->Walk(*A, Goal, 5.f, false);
	double Closest = MAX_dbl;
	for (int32 i = 0; i < 150; ++i)
	{
		Tick(1);
		Closest = FMath::Min(Closest, FVector::Dist2D(URTSUnitMovement::Where(*A), B->GetActorLocation()));
	}
	TestTrue(FString::Printf(TEXT("it passes the other, %.0f cm apart, and arrives"), Closest), Closest > 40.0 && FVector::Dist2D(A->GetActorLocation(), Goal) <= 5.0);

	// One that shows itself with its own mesh is where its actor is, in every frame.
	Army->ShowsItself(*A, true);
	Army->Walk(*A, FVector(0, 0, 0), 5.f, false);
	Tick(10);
	Behind = 0.0;
	for (int32 i = 0; i < 10; ++i)
	{
		Tick(1);
		Behind = FMath::Max(Behind, FVector::Dist2D(URTSUnitMovement::Where(*A), A->GetActorLocation()));
	}
	TestTrue(FString::Printf(TEXT("one that draws itself is never behind: %.1f cm"), Behind), Behind < 0.01);
	Army->ShowsItself(*A, false);
	Army->Stop(*A);

	// The engine asked to move it: ours lets go.
	Army->Walk(*A, FVector(0, 0, 0), 5.f, false);
	Tick(5);
	FAIMoveRequest Wanted(Goal);
	Wanted.SetUsePathfinding(false);
	const FNavPathSharedPtr Way = MakeShared<FNavigationPath, ESPMode::ThreadSafe>(TArray<FVector>{A->GetActorLocation(), Goal});
	Mind->GetPathFollowingComponent()->RequestMove(Wanted, Way);
	Tick(1);
	TestTrue(TEXT("the engine's way takes it over"), !Army->IsWalking(*A) && !Army->IsAsleep(*A));
	Mind->StopMovement();
	Tick(30);

	Army->Walk(*A, FVector(0, 0, 0), 5.f, false);
	Tick(5);
	A->GetCharacterMovement()->DisableMovement();
	Tick(1);
	TestTrue(TEXT("one that dies on its way stops, for the engine to end it"), !Army->IsWalking(*A) && !Army->IsAsleep(*A));
	TestTrue(TEXT("and takes no way"), Army->Walk(*A, Goal, 5.f, false) == ERTSWalk::NotOurs);
	A->GetCharacterMovement()->SetMovementMode(MOVE_Walking);

	if (IConsoleVariable* Switch = IConsoleManager::Get().FindConsoleVariable(TEXT("warlords.OwnWalking")); TestNotNull(TEXT("switch"), Switch))
	{
		Army->Walk(*B, Goal, 5.f, false);
		Switch->Set(0);
		Tick(1);
		TestTrue(TEXT("off: who walked stops, and no way is taken"), !Army->IsWalking(*B) && Army->Walk(*B, Goal, 5.f, false) == ERTSWalk::NotOurs);
		Switch->Set(1);
		Tick(1);
		TestTrue(TEXT("on again"), Army->Walk(*B, Goal, 5.f, false) == ERTSWalk::Walking);
	}
	Army->Remove(*B);
	TestFalse(TEXT("one that leaves the army walks no more"), Army->IsWalking(*B));

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

#endif
