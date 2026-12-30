#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarExperience.generated.h"

class UWarBody;
class UWarMatch;
class UWarUnit;

/** It has reached this level just now. */
DECLARE_MULTICAST_DELEGATE_OneParam(FWarOnLevel, const UWarUnit&);

/** Units learn from what they kill and gain levels (content/mechanics/unit-experience.json). */
UCLASS()
class WARLORDSSPIKE_API UWarExperience : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	FWarOnLevel OnLevel;

	/** Heroes and titans do not level in a match. */
	static bool Learns(const UWarUnit& Unit);
	/** Points for its end. */
	static int32 Worth(const UWarBody& Killed);
	/** Points at which its next level begins; 0 when it has the last, or does not learn. */
	static int32 Next(const UWarUnit& Unit);
	/** Adds points and the levels they reach. */
	void Give(UWarUnit& Unit, int32 Points) const;
	/** Points of a new unit of the side, by the Training skill of its hero. */
	int32 Start(int32 Side) const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
};
