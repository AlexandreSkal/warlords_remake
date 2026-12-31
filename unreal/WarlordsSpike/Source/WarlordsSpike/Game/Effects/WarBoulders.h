#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarBoulders.generated.h"

class UInstancedStaticMeshComponent;
class UWarEffects;
class UWarMissiles;
struct FWarShot;

/**
 * The boulder a Troll throws, to look at (T679): the one he holds, turning on its way with a thin tail of dust. Where it strikes
 * it knocks up dust and earth, no wider than the one it hits, drops, rolls a little, lies and sinks into the ground.
 * Who throws one is in `boulders` of content/effects/settings.json. It only listens to the match and changes nothing.
 */
UCLASS()
class WARLORDSSPIKE_API UWarBoulders : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Its shooter throws a boulder, so nobody else draws this shot. */
	bool Draws(const FWarShot& Shot) const;
	/** Where it is seen after Time. As the rules fly it, but one from a tower goes over its rim first and falls outside its wall (T690). */
	FVector Drawn(const FWarShot& Shot, float Time) const;
	/** Those in the air and on the ground. */
	int32 Seen() const;
	/** How deep two on the ground are in each other, cm; 0 when they only touch. */
	float Overlap() const;
	/** How far from the ground the last one that missed was when its dust rose, cm; -1 when none has. */
	float Landed() const { return LandedAt; }

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	/** The mesh is loaded before the first throw, or that one would hold the game. */
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	enum class EState : uint8 { None, Flies, Falls, Lies };
	/** What a boulder thrown from the top of a building has to clear, cm from its middle and over its foot. */
	struct FRim
	{
		float Out = 0.f, Up = 0.f;    // here it is past all that sticks out, and over it
		float Under = 0.f, Wall = 0.f; // below Under nothing sticks out, and it may come as close as Wall
	};
	struct FBoulder
	{
		EState State = EState::None;
		uint32 Shot = 0;                                             // while it flies
		FVector At = FVector::ZeroVector, Speed = FVector::ZeroVector; // cm, cm/s
		FQuat Turn = FQuat::Identity;
		float Size = 55.f;                                           // cm across
		double Since = 0.0;                                          // seconds of the world when State began
		bool bSinks = false;
		float Seen = 0.f;     // seconds of its way, while it flies
		float Blow = 0.65f;   // how much dust and earth when it comes to the ground
		bool bMissed = false; // it hit nobody and has not come to the ground yet
	};

	void Ended(const FWarShot& Shot, const FVector& At);
	int32 Free();
	/** Those on the ground do not go through each other: the one that comes pushes the other aside. False when it touched none. */
	bool Part(int32 Index);
	void Show(int32 Index, bool bHidden, float Sunk = 0.f);
	void Roll(FBoulder& One, float DeltaTime);
	/** The rim it has to clear on this throw; null when it does by itself, or has none. */
	const FRim* RimOf(const FWarShot& Shot) const;
	/** The dirt that hangs on it in the air, on the way from Was. */
	void Trail(const FBoulder& One, const FVector& Was);
	/** The same along the way it is drawn, which bends: straight from frame to frame it would cut through a rim. */
	void Trail(FBoulder& One, const FVector& Was, const FWarShot& Shot, float Before);
	float GroundAt(const FVector& At) const;
	/** The earth it presses up as it begins to sink. */
	void Rim(const FBoulder& One);
	/** Dust and earth thrown up at At and back along Way; Size 1 is a blow on somebody. */
	void Knock(const FVector& At, const FVector& Way, float Size);

	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<UWarEffects> Effects;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Look;
	TMap<FName, float> SizeOf; // by the shooter, cm
	TMap<FName, FRim> Rims; // by the building
	TArray<FBoulder> Boulders; // one for each instance
	float LiesFor = 0.f, SinksFor = 0.f, LandedAt = -1.f;
};
