#pragma once

#include "CoreMinimal.h"

/**
 * A short way round bodies that do not move (T713). The nav mesh knows walls and
 * water, not who stands on it; this looks at the ground around one unit, sees
 * the others as closed discs and finds the nearest place it wants to be at.
 */
namespace RTSUnitWay
{
	/** Where its middle cannot be: around another body, by the radii of both. */
	struct FClosed
	{
		FVector2D At = FVector2D::ZeroVector;
		double Out = 0.0;
	};

	/** Where it wants to be: between In and Out from At. A disc has In 0. */
	struct FEnd
	{
		FVector2D At = FVector2D::ZeroVector;
		double In = 0.0, Out = 0.0;
	};

	struct FAsk
	{
		FVector2D From = FVector2D::ZeroVector;
		double Far = 900.0;  // it does not look farther than this, in X and in Y
		int32 MostGround = 600; // questions about the ground; then it is a long way, for the nav mesh
		double Cell = 25.0;  // no smaller gap or end is seen for sure
		TArray<FClosed> Closed;
		TArray<FEnd> Ends;
		/** Whether the ground between two places near each other can be walked on; unset: all of it. */
		TFunction<bool(const FVector2D&, const FVector2D&)> Ground;
	};

	enum class EFound : uint8
	{
		Way,
		Nothing, // bodies close every way
		Later,   // nobody looked: too many have in this frame, ask again in the next
		Ground,  // so does the ground: a longer way over the nav mesh may lead there
	};

	/** Points: from its place to the nearest end, by as few corners as it takes. End: which of Ask.Ends. */
	WARLORDSSPIKE_API EFound Find(const FAsk& Ask, TArray<FVector2D>& Points, int32& End);

	/** Whether the straight way from one place to another keeps out of all of them. */
	WARLORDSSPIKE_API bool IsClear(TConstArrayView<FClosed> Closed, const FVector2D& From, const FVector2D& To, double Slack = 0.0);
}
