#pragma once

#include "Components/ActorComponent.h"
#include "CoreMinimal.h"
#include "RTSCameraComponent.generated.h"

class APlayerController;
class SWidget;
class UCameraComponent;
class UDirectionalLightComponent;
class URTSSelectionRings;
namespace RTSSelection { struct FMark; }

/** One way to look at the battlefield. */
USTRUCT(BlueprintType)
struct FRTSCameraPreset
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") FName Name;
	/** Degrees; negative looks down. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") float Pitch = -38.f;
	/** Horizontal field of view. 54 is about 32 vertical on a 16:9 screen. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") float Fov = 54.f;
};

/**
 * Drives the camera of its pawn: perspective, a preset pitch and FOV, and
 * rotation around the point on the ground the player looks at.
 *
 * The Strategy sample keeps the zoom as the camera's ortho width, so that
 * stays the source of the zoom: the width of ground seen at the centre.
 *
 * Keys follow Age of Empires IV: [ and ] turn 45 degrees (numpad 4 and 6
 * too), Alt + mouse turns freely, Backspace faces home. The list at the top
 * right picks a preset, and so do the keys 9 and 0.
 */
UCLASS(ClassGroup = (Warlords), meta = (BlueprintSpawnableComponent))
class WARLORDSSPIKE_API URTSCameraComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	URTSCameraComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") TArray<FRTSCameraPreset> Presets;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") int32 StartPreset = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") float HomeYaw = 135.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") float YawStep = 45.f;
	/** Degrees per pixel while Alt is held. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") float FreeTurnSpeed = 0.25f;
	/** How fast the picture follows a change; higher is snappier. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") float Smoothing = 10.f;

	/** Light on the side of the units that faces the player; 0 turns it off. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Camera") float UnitLightIntensity = 3.f;
	/** How much of it is left, as at night. */
	float UnitLightShare = 1.f;

	UFUNCTION(BlueprintCallable, Category = "RTS Camera") void SetPreset(int32 Index);
	UFUNCTION(BlueprintCallable, Category = "RTS Camera") void Turn(int32 Direction);
	UFUNCTION(BlueprintCallable, Category = "RTS Camera") void ResetTurn();
	static TArray<AActor*> SelectedUnits(const APlayerController& Player);
	/** What to draw on the ground: the units the player sees, each with the colour of its side, and all that is selected (T722). */
	static TArray<RTSSelection::FMark> Marks(const APlayerController& Player);

	UFUNCTION(BlueprintPure, Category = "RTS Camera") int32 GetPreset() const { return Preset; }
	UFUNCTION(BlueprintPure, Category = "RTS Camera") float GetYaw() const { return Yaw; }

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction) override;

private:
	void ReadKeys(APlayerController& Player);
	float GroundHeight(const FVector& At) const;
	FText PresetLabel(int32 Index) const;
	void AddPresetList();
	/** Unit light, for units now and later, and selection rings. */
	void PrepareUnits();
	void ShowSelection(const APlayerController& Player, const FVector& Focus);

	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	UPROPERTY() TObjectPtr<UDirectionalLightComponent> UnitLight;
	UPROPERTY() TObjectPtr<URTSSelectionRings> SelectionRings;
	FDelegateHandle SpawnHandle;
	int32 Preset = 1;
	float Yaw = 135.f;
	float TargetYaw = 135.f;
	float Width = 3000.f;
	float Pitch = -38.f;
	float Fov = 54.f;
	float FocusZ = 0.f;
	FVector2D LastMouse = FVector2D::ZeroVector;
	bool bTurning = false;
	TArray<TSharedPtr<int32>> PresetItems;
	TSharedPtr<SWidget> PresetList;
};
