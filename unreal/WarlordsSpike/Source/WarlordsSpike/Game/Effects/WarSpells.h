#pragma once

#include "CoreMinimal.h"
#include "Algo/Count.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarSpells.generated.h"

class UInstancedStaticMeshComponent;
class UWarBody;
class UWarCombat;
class UWarEffects;
class UWarMissiles;
struct FWarShot;

/**
 * The spells of the mages (T662) and of the Goblin Shaman (T680) to look at. Each begins at the mage and goes from him to whom it works on: light that flies
 * to the wounded, fire that rolls outwards, shards of ice that form round him and fly. It only listens to the match and
 * changes nothing. Light, fire and mist are puffs of UWarEffects; a shard is an instance of one mesh moved by M_FxIce.
 */
UCLASS()
class WARLORDSSPIKE_API UWarSpells : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	static bool IsIce(FName MissileKind);
	/** Shards that hang before a mage. */
	int32 Held() const { return Hanging.Num(); }
	/** Shards and splinters that are to be seen now. */
	int32 Seen() const;
	/** Lights on their way from a mage to somebody. */
	int32 Strands() const { return Threads.Num(); }
	/** Rings of fire that still roll. */
	int32 Rings() const { return Fronts.Num(); }
	/** Those with the embers of Resist Fire on them. */
	int32 Warded() const { return Kept(false); }
	/** Those who burn with the rage of Berserker. */
	int32 Raging() const { return Kept(true); }

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	/** One shard or splinter, as the numbers of M_FxIce. */
	struct FPiece
	{
		FVector At = FVector::ZeroVector, Way = FVector::ZeroVector; // cm, cm/s
		FVector Aim = FVector::ForwardVector;                        // where its point looks
		double Born = 0.0, Stops = 0.0, Gone = 0.0;
		float Falls = 0.f, Size = 60.f, Turns = 0.f, Grows = 0.f, Seed = 0.f; // cm/s2, cm long, radians a second, seconds
		bool bSplinter = false;
		FVector Place(double Time) const;
	};
	struct FHeld { TWeakObjectPtr<const UWarBody> By; int32 Index = 0; double Born = 0.0, Due = 0.0; };
	struct FThrown { int32 Index = 0; double Born = 0.0; float Owed = 0.f; };
	/** Light or shadow that flies from one place to a body, or from there Back again. */
	struct FThread
	{
		FName Spell;
		TWeakObjectPtr<const UWarBody> To;
		FVector From = FVector::ZeroVector, Bend = FVector::ZeroVector, Last = FVector::ZeroVector;
		double Born = 0.0;
		float Seconds = 0.4f, Turn = 0.f;
		bool bBack = false;
	};
	/** Fire that rolls outwards over the ground. */
	struct FFront { FVector At = FVector::ZeroVector; float Reach = 0.f, Speed = 0.f, Was = 0.f, Owed = 0.f; double Born = 0.0; TArray<float> Floors; };
	struct FWard { TWeakObjectPtr<const UWarBody> Body; float Owed = 0.f; bool bRage = false; };

	double Now() const;
	int32 Kept(bool bRage) const { return Algo::CountIf(Wards, [bRage](const FWard& Each) { return Each.bRage == bRage; }); }
	int32 Add(const FPiece& New);
	void Write(int32 Index);
	void Shatter(const FVector& At, const FVector& Way, int32 Count);
	FVector Floor(const FVector& At) const;
	/** The middle of it; Part 0 at its feet, 1 at its head. */
	static FVector On(const UWarBody& Body, float Part = 0.5f);
	static float Wide(const UWarBody& Body);
	/** The head of the staff of a mage, more or less. */
	static FVector Staff(const UWarBody& By);

	void Lift(const UWarBody& By, FName Kind, const FVector& Place, const FVector& Goal, float Rises, float Flies);
	void Cast(const UWarBody& By, FName Spell, const FVector& At, float Radius);
	void Touch(const UWarBody* By, FName Spell, UWarBody& Body);
	void Started(const FWarShot& Shot);
	void Ended(const FWarShot& Shot, const FVector& At);

	/** False when it has arrived, or there is nobody left to reach. */
	bool Fly(FThread& Each);
	void Arrive(const FThread& Each, const UWarBody& Body);
	void Mend(const UWarBody& Body);
	void Clean(const UWarBody& Body);
	void Warm(const UWarBody& Body);
	void Enrage(const UWarBody& Body);
	/** Lightning out of the sky on him. */
	void Smite(const UWarBody& Body);
	/** From now on, until it is over; once however often it is cast. */
	void Keep(const UWarBody& Body, bool bRage);
	bool Roll(FFront& Each);

	UPROPERTY(Transient) TObjectPtr<UWarCombat> Combat;
	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<UWarEffects> Effects;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Ice;
	TArray<FPiece> Pieces; // one for each instance
	TArray<FHeld> Hanging;
	TMap<uint32, FThrown> Flying; // by the shot
	TArray<FThread> Threads, Coming;
	TArray<FFront> Fronts;
	TArray<FWard> Wards;
	int32 Next = 0;
};
