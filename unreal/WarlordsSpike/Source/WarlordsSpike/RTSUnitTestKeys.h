#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "RTSUnitTestKeys.generated.h"

class URTSUnitClips;

/**
 * Keys to look at a unit's animations before the game has combat (T180). They
 * go to the selected units, or to all when none is selected:
 *   1  attack, again and again, until 1 is pressed again or the unit moves
 *   2  die, lie two seconds, get up and stand; without a clip to
 *      get up, they just stand again
 */
UCLASS()
class WARLORDSSPIKE_API URTSUnitTestKeys : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Starts the attack, or ends it. */
	void Attack(URTSUnitClips& Unit);
	void Die(URTSUnitClips& Unit);

	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	enum class EStep : uint8 { Attacking, Dying, Rising };

	struct FUnit
	{
		TWeakObjectPtr<URTSUnitClips> Clips;
		EStep Step = EStep::Attacking;
		float Time = 0.f; // in this step; below zero while the unit waits its turn
	};

	void Start(URTSUnitClips& Unit, EStep Step);
	/** Returns false when the unit is done. */
	bool Advance(FUnit& Unit, float DeltaTime);
	void ReadKeys();

	TArray<FUnit> Units;
};
