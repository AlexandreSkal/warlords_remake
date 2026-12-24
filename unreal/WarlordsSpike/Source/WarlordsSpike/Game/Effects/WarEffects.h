#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarEffects.generated.h"

class UInstancedStaticMeshComponent;
class UWarBody;
class UWarMatch;
class UWarMissiles;
struct FWarShot;

/** What a puff is made of; M_FxPuff draws each its own way. */
enum class EWarPuff : uint8 { Fire, Smoke, Dust, Blood, Spark };

/** What lies on the ground; M_FxStain draws each its own way. */
enum class EWarStain : uint8 { Blood, Scorch, Dent, Light };

/** One puff as it is born. The graphics card does the rest until it is gone. */
struct FWarPuff
{
	EWarPuff Kind = EWarPuff::Smoke;
	FVector At = FVector::ZeroVector;
	FVector Speed = FVector::ZeroVector; // cm/s
	float Falls = 0.f;                   // cm/s2; below 0 it rises
	float Seconds = 1.f;
	float Size = 50.f;                   // cm across when it is born
	float Grown = 100.f;                 // and at its end
	float Strength = 1.f;
	float Age = 0.f;                     // seconds it has lived already, for a steady stream
};

/**
 * Blood, fire, dust and marks on the ground (T280). It only listens to the
 * match and never changes it. Puffs and stains are instances of two meshes:
 * one draw call each, born on the CPU and moved by their material. A full
 * pool gives the place of its oldest to the next one.
 */
UCLASS()
class WARLORDSSPIKE_API UWarEffects : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** A stain that is still to be seen. */
	int32 Stains(EWarStain Kind) const;

	void Puff(const FWarPuff& New);
	/** Radius in cm; it spreads for Spreads seconds. Seconds 0: as long as the settings say. */
	void Stain(EWarStain Kind, const FVector& At, float Radius, float Strength = 1.f, float Spreads = 0.f, float Seconds = 0.f);

	/** Drops that fly along Way, 0 to 1 strong. */
	void Bleed(const FVector& At, const FVector& Way, float Strength);
	/** Where a ball of fire bursts. */
	void Blaze(const FVector& At, float Size = 1.f);
	/** Where a stone comes down. */
	void Thud(const FVector& At, float Size = 1.f);
	/** Fire poured from a mouth onto the ground, which goes from To to End. Only to be seen. */
	void Breathe(const FVector& From, const FVector& To, const FVector& End, float Seconds);
	/** Sets a body alight for so long. Only to be seen. */
	void Burn(UWarBody& Body, float Seconds);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	struct FLying { EWarStain Kind; double Ends = 0.0; };
	struct FBreath { FVector From, To, End; double Began = 0.0; float Seconds = 0.f; float Owed = 0.f; float Marked = 0.f; };
	struct FBurning { TWeakObjectPtr<UWarBody> Body; double Ends = 0.0; float Owed = 0.f; };

	void Hurt(UWarBody& Body, float Amount, UWarBody* By);
	void Died(UWarBody& Body, UWarBody* By);
	void Ended(const FWarShot& Shot, const FVector& At);
	bool Bleeds(const UWarBody& Body) const;
	UInstancedStaticMeshComponent* Pool(const TCHAR* Material, const TCHAR* Shape, int32 Most, int32 Numbers);
	double Now() const;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Puffs;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Marks;
	TArray<FLying> Lying;
	TArray<FBreath> Breaths;
	TArray<FBurning> Fires;
	TSet<FName> DryTags, DryRaces, DryUnits;
	int32 NextPuff = 0, NextStain = 0, MostStains = 0;
	float StainSeconds = 0.f, FadeSeconds = 0.f;
};
