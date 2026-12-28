#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RTSBuilding.generated.h"

class UPointLightComponent;
class UStaticMesh;
class UStaticMeshComponent;

/** A warm light of a building: a torch, a window. */
USTRUCT(BlueprintType)
struct FRTSBuildingLight
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	FVector Place = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	float Candelas = 20.f;

	/** The share of the work after which it burns. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	float LitFrom = 1.f;
};

/**
 * A building that goes up piece by piece (T199). One number drives it: Progress,
 * 0 is empty ground and 1 the finished house. While it grows it shows the
 * mesh of the building site, whose material reads the number; finished, it
 * shows the light mesh with its far versions.
 * In Play, key 3 builds every building again, and stops or goes on with it.
 */
UCLASS()
class WARLORDSSPIKE_API ARTSBuilding : public AActor
{
	GENERATED_BODY()

public:
	ARTSBuilding();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	TObjectPtr<UStaticMesh> Finished;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	TObjectPtr<UStaticMesh> Site;

	/** For a higher level: the work that turns the finished level below into this one (T436). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	TObjectPtr<UStaticMesh> FromBelow;

	/** What is left of it when it is destroyed (T452): its own broken walls. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	TObjectPtr<UStaticMesh> Rubble;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	TObjectPtr<UStaticMesh> SmokePuffs;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	TArray<FRTSBuildingLight> Lights;

	/** Seconds from empty ground to the finished house. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building", meta = (ClampMin = "1"))
	float BuildSeconds = 30.f;

	/** The progress at which it lies in ruins, for what comes back by itself (T381); 0 for what is built. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building", meta = (ClampMin = "0", ClampMax = "1"))
	float Ruin = 0.f;

	/** In a match two plain flags beside it tell whose it is; false for a building whose own colour is seen well enough. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Building")
	bool bStandInFlags = true;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Building", meta = (ClampMin = "0", ClampMax = "1"))
	float Progress = 1.f;

	/** How far the work for its next level is seen: 0 is the finished building it still is. */
	UPROPERTY(BlueprintReadOnly, Category = "Building")
	float Raised = 0.f;

	/** Somebody is working on it. */
	UPROPERTY(BlueprintReadWrite, Category = "Building")
	bool bBuilding = false;

	UFUNCTION(BlueprintCallable, Category = "Building")
	void SetProgress(float NewProgress);

	/** The colour of its side, linear and bright; the material darkens it to that of old cloth for the banners. */
	void SetBanners(const FLinearColor& Colour);
	const FLinearColor& GetBanners() const { return Banners; }

	/**
	 * How far, in cm of the model from its middle, its works may reach to +X, -X, +Y and -Y; 0 is without end. What
	 * would stand farther out is not shown, nor a crane that does not fit whole.
	 */
	void SetFree(const FVector4f& Reach) { Free = Reach; }
	const FVector4f& GetFree() const { return Free; }

	/** Its lamps and what glows in it. */
	void SetFire(bool bBurns);

	/**
	 * It is on its way to the look Next, Done of 1, in Seconds. Without Next, or with less done than is seen, what was
	 * raised is taken down again, twice as fast as it went up.
	 */
	void SetRaising(const ARTSBuilding* Next, float Done = 0.f, float Seconds = 1.f);

	/** Looks like another building from now on: its meshes, lights and times. */
	void Wear(const ARTSBuilding& Other);

	/** Finished: starts again from empty ground. Unfinished: stops the work, or goes on. */
	UFUNCTION(BlueprintCallable, Category = "Building")
	void ToggleBuilding();

	/** Moves the work on; Tick calls it. */
	void Work(float DeltaTime);

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaTime) override;

private:
	void Show();
	void HangLamps();

	bool bFire = true;
	FVector4f Free = FVector4f(0.f, 0.f, 0.f, 0.f);
	float RaisedTo = 0.f; // where the work stands by the rules
	float RaiseSeconds = 1.f;

	/** The work for the next level that is seen while Raised is over 0. */
	UPROPERTY(Transient)
	TObjectPtr<UStaticMesh> Raising;

	FLinearColor Banners = FLinearColor(0.05f, 0.15f, 0.8f);

	UPROPERTY(VisibleAnywhere, Category = "Building")
	TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, Category = "Building")
	TObjectPtr<UStaticMeshComponent> Smoke;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UPointLightComponent>> Lamps;
};
