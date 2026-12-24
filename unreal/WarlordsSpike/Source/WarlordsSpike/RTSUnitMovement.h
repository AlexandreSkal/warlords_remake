#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "RTSUnitMovement.generated.h"

class ACharacter;

/** What became of a way asked from URTSUnitMovement::Walk. */
enum class ERTSWalk : uint8
{
	Walking,
	NoWay,     // nothing leads there
	NotOurs,   // this unit is moved by the engine: ask its controller
};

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
 * to walk by the engine, moved from outside or changes its way of moving, and
 * when it is pushed where no nav mesh says where it may stand (on one it
 * steps aside in its sleep).
 * warlords.SleepingUnits 0 keeps all awake.
 *
 * A unit that walks does so here as well (Walk): the nav mesh gives the way and
 * each frame takes one step along it, so the engine sleeps for it all the
 * time, not only while it stands. warlords.OwnWalking 0 gives walking back to
 * the engine's controller, path follower and character movement.
 */
UCLASS()
class WARLORDSSPIKE_API URTSUnitMovement : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	void Add(ACharacter& Unit);
	void Remove(ACharacter& Unit);
	bool IsAsleep(const ACharacter& Unit) const;

	/**
	 * Sends the unit to To, until its middle is Within cm of it, around what
	 * the nav mesh leaves out when bPaths, straight otherwise. A way that ends
	 * short of To is walked to its end.
	 */
	ERTSWalk Walk(ACharacter& Unit, const FVector& To, float Within, bool bPaths);
	void Stop(ACharacter& Unit);
	bool IsWalking(const ACharacter& Unit) const;
	/** The points still ahead of a unit that walks here; false when it does not. */
	bool Way(const ACharacter& Unit, TArray<FVector>& Points) const;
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

		// Walking here
		bool bWalks = false;
		TArray<FVector> Path;                      // at the height of its feet
		int32 Next = 0;                            // the point it walks to
		float Within = 0.f;
		FVector Mark = FVector::ZeroVector;        // where it last got on
		float Held = 0.f;                          // seconds since
		float Ground = 0.f;                        // seconds to the next look at the ground
		float Feet = 0.f;                          // height of the ground under it
		bool bNavMesh = false;                     // whether its way lies on one
		bool bStepped = false;                     // this frame: To and Yaw are where it goes
		FVector To = FVector::ZeroVector;
		float Yaw = 0.f;
	};

	void SetLight(FUnit& Unit, bool bOn);
	void SetAsleep(FUnit& Unit, bool bOn);
	/** Whether something has happened to a sleeping unit that the engine must see to. */
	static bool IsCalled(const FUnit& Unit);
	static bool IsAtRest(const ACharacter& Character);
	FUnit* Find(const ACharacter& Character);
	const FUnit* Find(const ACharacter& Character) const;
	void EndWalk(FUnit& Unit);
	/** One frame of a unit's way: where it goes, written to the actor once, after the others pushed it. */
	void Step(FUnit& Unit, float DeltaTime);
	/** The height of the ground under At, which is kept on the nav mesh; false when no nav mesh is there. */
	bool LookAtGround(FUnit& Unit, FVector& At);
	/** A unit that stands on a nav mesh steps aside without the engine; false when the engine has to. */
	bool StepAside(FUnit& Unit, const FVector2D& Step);

	TArray<FUnit> Units;
	TMap<const ACharacter*, int32> Slots; // into Units
	bool bOwnWalking = true;
	bool bLight = true;
	int32 Sleeping = 0;
};
