#include "Game/WarCameraPawn.h"
#include "Game/Hud/WarScreen.h"

#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "RTSCameraComponent.h"

namespace
{
	constexpr float ZoomStep = 1.12f;
	constexpr float Closest = 1200.f;    // cm of ground across the view
	constexpr float Farthest = 9000.f;
	constexpr float PanSpeed = 0.9f;     // widths of the view in a second
	constexpr float Edge = 3.f;          // pixels
}

AWarCameraPawn::AWarCameraPawn()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(GetRootComponent());
	Camera->OrthoWidth = 3500.f; // URTSCameraComponent reads the zoom here
	View = CreateDefaultSubobject<URTSCameraComponent>(TEXT("View"));
}

void AWarCameraPawn::BeginPlay()
{
	if (!FApp::IsUnattended())
	{
		GConfig->GetInt(TEXT("Warlords"), TEXT("Camera"), View->StartPreset, GGameUserSettingsIni); // as the player left it (AWarScreen)
		View->StartPreset = FMath::Clamp(View->StartPreset, 0, View->Presets.Num() - 1);
	}
	Super::BeginPlay(); // the view begins with it
}

float AWarCameraPawn::Width() const
{
	return Camera->OrthoWidth;
}

void AWarCameraPawn::GoTo(const FVector& Place)
{
	SetActorLocation(FVector(FMath::Clamp(Place.X, -Bounds, Bounds), FMath::Clamp(Place.Y, -Bounds, Bounds), Place.Z));
}

void AWarCameraPawn::Pan(const FVector2D& Screens)
{
	const FRotator Turn(0.f, View->GetYaw(), 0.f);
	GoTo(GetActorLocation() + Turn.RotateVector(FVector(Screens.Y, Screens.X, 0.0)) * Width());
}

void AWarCameraPawn::Zoom(float Steps)
{
	Camera->SetOrthoWidth(FMath::Clamp(Camera->OrthoWidth * FMath::Pow(ZoomStep, -Steps), Closest, Farthest));
}

void AWarCameraPawn::Widen(float Wide)
{
	Camera->SetOrthoWidth(FMath::Clamp(Wide, Closest, Farthest));
}

void AWarCameraPawn::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const APlayerController* Player = Cast<APlayerController>(GetController());
	if (!Player || !Player->IsLocalController())
	{
		return;
	}
	const auto Down = [&](const FKey& Key) { return Player->IsInputKeyDown(Key) ? 1.0 : 0.0; };
	FVector2D Way(Down(EKeys::Right) - Down(EKeys::Left), Down(EKeys::Up) - Down(EKeys::Down));
	if (const AWarScreen* Screen = Player->GetHUD<AWarScreen>(); Screen && Screen->IsSoundOpen())
	{
		Way = FVector2D::ZeroVector; // the arrows move the sliders
	}
	FVector2D Mouse;
	int32 Wide = 0, High = 0;
	Player->GetViewportSize(Wide, High);
	const bool bMouse = Player->GetMousePosition(Mouse.X, Mouse.Y);
	if (bMouse && bEdgeScroll && Way.IsZero())
	{
		Way = FVector2D((Mouse.X >= Wide - Edge) - (Mouse.X <= Edge), (Mouse.Y <= Edge) - (Mouse.Y >= High - Edge));
	}
	if (!Way.IsZero())
	{
		Pan(Way.GetSafeNormal() * PanSpeed * DeltaTime);
	}
	if (bMouse && Player->IsInputKeyDown(EKeys::MiddleMouseButton) && !Player->WasInputKeyJustPressed(EKeys::MiddleMouseButton) && Wide > 0)
	{
		Pan(FVector2D(LastMouse.X - Mouse.X, Mouse.Y - LastMouse.Y) / Wide);
	}
	LastMouse = Mouse;
	if (Player->WasInputKeyJustPressed(EKeys::MouseScrollUp)) { Zoom(1.f); }
	if (Player->WasInputKeyJustPressed(EKeys::MouseScrollDown)) { Zoom(-1.f); }
}
