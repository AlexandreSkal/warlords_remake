#pragma once

#include "Components/ActorComponent.h"
#include "CoreMinimal.h"
#include "RTSUnitClips.generated.h"

class UAnimSequence;

/**
 * Put on a unit to have it drawn and animated on the GPU with its army
 * (URTSUnitRenderer) and moved cheaply (URTSUnitMovement). A unit without it,
 * such as a hero, keeps its own skeleton and the engine's movement. scripts/ue/gpu_units.py adds and fills it.
 */
UCLASS(ClassGroup = RTS, meta = (BlueprintSpawnableComponent))
class WARLORDSSPIKE_API URTSUnitClips : public UActorComponent
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> Idle;
	/** How the unit moves: a walk or a run. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> Move;
	/** Ground speed in cm/s at which the feet of Move do not slide. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit", meta = (ClampMin = "1")) float MoveSpeed = 200.f;

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
};
