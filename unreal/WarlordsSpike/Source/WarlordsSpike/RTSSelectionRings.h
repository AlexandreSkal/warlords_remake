#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "RTSSelectionRings.generated.h"

class UCameraComponent;
class UMaterialInstanceDynamic;
class UTexture2D;

namespace RTSSelection
{
	struct FRing
	{
		/** Where the unit's feet are. */
		FVector At;
		float Radius;
	};

	/** Cells along each side of the field. */
	inline constexpr int32 Cells = 1024;
	/** How far from the outline the field still tells the distance, in cm. */
	inline constexpr float Reach = 40.f;
	/** Steps per cm in Heights; 32768 is the height of Centre. */
	inline constexpr float HeightSteps = 8.f;

	/** How wide the ring of a body is: by the height of who stands upright, and never under the edge of a wide one. */
	WARLORDSSPIKE_API float RingOf(float Radius, float HalfHeight);

	/**
	 * Writes the distance to the outline of all rings together: 0.5 (128) on
	 * the outline, more inside, less outside. Rings that overlap become one
	 * shape, so no line crosses a neighbour. Heights gets the feet of the
	 * nearest ring. Both are Cells x Cells and cover a square Width cm wide
	 * around Centre.
	 */
	WARLORDSSPIKE_API void Stamp(TArrayView<uint8> Field, TArrayView<uint16> Heights, const FVector& Centre, float Width,
		TConstArrayView<FRing> Rings);
}

/**
 * Selected units stand on a thin white ring; the rings of neighbours join
 * into one outline (as in War for Westeros, T156). One screen pass draws them
 * all. It runs after temporal smoothing, which wipes out thin marks that move
 * over still ground (a decal broke up under every walking unit).
 */
UCLASS()
class WARLORDSSPIKE_API URTSSelectionRings : public UObject
{
	GENERATED_BODY()

public:
	/** Null when the material is missing. */
	static URTSSelectionRings* Create(UCameraComponent& Camera);
	/** Draws a ring under each unit; Width is the side of the area covered. */
	void Show(TConstArrayView<AActor*> Units, const FVector& Centre, float Width);

private:
	UPROPERTY() TObjectPtr<UCameraComponent> View;
	UPROPERTY() TObjectPtr<UTexture2D> Field;
	UPROPERTY() TObjectPtr<UTexture2D> Heights;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Look;
};
