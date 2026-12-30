#pragma once

#include "CoreMinimal.h"
#include "Game/Buildings/WarWallLook.h"
#include "GameFramework/Actor.h"
#include "WarBuildingLook.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
struct FWarBuildingPlan;

/**
 * A building without a model yet: a few plain shapes, another outline for each type. It rises with the work.
 * A piece of a wall too, which is put together from the models of the walls when they are here (T592).
 */
UCLASS()
class WARLORDSSPIKE_API AWarPlainBuilding : public AActor
{
	GENERATED_BODY()

public:
	AWarPlainBuilding();
	/** Look: of a piece of a wall. */
	void Show(FName Type, const FWarBuildingPlan& Plan, const FLinearColor& Colour, float Built, const FWarWallLook& Look = FWarWallLook());
	const FWarWallLook& Look() const { return Made; }
	bool HasModel() const { return bModel; }

private:
	/** False without the models. */
	bool ShowWall(const FWarBuildingPlan& Plan, const FLinearColor& Colour, float Built, const FWarWallLook& Look);
	void Clear();

	/** Its height is the share that stands. */
	UPROPERTY() TObjectPtr<USceneComponent> Rising;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Coloured;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Parts;
	FWarWallLook Made;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Door; // of a gate that is shut
	bool bMade = false;
	bool bModel = false;
	bool bWhole = false; // the model shown is the finished one
};

namespace WarBuildingLook
{
	/** /Game/Warlords/<Name>/BP_<Name>, as import_building.py and import_mine.py make it, or null. */
	WARLORDSSPIKE_API UClass* ModelOf(const FString& Name);
	/** The folder and the model of a building by its name in content/balance/: without spaces and apostrophes, Shaman's Hut is ShamansHut. */
	WARLORDSSPIKE_API FString AssetName(const FString& Name);
	/** The style the bases of a race wear in the game: `gameStyle` in content/art/<race>/style.json (T419), or none. */
	WARLORDSSPIKE_API FName StyleOf(FName Race);
	/**
	 * The model named as the building in content/balance/ (AssetName), or AWarPlainBuilding. A level and a style may
	 * have their own: BP_Citadel3Wbc2, else a lower level of that style, else the same without the style, as BP_Citadel.
	 */
	WARLORDSSPIKE_API UClass* ClassOf(FName Type, int32 Level, FName Style);
	/** In the style of its race. */
	WARLORDSSPIKE_API UClass* ClassOf(FName Type, int32 Level = 1);
	/** A mesh on an actor, still to be placed and registered: only the mouse finds it. */
	WARLORDSSPIKE_API UStaticMeshComponent* Piece(AActor& Actor, USceneComponent& On, UStaticMesh& Mesh);
	/** A plain shape on an actor: only the mouse finds it. Its origin is the middle of its foot. */
	WARLORDSSPIKE_API UStaticMeshComponent* Part(AActor& Actor, USceneComponent& On, const TCHAR* Shape, const FVector& Foot, const FVector& Size, const FLinearColor& Colour);
	/** Invisible walls over the solid cells; units and their paths go round them. */
	WARLORDSSPIKE_API void Block(AActor& Actor, const FWarBuildingPlan& Plan);
	/** The walls of a piece lie as it is seen: turned and longer for a section aslant. */
	WARLORDSSPIKE_API void Lay(AActor& Piece, const FWarBuildingPlan& Plan, EWarWallShape Shape);
	/** Lets units of a side through a gate and keeps the others out; 0: nobody passes. */
	WARLORDSSPIKE_API void Open(AActor& Gate, int32 Side);
	/** Two flags beside the front of a model whose own banners are small from far above. */
	WARLORDSSPIKE_API TArray<UStaticMeshComponent*> Flags(AActor& Actor, const FWarBuildingPlan& Plan, const FLinearColor& Colour);
	/** The picture of a building that is no more, for one who did not see it fall. Nothing touches it and it is no body of the match. */
	WARLORDSSPIKE_API AActor* Ghost(const AActor& Of, FName Type, const FLinearColor& Colour, float Built);
	/** The finished building a player is about to place, see-through (T569): seen by him alone, and in nobody's way. Null without M_Placing. */
	WARLORDSSPIKE_API AActor* InHand(UWorld& World, FName Type, const FLinearColor& Colour);
	/** Whether it can be built where it is now; if not it is red. */
	WARLORDSSPIKE_API void ShowFree(AActor& InHand, bool bFree);
	/** Takes the walls and the building away and leaves its rubble, which blocks nothing. */
	WARLORDSSPIKE_API void Fall(AActor& Actor, const FWarBuildingPlan& Plan);
}
