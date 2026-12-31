#pragma once

#include "CoreMinimal.h"

struct FWarUnitType;
enum class EWarFormation : uint8;

/**
 * Where the units of a group stand when they are sent to one place
 * (content/mechanics-map, control/formations). In all of them those who fight
 * by hand stand in front, the strongest first, shooters behind them and those
 * who do not fight last. In shapes of rows riders have the two wings. Fliers
 * have a block of their own.
 */
namespace WarFormation
{
	enum class ERank : uint8 { Front, Shooter, Rear, Wing, Air };

	/** From the tags and the range of its sheet. */
	WARLORDSSPIKE_API ERank RankOf(const FWarUnitType& Type);

	struct FMember
	{
		FVector At = FVector::ZeroVector;
		ERank Rank = ERank::Front;
		int32 Combat = 0;
		/** Of its body, cm. One too wide for Spacing, such as a machine, gets more room in its row and between the rows (T377). */
		float Radius = 0.f;
	};

	/** Places for Count units around Centre in rows across the way From -> Centre, nearest rows first. */
	WARLORDSSPIKE_API TArray<FVector> Spread(int32 Count, const FVector& From, const FVector& Centre, float Spacing);

	/**
	 * A place for each member, in their order, around Centre and facing Ahead.
	 * In a row, who stands more to the left goes more to the left, so that no two ways cross.
	 */
	WARLORDSSPIKE_API TArray<FVector> Block(TConstArrayView<FMember> Members, const FVector& Ahead, const FVector& Centre, float Spacing);

	/** The same in any shape. */
	WARLORDSSPIKE_API TArray<FVector> Shape(EWarFormation Formation, TConstArrayView<FMember> Members, const FVector& Ahead, const FVector& Centre, float Spacing);

	/**
	 * The way a group faces after a move: the way of the move, in 8 directions,
	 * when it is LongMove or longer; otherwise Kept, the way it faced before.
	 */
	WARLORDSSPIKE_API FVector Facing(const FVector& From, const FVector& To, const FVector& Kept, float LongMove);
}
