#include "RTSCameraComponent.h"

#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "LandscapeProxy.h"
#include "RTSCameraMath.h"

URTSCameraComponent::URTSCameraComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork; // after the pawn has moved
	Presets = {
		{TEXT("Low"), -32.f, 54.f, false},
		{TEXT("Reference"), -38.f, 54.f, false},
		{TEXT("High"), -46.f, 54.f, false},
		{TEXT("Old orthographic"), -50.f, 90.f, true},
	};
}

void URTSCameraComponent::BeginPlay()
{
	Super::BeginPlay();
	Camera = GetOwner()->FindComponentByClass<UCameraComponent>();
	Yaw = TargetYaw = HomeYaw;
	FocusZ = GroundHeight(GetOwner()->GetActorLocation());
	SetPreset(StartPreset);
	if (Camera && Presets.IsValidIndex(Preset))
	{
		Width = Camera->OrthoWidth;
		Pitch = Presets[Preset].Pitch;
		Fov = Presets[Preset].Fov;
	}
}

void URTSCameraComponent::SetPreset(int32 Index)
{
	if (Presets.IsValidIndex(Index))
	{
		Preset = Index;
	}
}

void URTSCameraComponent::Turn(int32 Direction)
{
	TargetYaw = RTSCamera::StepYaw(TargetYaw, YawStep, Direction);
}

void URTSCameraComponent::ResetTurn()
{
	TargetYaw = HomeYaw;
}

void URTSCameraComponent::ReadKeys(APlayerController& Player)
{
	if (Player.WasInputKeyJustPressed(EKeys::LeftBracket) || Player.WasInputKeyJustPressed(EKeys::NumPadFour)) { Turn(-1); }
	if (Player.WasInputKeyJustPressed(EKeys::RightBracket) || Player.WasInputKeyJustPressed(EKeys::NumPadSix)) { Turn(1); }
	if (Player.WasInputKeyJustPressed(EKeys::BackSpace)) { ResetTurn(); }
	if (Player.WasInputKeyJustPressed(EKeys::One)) { SetPreset(0); }
	if (Player.WasInputKeyJustPressed(EKeys::Two)) { SetPreset(1); }
	if (Player.WasInputKeyJustPressed(EKeys::Three)) { SetPreset(2); }
	if (Player.WasInputKeyJustPressed(EKeys::Zero)) { SetPreset(3); }

	FVector2D Mouse;
	const bool bAlt = Player.IsInputKeyDown(EKeys::LeftAlt) && Player.GetMousePosition(Mouse.X, Mouse.Y);
	if (bAlt && bTurning)
	{
		TargetYaw = FRotator::NormalizeAxis(TargetYaw + (Mouse.X - LastMouse.X) * FreeTurnSpeed);
	}
	bTurning = bAlt;
	LastMouse = Mouse;
}

float URTSCameraComponent::GroundHeight(const FVector& At) const
{
	// Only the terrain counts, so the view does not hop over roofs and heads.
	TArray<FHitResult> Hits;
	GetWorld()->LineTraceMultiByObjectType(Hits, FVector(At.X, At.Y, 50000.f), FVector(At.X, At.Y, -50000.f),
		FCollisionObjectQueryParams(ECC_WorldStatic));
	for (const FHitResult& Hit : Hits)
	{
		if (Cast<ALandscapeProxy>(Hit.GetActor()))
		{
			return Hit.ImpactPoint.Z;
		}
	}
	return At.Z;
}

void URTSCameraComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction)
{
	Super::TickComponent(DeltaTime, TickType, TickFunction);
	APawn* Pawn = Cast<APawn>(GetOwner());
	APlayerController* Player = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
	if (!Player || !Camera || !Presets.IsValidIndex(Preset))
	{
		return;
	}
	ReadKeys(*Player);

	const FRTSCameraPreset& View = Presets[Preset];
	Yaw = FRotator::NormalizeAxis(Yaw + FMath::FInterpTo(0.f, FMath::FindDeltaAngleDegrees(Yaw, TargetYaw), DeltaTime, Smoothing));
	Pitch = FMath::FInterpTo(Pitch, View.Pitch, DeltaTime, Smoothing);
	Fov = FMath::FInterpTo(Fov, View.Fov, DeltaTime, Smoothing);
	Width = FMath::FInterpTo(Width, Camera->OrthoWidth, DeltaTime, Smoothing);

	FVector Focus = Pawn->GetActorLocation();
	FocusZ = FMath::FInterpTo(FocusZ, GroundHeight(Focus), DeltaTime, Smoothing);
	Focus.Z = FocusZ;

	// An ortho picture ignores the distance, but the LODs follow it.
	const float Distance = View.bOrthographic ? Width * 4.f : RTSCamera::DistanceForWidth(Width, Fov);
	Camera->SetProjectionMode(View.bOrthographic ? ECameraProjectionMode::Orthographic : ECameraProjectionMode::Perspective);
	Camera->SetFieldOfView(Fov);
	Camera->SetWorldLocationAndRotation(RTSCamera::LocationFor(Focus, Pitch, Yaw, Distance), FRotator(Pitch, Yaw, 0.f));

	// The sample pans along the diagonal of the control rotation.
	Player->SetControlRotation(FRotator(0.f, Yaw - 45.f, 0.f));
}
