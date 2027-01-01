#include "RTSCameraComponent.h"

#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
#include "Game/WarBody.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "LandscapeProxy.h"
#include "RTSCameraMath.h"
#include "RTSSelectionRings.h"
#include "RTSUnitLight.h"
#include "Widgets/Input/SComboBox.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

URTSCameraComponent::URTSCameraComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// After the pawn has moved, and before the engine takes the camera's place
	// for this frame, which it does ahead of TG_PostUpdateWork. Any later and
	// each wheel step showed one frame from where the pawn's own zoom puts the
	// camera: a flash of sky (T163).
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
	Presets = {
		{TEXT("Low"), -32.f, 54.f},
		{TEXT("Default"), -38.f, 54.f},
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
		Camera->SetProjectionMode(ECameraProjectionMode::Perspective);
		Width = Camera->OrthoWidth;
		Pitch = Presets[Preset].Pitch;
		Fov = Presets[Preset].Fov;
	}
	AddPresetList();
	PrepareUnits();
}

void URTSCameraComponent::PrepareUnits()
{
	UnitLight = RTSUnitLight::Create(*GetOwner(), UnitLightIntensity);
	UnitLight->RegisterComponent();
	SelectionRings = Camera ? URTSSelectionRings::Create(*Camera) : nullptr;
	if (SelectionRings)
	{
		SelectionRings->MarkStrength = float(FWarCatalog::Get().Number(TEXT("team-marks"), TEXT("strength")));
	}
	const auto Prepare = [](AActor* Actor)
	{
		if (Actor && Actor->IsA<APawn>())
		{
			RTSUnitLight::AddReceiver(*Actor);
		}
	};
	for (TActorIterator<APawn> It(GetWorld()); It; ++It)
	{
		Prepare(*It);
	}
	SpawnHandle = GetWorld()->AddOnActorSpawnedHandler(FOnActorSpawned::FDelegate::CreateLambda(Prepare));
}

TArray<AActor*> URTSCameraComponent::SelectedUnits(const APlayerController& Player)
{
	if (const AWarPlayerController* War = Cast<AWarPlayerController>(&Player))
	{
		TArray<AActor*> Chosen;
		for (const TWeakObjectPtr<UWarBody>& Body : War->Selection())
		{
			if (Body.IsValid())
			{
				Chosen.Add(Body->GetOwner());
			}
		}
		return Chosen;
	}
	// The Strategy sample's controller keeps the selection in a Blueprint array.
	const FArrayProperty* Property = FindFProperty<FArrayProperty>(Player.GetClass(), TEXT("Controlled Units"));
	const FObjectProperty* Item = Property ? CastField<FObjectProperty>(Property->Inner) : nullptr;
	TArray<AActor*> Units;
	if (Item)
	{
		FScriptArrayHelper Array(Property, Property->ContainerPtrToValuePtr<void>(&Player));
		for (int32 Index = 0; Index < Array.Num(); ++Index)
		{
			Units.Add(Cast<AActor>(Item->GetObjectPropertyValue(Array.GetRawPtr(Index))));
		}
	}
	return Units;
}

TArray<RTSSelection::FMark> URTSCameraComponent::Marks(const APlayerController& Player)
{
	TArray<RTSSelection::FMark> Found;
	TSet<const AActor*> Chosen;
	for (const AActor* Each : SelectedUnits(Player))
	{
		Chosen.Add(Each);
	}
	const UWarMatch* Match = Player.GetWorld()->GetSubsystem<UWarMatch>();
	const UWarSight* Sight = Player.GetWorld()->GetSubsystem<UWarSight>();
	const AWarPlayerController* War = Cast<AWarPlayerController>(&Player);
	if (War && Match && Sight)
	{
		for (const UWarBody* Body : Match->Bodies())
		{
			if (!IsValid(Body) || !Body->IsAlive() || !Body->IsOnMap())
			{
				continue;
			}
			const bool bSelected = Chosen.Contains(Body->GetOwner());
			const AWarSide* Side = Match->Side(Body->GetSide());
			if (bSelected || (Side && Body->IsA<UWarUnit>() && Sight->Sees(War->Side, *Body)))
			{
				Found.Add({Body->GetOwner(), Side ? Side->Colour : FLinearColor::Transparent, bSelected});
				Chosen.Remove(Body->GetOwner());
			}
		}
	}
	for (const AActor* Each : Chosen) // those of the Strategy sample have no side
	{
		Found.Add({Each, FLinearColor::Transparent, true});
	}
	return Found;
}

