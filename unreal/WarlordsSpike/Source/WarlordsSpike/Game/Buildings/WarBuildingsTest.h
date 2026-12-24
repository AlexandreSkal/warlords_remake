#pragma once

#include "CoreMinimal.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "WarBuildingsTest.generated.h"

/** The land of a test world that gets a nav mesh: 60 m a side. A real volume needs a brush of the editor. */
UCLASS(NotPlaceable, Transient)
class AWarTestNavBounds : public ANavMeshBoundsVolume
{
	GENERATED_BODY()

public:
	virtual FBox GetComponentsBoundingBox(bool bNonColliding = false, bool bIncludeFromChildActors = false) const override
	{
		return FBox(FVector(-3000.f, -3000.f, -300.f), FVector(3000.f, 3000.f, 300.f));
	}
};
