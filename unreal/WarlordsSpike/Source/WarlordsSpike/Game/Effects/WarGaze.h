#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarGaze.generated.h"

class UWarBody;
class UWarCombat;
class UWarEffects;
class UWarMissiles;
class UWarStones;
struct FWarShot;

/**
 * The look that turns to stone, to look at (T676): the Titan of the Orcs and the Basilisk. While it winds up both eyes of the beast
 * flare red; its shot is a narrow pale streak from the eyes to where the shot is now, with stone dust that drifts out of it, and
 * chips fly where it strikes. Who dies of it falls apart in UWarStones. The rules fly it as any magic; this only listens to them.
 */
UCLASS()
class WARLORDSSPIKE_API UWarGaze : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Beasts whose eyes flare now, before the shot. */
	int32 Flaring() const { return Eyes.Num(); }
	/** Streaks between eyes and target. */
	int32 Streaks() const { return Looks.Num(); }

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	struct FEyes { TWeakObjectPtr<const UWarBody> By; double Due = 0.0; FVector2f Thrown = FVector2f::ZeroVector; float Owed = 0.f; };
	struct FLook { uint32 Shot = 0; FVector From, Front; double Ends = 0.0; float Size = 1.f, Aside = 0.f, Owed = 0.f; };

	double Now() const;
	void WindUp(const UWarBody& By, const UWarBody& Target, float Seconds);
	void Started(const FWarShot& Shot);
	void Ended(const FWarShot& Shot, const FVector& At);
	/** The red light of both eyes for a moment. */
	void Flare(const FVector& Middle, const FVector& Way, float Aside, float Strength, float Size);

	UPROPERTY(Transient) TObjectPtr<UWarCombat> Combat;
	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<UWarEffects> Effects;
	UPROPERTY(Transient) TObjectPtr<UWarStones> Stones;
	TArray<FEyes> Eyes;
	TArray<FLook> Looks;
};