void URTSCameraComponent::ShowSelection(const APlayerController& Player, const FVector& Focus)
{
	// At 38 degrees the far corners of the view are just over one Width away.
	SelectionRings->Show(Marks(Player), Focus, Width * 2.2f);
}

void URTSCameraComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	UGameViewportClient* Viewport = GetWorld()->GetGameViewport();
	if (Viewport && PresetList)
	{
		Viewport->RemoveViewportWidgetContent(PresetList.ToSharedRef());
	}
	PresetList.Reset();
	GetWorld()->RemoveOnActorSpawnedHandler(SpawnHandle);
	Super::EndPlay(Reason);
}

FText URTSCameraComponent::PresetLabel(int32 Index) const
{
	return Presets.IsValidIndex(Index)
		? FText::FromString(FString::Printf(TEXT("Camera %.0f\u00B0"), -Presets[Index].Pitch))
		: FText::GetEmpty();
}

void URTSCameraComponent::AddPresetList()
{
	UGameViewportClient* Viewport = GetWorld()->GetGameViewport();
	if (!Viewport || GetOwner()->IsA<AWarCameraPawn>()) // the game has it in its menu
	{
		return;
	}
	PresetItems.Reset();
	for (int32 i = 0; i < Presets.Num(); ++i)
	{
		PresetItems.Add(MakeShared<int32>(i));
	}
	const TWeakObjectPtr<URTSCameraComponent> Self(this);
	const auto Label = [Self](int32 Index) { return Self.IsValid() ? Self->PresetLabel(Index) : FText::GetEmpty(); };
	PresetList = SNew(SBox)
		.HAlign(HAlign_Right)
		.VAlign(VAlign_Top)
		.Padding(16.f)
		.Visibility(EVisibility::SelfHitTestInvisible)
		[
			SNew(SComboBox<TSharedPtr<int32>>)
			.OptionsSource(&PresetItems)
			.IsFocusable(false) // the keyboard stays with the game
			.OnGenerateWidget_Lambda([Label](TSharedPtr<int32> Item) { return SNew(STextBlock).Text(Label(*Item)).Margin(6.f); })
			.OnSelectionChanged_Lambda([Self](TSharedPtr<int32> Item, ESelectInfo::Type)
			{
				if (Item && Self.IsValid())
				{
					Self->SetPreset(*Item);
					FSlateApplication::Get().SetAllUserFocusToGameViewport();
				}
			})
			[
				// Follows the preset, so the keys 1 and 2 update it too.
				SNew(STextBlock).Text_Lambda([Self, Label] { return Label(Self.IsValid() ? Self->GetPreset() : -1); })
			]
		];
	Viewport->AddViewportWidgetContent(PresetList.ToSharedRef(), 10);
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
	const bool bGame = Player.IsA<AWarPlayerController>(); // there, digits are groups of units
	if (!bGame && Player.WasInputKeyJustPressed(EKeys::Nine)) { SetPreset(0); }
	if (!bGame && Player.WasInputKeyJustPressed(EKeys::Zero)) { SetPreset(1); }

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

	if (SelectionRings)
	{
		ShowSelection(*Player, Focus);
	}
	UnitLight->SetIntensity(UnitLightIntensity * UnitLightShare);
	UnitLight->SetWorldRotation(RTSUnitLight::Direction(Yaw));

	const float Distance = RTSCamera::DistanceForWidth(Width, Fov);
	Camera->SetFieldOfView(Fov);
	Camera->SetWorldLocationAndRotation(RTSCamera::LocationFor(Focus, Pitch, Yaw, Distance), FRotator(Pitch, Yaw, 0.f));

	// The sample pans along the diagonal of the control rotation.
	Player->SetControlRotation(FRotator(0.f, Yaw - 45.f, 0.f));
}
