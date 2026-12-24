#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "RTSUnitMovement.generated.h"

class ACharacter;

namespace RTSUnitSpacing
{
	/** A unit seen from above. */
	struct FBody
	{
		FVector2D At = FVector2D::ZeroVector;
		FVector2D Velocity = FVector2D::ZeroVector;
		float Radius = 0.f;
	};

	/**
	 * How far each body steps aside in DeltaTime: out of the bodies it stands
	 * in, and past those it is about to walk into. Order matches Bodies.
	 */
	WARLORDSSPIKE_API TArray<FVector2D> Steps(TConstArrayView<FBody> Bodies, float DeltaTime);
}

/**
 * Moves the units of an army cheaply. The engine's character movement sweeps a
 * capsule against the whole world several times a frame for each unit; here a
 * unit follows the nav mesh, which already leaves out walls and water, and
 * units keep apart by RTSUnitSpacing. The console variable
 * warlords.LightMovement 0 puts the engine's way back.
 */
UCLASS()
class WARLORDSSPIKE_API URTSUnitMovement : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	void Add(ACharacter& Unit);
	void Remove(ACharacter& Unit);

	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	struct FUnit
	{
		TWeakObjectPtr<ACharacter> Character;
		TArray<TWeakObjectPtr<UPrimitiveComponent>> Overlapping; // told the engine of overlaps before
	};

	void SetLight(FUnit& Unit, bool bOn);

	TArray<FUnit> Units;
	bool bLight = true;
};
