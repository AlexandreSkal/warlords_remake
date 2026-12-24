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
 *
 * A unit that stands sleeps: the engine no longer visits it, its movement
 * component, its controller and its path follower in every frame, which is
 * most of what an army at rest or in a fight costs. It wakes when it is asked
 * to walk, pushed, moved from outside or changes its way of moving.
 * warlords.SleepingUnits 0 keeps all awake.
 */
UCLASS()
class WARLORDSSPIKE_API URTSUnitMovement : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	void Add(ACharacter& Unit);
	void Remove(ACharacter& Unit);
	bool IsAsleep(const ACharacter& Unit) const;
	/** How many sleep now. */
	int32 Asleep() const { return Sleeping; }

	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	struct FUnit
	{
		TWeakObjectPtr<ACharacter> Character;
		TArray<TWeakObjectPtr<UPrimitiveComponent>> Overlapping; // told the engine of overlaps before

		// Asleep
		float Stood = 0.f;                         // seconds at rest
		bool bAsleep = false;
		FVector Lay = FVector::ZeroVector;         // where it fell asleep
		uint8 Mode = 0;                            // and its way of moving then
		TWeakObjectPtr<AController> Mind;          // whose ticks were stopped with its own
		bool bTicked[4] = {};                      // unit, movement, mind, path follower: as they were
	};

	void SetLight(FUnit& Unit, bool bOn);
	void SetAsleep(FUnit& Unit, bool bOn);
	/** Whether something has happened to a sleeping unit that the engine must see to. */
	static bool IsCalled(const FUnit& Unit);
	static bool IsAtRest(const ACharacter& Character);

	TArray<FUnit> Units;
	bool bLight = true;
	int32 Sleeping = 0;
};
