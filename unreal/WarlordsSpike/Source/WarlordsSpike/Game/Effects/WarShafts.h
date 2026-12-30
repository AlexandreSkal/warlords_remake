#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarShafts.generated.h"

class UInstancedStaticMeshComponent;
class UWarBody;
class UWarEffects;
class UWarMatch;
class UWarMissiles;
struct FWarShot;

/**
 * Arrows and bolts to look at (T611): those in the air, and those that missed and stay in the
 * ground or in a building for a while. It only listens to the match. The numbers are `shafts`
 * in content/effects/settings.json; the shapes are made by scripts/blender/make_arrows.py.
 */
UCLASS()
class WARLORDSSPIKE_API UWarShafts : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	static bool IsShaft(FName MissileKind);
	/** Those that still stick somewhere. */
	int32 Stuck() const;
	/** Seconds of its way until it is seen to strike. The rules look only once in a step and find it up to a step too far. */
	static float SeenToStrike(const FWarShot& Shot);
	/** How long it is drawn, in cm. */
	float LengthOf(const FWarShot& Shot) const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	/** Its shapes are loaded before the first shot, or that one would hold the game for 30 ms. */
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	struct FLook { FName Mesh; float Length = 100.f; };
	struct FStuck { TWeakObjectPtr<UWarBody> In; bool bOwned = false; double Ends = 0.0; };
	/** One in the air: written when it leaves and when it ends, flown by its material. */
	struct FFlight { FName Mesh; int32 Index = 0; double Born = 0.0; };
	/** One shape: a pool for the air and one for those that stick. */
	struct FQuiver { UInstancedStaticMeshComponent* Air = nullptr; UInstancedStaticMeshComponent* Held = nullptr; TArray<FStuck> Stuck; int32 Next = 0; int32 NextAir = 0; };

	const FLook& LookOf(const FWarShot& Shot) const;
	FQuiver& Quiver(FName Mesh);
	UInstancedStaticMeshComponent* Pool(FName Mesh, const TCHAR* Material, int32 Most, int32 Numbers);
	void Fly(const FWarShot& Shot);
	FLinearColor Feathers(const FWarShot& Shot) const;
	void Ended(const FWarShot& Shot, const FVector& At);
	void Stick(const FWarShot& Shot, const FVector& Tip, const FVector& Way, UWarBody* In, double Born);
	/** The building is gone, and what stuck in it. */
	void Died(UWarBody& Body, UWarBody* By);

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<UWarEffects> Effects;
	UPROPERTY(Transient) TObjectPtr<AActor> Host; // keeps the pools alive
	TMap<FName, FQuiver> Quivers;
	TMap<uint32, FFlight> Flying; // by the shot
	TMap<FName, FLook> LookOfKind, LookOfShooter;
	int32 MostStuck = 0;
	float StuckSeconds = 0.f;
};
