#pragma once

#include "CoreMinimal.h"

/** One ability of a race or a class (content/mechanics/hero-abilities.json). */
struct FWarAbility
{
	FName Id;
	FString Name;
	FName Of;
	int32 Price = 0;
	/** The ability that comes before it, if any. */
	FName After;
	/** What the game has not got yet; while it says something the ability is shown and not sold. */
	FString Waits;
	FString Text;

	WARLORDSSPIKE_API static const TArray<FWarAbility>& All();
	/** More than one class may have the same ability; it is the same for all of them. */
	WARLORDSSPIKE_API static const FWarAbility* Find(FName Id);
};

/** One thing an ability changes: which Stat, for what, by how much. An ability may have more than one. */
struct FWarGift
{
	FName Ability;
	FName Stat;
	TArray<FName> For;
	double Amount = 0.0;

	WARLORDSSPIKE_API static const TArray<FWarGift>& All();
};
