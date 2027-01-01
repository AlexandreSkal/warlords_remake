#pragma once

#include "CoreMinimal.h"
#include "Game/Hud/WarHudModel.h"

class UWarVeterans;
struct FWarVeteran;

namespace WarHud
{
	constexpr int32 RetinueButtons = 8;
	/** One key for each member, at the end of a match and on the page of the set-up points. */
	WARLORDSSPIKE_API extern const FKey MemberKeys[RetinueButtons];
	/** "Khor, Dwarf Infantry". */
	WARLORDSSPIKE_API FString NameOf(const FWarVeteran& Who);
	/** "level 5, Combat 11, 2 points" */
	WARLORDSSPIKE_API FString About(const FWarVeteran& Who);
}

/** The retinue on the end screen (T732): who belongs to it, who may join, and the button between it and the rest. */
struct WARLORDSSPIKE_API FWarRetinuePage
{
	/** Adds the button, and shows the page in place of the others while it is open. */
	void Show(WarHud::FGrowth& Shown, const UWarVeterans& Now) const;
	/** Does what a button with this id does; nothing for those of others. */
	void Press(FName What, UWarVeterans& Now);

private:
	bool bOpen = false;
	/** A recruit who waits for the place of a member. */
	int32 Picked = INDEX_NONE;
};
