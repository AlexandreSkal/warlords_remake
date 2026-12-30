#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarThrown.generated.h"

class UInstancedStaticMeshComponent;
class UWarEffects;
class UWarMatch;
class UWarMissiles;
struct FWarShot;

/**
 * Those who are shot out of a machine, to look at: the goblin of the Gobshooter (T675). He flies head over heels, strikes,
 * lies there for a while and sinks into the ground. It only listens to the match. The numbers are `thrown` in
 * content/effects/settings.json; the shape is made by scripts/blender/make_goblin.py. One instance for all of it, written
 * when he leaves and when it ends, moved by M_FxThrown.
 */
UCLASS()
class WARLORDSSPIKE_API UWarThrown : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	bool IsThrown(FName MissileKind) const { return Looks.Contains(MissileKind); }
	/** In the air now. */
	int32 Flying() const { return InAir.Num(); }
	/** On the ground, not yet gone. */
	int32 Lying() const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	/** The shapes are loaded before the first of them, or that one would hold the game. */
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	struct FLook { FName Mesh; float Turns = 1.f; float Flat = 25.f; FVector2f Wheels = FVector2f::ZeroVector; UInstancedStaticMeshComponent* Pool = nullptr; int32 Next = 0; TArray<double> Gone; };
	struct FFlight { FName Kind; int32 Index = 0; double Born = 0.0; int32 Wisps = 0; };

	void Fly(const FWarShot& Shot);
	void Ended(const FWarShot& Shot, const FVector& At);
	/** Writes one instance: his way, and where he comes to lie. */
	void Write(FLook& Look, int32 Index, const FWarShot& Shot, double Born, double Ends, double Gone, const FVector& Rest);

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<UWarMissiles> Missiles;
	UPROPERTY(Transient) TObjectPtr<UWarEffects> Effects;
	UPROPERTY(Transient) TObjectPtr<AActor> Host; // keeps the pools alive
	TMap<FName, FLook> Looks; // by the kind of missile
	TMap<uint32, FFlight> InAir; // by the shot
	TArray<TPair<double, FVector>> Strikes; // when he is seen to strike and where: the rules are a little ahead of the eye
	int32 Most = 0;
	float Seconds = 0.f;
};
