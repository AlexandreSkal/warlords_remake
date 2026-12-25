#pragma once

#include "CoreMinimal.h"
#include "InstanceDataTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "RTSUnitRenderer.generated.h"

class UAnimSequence;
class UAnimSequenceTransformProviderDataInstance;
class UInstancedSkinnedMeshComponent;
class URTSUnitClips;
class USkeletalMesh;
class USkeletalMeshComponent;

namespace RTSUnitAnimation
{
	/** What a unit plays. */
	struct FPlay
	{
		UAnimSequence* Clip = nullptr;
		float Rate = 1.f;
		bool bLoop = true;
	};

	/** Clips.Action first; then Action, a clip the unit's Blueprint plays once, such as an attack. Was: what it plays now. */
	WARLORDSSPIKE_API FPlay Choose(const URTSUnitClips& Clips, float Speed, const UAnimSequence* Was, UAnimSequence* Action);
}

/** All copies of one mesh (a body, a helmet, an axe), drawn as one. */
USTRUCT()
struct FRTSUnitBatch
{
	GENERATED_BODY()

	UPROPERTY() TObjectPtr<UInstancedSkinnedMeshComponent> Component;
	UPROPERTY() TObjectPtr<UAnimSequenceTransformProviderDataInstance> Animation;
	/** Position in the animation's list of sequences. */
	UPROPERTY() TMap<TObjectPtr<UAnimSequence>, int32> Sequences;
};

/**
 * Draws the units that carry URTSUnitClips. The unit's own meshes are hidden
 * and never posed; each becomes an instance whose bones the GPU works out from
 * the clip, the start time and the rate given here. The console variable
 * warlords.GpuUnits 0 puts the units' own meshes back.
 */
UCLASS()
class WARLORDSSPIKE_API URTSUnitRenderer : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	void Add(URTSUnitClips& Unit);
	void Remove(URTSUnitClips& Unit);
	/** Gives the unit's meshes the colour of its cloth; Add does it too. */
	void Dye(const URTSUnitClips& Unit);

	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Copies of Mesh drawn now. */
	int32 Num(const USkeletalMesh* Mesh) const;
	const UInstancedSkinnedMeshComponent* Drawn(const USkeletalMesh* Mesh) const;
	/** The clip Unit plays on the GPU, or null. */
	const UAnimSequence* Playing(const URTSUnitClips& Unit) const;
	/** Units whose meshes the last Tick looked at one by one: those that moved, and a few of the others in turn. */
	int32 Looked() const { return LookedAt; }

private:
	struct FPiece
	{
		TWeakObjectPtr<USkeletalMeshComponent> Own;
		TObjectKey<USkeletalMesh> Mesh;
		FPrimitiveInstanceId Instance;
		int32 Track = INDEX_NONE;
		FTransform At;
		ECollisionEnabled::Type Collision = ECollisionEnabled::NoCollision; // of Own, to put back
		bool bMoved = false;
	};

	struct FUnit
	{
		TWeakObjectPtr<URTSUnitClips> Clips;
		TArray<FPiece> Pieces; // the body first, then its gear
		TWeakObjectPtr<UAnimSequence> Clip;
		float Rate = 1.f;
		int32 ActionTimes = 0; // of Clips, when Clip began
		float ToExtra = 0.f; // seconds of standing until IdleExtra; below zero while it plays

		// Read in every frame, so kept at hand. They live as long as Clips does.
		AActor* Owner = nullptr;
		class USceneComponent* Root = nullptr;
		class UPawnMovementComponent* Legs = nullptr;
		TSharedPtr<const struct FRTSUnitPlace> Place; // where it truly is while it walks by URTSUnitMovement

		// As it was when its meshes were last looked at: while nothing of this changes, they are not.
		FVector WasAt = FVector::ZeroVector;
		FQuat WasTurned = FQuat::Identity;
		FVector WasSized = FVector::OneVector;
		bool bWasGone = false;
		bool bMoved = false; // one of its pieces moved then
	};

	void Show(FUnit& Unit);
	void Hide(FUnit& Unit);
	void Animate(FUnit& Unit, float Blend, float DeltaTime);
	/** Army: where units that walk there truly are, or null. bAll: also when the unit itself did not move. */
	void Move(FUnit& Unit, const class URTSUnitMovement* Army, bool bAll);
	/** Whether its own meshes draw it, which the movement has to know. */
	void Tell(const FUnit& Unit) const;
	void Dye(const FUnit& Unit);
	void MarkSeen() const;
	static FVector PlaceOf(const FUnit& Unit);
	FRTSUnitBatch* FindOrAddBatch(USkeletalMeshComponent& Own, UAnimSequence& First);

	UPROPERTY(Transient) TMap<TObjectPtr<USkeletalMesh>, FRTSUnitBatch> Batches;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	TArray<FUnit> Units;
	bool bOnGpu = true;
	int32 LookedAt = 0;
	uint32 Turn = 0;     // of the units that are looked at though they stand
	float SeenIn = 0.f;  // seconds to the next MarkSeen
};
