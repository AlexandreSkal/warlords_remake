#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "WarStandIn.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
struct FWarSheet;

/** A plain figure for a unit whose model is not made yet. */
UCLASS()
class WARLORDSSPIKE_API AWarStandInUnit : public ACharacter
{
	GENERATED_BODY()

public:
	AWarStandInUnit();
	void Dress(const FWarSheet& Sheet, const FLinearColor& Colour);

private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Figure;
};

namespace WarStandIn
{
	/** The Blueprint named by unreal/units/<Type>.json, or AWarStandInUnit. */
	WARLORDSSPIKE_API UClass* UnitClass(FName Type);
	/** Whether that Blueprint is there, without loading it. */
	WARLORDSSPIKE_API bool HasModel(FName Type);
	/** The unit art of a body the hero of a race can have (`heroBodies` in content/art/<Race>/style.json); none when there is no such body. */
	WARLORDSSPIKE_API FName HeroBody(FName Race, FName Id);
	/** One of the engine's plain shapes: Cube, Cylinder, Cone, Sphere; 100 cm wide, origin in its middle. */
	WARLORDSSPIKE_API UStaticMesh* Shape(const TCHAR* Name);
	/** Paints a plain shape. */
	WARLORDSSPIKE_API void Paint(UStaticMeshComponent& Part, const FLinearColor& Colour);
}
