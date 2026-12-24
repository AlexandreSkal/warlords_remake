#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/DefaultPawn.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "RTSCameraComponent.h"
#include "Misc/AutomationTest.h"
#include "RTSCameraMath.h"

#if WITH_DEV_AUTOMATION_TESTS

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSCameraMathTest, "Warlords.RTSCamera.Math",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSCameraMathTest::RunTest(const FString&)
{
	using namespace RTSCamera;
	// Zoom is the width seen at the focus, so it must not change with the FOV.
	TestEqual(TEXT("90 degrees: half the width"), DistanceForWidth(3000.f, 90.f), 1500.f, 0.1f);
	for (const float Fov : {30.f, 54.f, 70.f})
	{
		const float Seen = 2.f * DistanceForWidth(3000.f, Fov) * FMath::Tan(FMath::DegreesToRadians(Fov / 2.f));
		TestEqual(TEXT("width seen"), Seen, 3000.f, 0.1f);
	}

	TestEqual(TEXT("step right"), StepYaw(135.f, 45.f, 1), -180.f, 0.01f);
	TestEqual(TEXT("step left"), StepYaw(135.f, 45.f, -1), 90.f, 0.01f);
	TestEqual(TEXT("off grid goes to the next stop"), StepYaw(100.f, 45.f, 1), 135.f, 0.01f);
	TestEqual(TEXT("off grid, left"), StepYaw(100.f, 45.f, -1), 90.f, 0.01f);
	float Yaw = 135.f;
	for (int32 i = 0; i < 8; ++i) { Yaw = StepYaw(Yaw, 45.f, 1); }
	TestEqual(TEXT("eight steps are a full turn"), Yaw, 135.f, 0.01f);

	const FVector Focus(100.f, 200.f, 300.f);
	for (const float Turn : {0.f, 135.f, -90.f})
	{
		const FVector Camera = LocationFor(Focus, -38.f, Turn, 2000.f);
		TestTrue(TEXT("above the focus"), Camera.Z > Focus.Z);
		TestEqual(TEXT("distance"), static_cast<float>(FVector::Dist(Camera, Focus)), 2000.f, 0.5f);
		const FVector Back = Camera + FRotator(-38.f, Turn, 0.f).Vector() * 2000.f;
		TestTrue(TEXT("looks at the focus"), Back.Equals(Focus, 0.5f));
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRTSCameraFrameTest, "Warlords.RTSCamera.SameFrame",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FRTSCameraFrameTest::RunTest(const FString&)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	World->InitializeActorsForPlay(FURL());
	World->BeginPlay();
	World->GetWorldSettings()->NotifyBeginPlay(); // a world without a game mode does not start its actors

	APawn* Pawn = World->SpawnActor<ADefaultPawn>();
	UCameraComponent* Camera = NewObject<UCameraComponent>(Pawn);
	Camera->SetupAttachment(Pawn->GetRootComponent());
	Camera->OrthoWidth = 3000.f;
	Camera->RegisterComponent();
	NewObject<URTSCameraComponent>(Pawn)->RegisterComponent();
	APlayerController* Player = World->SpawnActor<APlayerController>();
	Player->Possess(Pawn);
	Player->PlayerCameraManager->bUseClientSideCameraUpdates = false; // there is no local player here
	const auto Seen = [&]
	{
		++GFrameCounter; // components tick once per engine frame
		World->Tick(LEVELTICK_All, 0.03f);
		return Player->PlayerCameraManager->GetCameraLocation();
	};
	for (int32 i = 0; i < 100; ++i)
	{
		Seen();
	}
	const FVector Before = Seen();
	TestTrue(TEXT("looks from a distance"), Before.Size() > 1000.0);

	// What the zoom of the Strategy sample's pawn does at every wheel step.
	Camera->SetOrthoWidth(3450.f);
	Camera->SetRelativeLocation(FVector(6265, -6265, 10570));
	const FVector After = Seen();
	TestTrue(FString::Printf(TEXT("no frame from elsewhere: moved %.0f cm"), FVector::Dist(Before, After)), FVector::Dist(Before, After) < 500.0);
	TestTrue(TEXT("the zoom shows in the same frame"), After.Size() > Before.Size() + 1.0);

	World->EndPlay(EEndPlayReason::Quit);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

#endif
