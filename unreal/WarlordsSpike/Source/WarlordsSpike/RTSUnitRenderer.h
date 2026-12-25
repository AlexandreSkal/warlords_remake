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
	};

	void Show(FUnit& Unit);
	void Hide(FUnit& Unit);
	void Animate(FUnit& Unit, float Blend, float DeltaTime);
	/** Army: where units that walk there truly are, or null. */
	void Move(FUnit& Unit, const class URTSUnitMovement* Army);
	/** Whether its own meshes draw it, which the movement has to know. */
	void Tell(const FUnit& Unit) const;
	void Dye(const FUnit& Unit);
	void MarkSeen() const;
	FRTSUnitBatch* FindOrAddBatch(USkeletalMeshComponent& Own, UAnimSequence& First);

	UPROPERTY(Transient) TMap<TObjectPtr<USkeletalMesh>, FRTSUnitBatch> Batches;
	UPROPERTY(Transient) TObjectPtr<AActor> Host;
	TArray<FUnit> Units;
	bool bOnGpu = true;
};
