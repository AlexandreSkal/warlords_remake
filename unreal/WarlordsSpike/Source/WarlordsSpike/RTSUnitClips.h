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
	/** How the unit moves; with MoveFast, the slower of the two ways. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> Move;
	/** Ground speed in cm/s at which the feet of Move do not slide. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit", meta = (ClampMin = "1")) float MoveSpeed = 200.f;
	/** The faster way to move, for speeds nearer to MoveFastSpeed than to MoveSpeed. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> MoveFast;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit", meta = (ClampMin = "1")) float MoveFastSpeed = 400.f;

	/**
	 * Where the wheels of a machine touch the ground, cm from its middle, front to +X. With them it is drawn leaning with
	 * the ground (T452); without, a unit stands upright on any slope, as men do.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TArray<FVector2D> Wheels;

	/**
	 * Where the body lies once Death has played, cm from its middle, front to +X. With them it sinks to the ground leaning as the
	 * ground does, so that no arm or weapon of a large one ends inside a rise (T678); without, it stays level.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TArray<FVector2D> Lies;

	/**
	 * Of one that flies: cm its body is drawn over the height its clips give it (T719). It comes down to that height at the middle of
	 * each Attack, where the blow lands, and for good in Death, whose clip ends on the ground.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit", meta = (ClampMin = "0")) float Lift = 0.f;

	/** Played once now and then while standing. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> IdleExtra;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> Attack;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> Death;
	/** Plays on and on while the unit converts: a hero or general waves his standard or weapon (T608). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> Convert;
	/** From the last pose of Death to standing. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> GetUp;

	/** What game code makes the unit play over everything else; null: as it stands or moves. */
	UPROPERTY(Transient, BlueprintReadWrite, Category = "RTS Unit") TObjectPtr<UAnimSequence> Action;
	/** Otherwise Action stays on its last frame. */
	UPROPERTY(Transient, BlueprintReadWrite, Category = "RTS Unit") bool bActionLoops = false;
	/** How fast Action plays. */
	float ActionRate = 1.f;
	/** A new number plays the same Action again from its start. */
	int32 ActionTimes = 0;
	/** Not drawn, because the player at this screen does not see it (UWarSight). */
	bool bUnseen = false;

	/** The colour its team cloth is dyed, linear. Keep the first value as TEAM in scripts/ue/import_light_unit.py. */
	void SetCloth(const FLinearColor& Colour);
	const FLinearColor& GetCloth() const { return Cloth; }

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	FLinearColor Cloth = FLinearColor(0.017f, 0.030f, 0.054f);
};
