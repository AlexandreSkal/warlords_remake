#pragma once

#include "CoreMinimal.h"
#include "Engine/Scene.h"
#include "Subsystems/WorldSubsystem.h"
#include "RTSLook.generated.h"

class APostProcessVolume;

/** Light, grade and material colours that change the whole picture at once. */
struct FRTSLook
{
	FString Name;
	/** From the home camera: yaw 90 shines to the right of the screen. */
	FRotator Sun = FRotator::ZeroRotator;
	float SunIntensity = 0.f;
	FLinearColor SunColor = FLinearColor::White;
	float SunAngle = 0.f;
	float SkyIntensity = 0.f;
	FLinearColor SkyColor = FLinearColor::White;
	float UnitLight = 0.f;
	FPostProcessSettings Grade;
	/** Values of the material parameter collection MPC_Look. */
	TMap<FName, FLinearColor> Materials;
};

namespace RTSLook
{
	/** Reads looks.json. On a mistake returns false and says what is wrong. */
	WARLORDSSPIKE_API bool Parse(const FString& Json, TArray<FRTSLook>& Looks, FString& Error);
	WARLORDSSPIKE_API FString File();
}

/**
 * Switches between the look of the level (0) and those of unreal/looks/looks.json
 * (1, 2, ...), with the key L or the console command `warlords.Look <n>` (T200).
 * The level itself is not changed: 0 puts back everything as it was.
 */
UCLASS()
class WARLORDSSPIKE_API URTSLookSwitch : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Reads the file again, so a look can be tuned while playing. */
	void Show(int32 Index);
	void Next() { Show(Current + 1); }
	int32 GetCurrent() const { return Current; }

	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	FRTSLook Read() const;
	void Apply(const FRTSLook& Look, bool bGrade);

	TOptional<FRTSLook> Level; // as it was before the first switch
	UPROPERTY() TObjectPtr<APostProcessVolume> Volume;
	int32 Current = 0;
};
