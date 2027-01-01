#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "WarItem.generated.h"

/** Something a hero wears or carries (content/mechanics/hero-items.json, T731). It is saved with him. */
USTRUCT()
struct WARLORDSSPIKE_API FWarItem
{
	GENERATED_BODY()

	/** sword, staff and so on; none for an empty place. */
	UPROPERTY() FName Kind;
	/** None for an ordinary item. */
	UPROPERTY() FName Artifact;
	UPROPERTY() FString Name;
	/** What it makes better: an EWarSkill by its name, or "spells". */
	UPROPERTY() FName Powers[3];
	UPROPERTY() int32 Values[3] = {};

	bool IsThere() const { return !Kind.IsNone(); }
	int32 Bonus(FName Power) const;
	/** All its bonuses added up. */
	int32 Total() const;
	/** "Combat +3, Morale -1". */
	FString Says() const;
};

/** All the items of a hero: what he wears, then his backpack. Only what he wears counts. */
USTRUCT()
struct WARLORDSSPIKE_API FWarHeroItems
{
	GENERATED_BODY()

	static constexpr int32 Worn = 7, Pack = 4, All = Worn + Pack;

	/** Empty, or one for each place. */
	UPROPERTY() TArray<FWarItem> Places;

	const FWarItem& At(int32 Place) const;
	bool IsEmpty() const;
	/** What he wears adds so much to a skill. */
	int32 Bonus(FName Power) const;
	int32 Bonus(EWarSkill Skill) const { return Places.IsEmpty() ? 0 : Bonus(FName(War::Name(Skill))); }
	/** What the sets he wears whole give of something, 0 without one. */
	double Gift(FName What) const;

	/** A place of the backpack that is free; INDEX_NONE without one. */
	int32 Room() const;
	/** Where he would wear it: a free place, or else the first that takes it. */
	int32 PlaceFor(const FWarItem& Item) const;
	void Put(int32 Place, const FWarItem& Item);
	FWarItem TakeOut(int32 Place);
	/** An item of the backpack against what he wears in its place. False when there is none there. */
	bool Wear(int32 From);
	/** What he wears goes into the backpack; false without room. */
	bool TakeOff(int32 From);
};

/** The items as plain rules, without the world. */
namespace WarItems
{
	WARLORDSSPIKE_API double Number(const TCHAR* Parameter);
	/** "Weapon"; "Backpack" from FWarHeroItems::Worn on. */
	WARLORDSSPIKE_API FString PlaceName(int32 Place);
	WARLORDSSPIKE_API bool Fits(const FWarItem& Item, int32 Place);
	/** The text of a set: whose artifact this is and what the whole set gives; empty for an ordinary item. */
	WARLORDSSPIKE_API FString SetText(const FWarItem& Item);
	WARLORDSSPIKE_API FWarItem Artifact(FName Id);
	/** Its name by its kind and its bonuses. */
	WARLORDSSPIKE_API FString NameOf(const FWarItem& Item, FRandomStream& Dice);

	struct FWish
	{
		bool bBetter = false;
		bool bArtifact = true; // may be one
		bool bBad = true;      // may have a bonus below 0
	};
	/** A random item as WBC2 makes one (0x43a2c0). Taken: artifacts somebody holds already. */
	WARLORDSSPIKE_API FWarItem Random(FRandomStream& Dice, const FWish& Wish, const TSet<FName>& Taken = {});
	/** What a spell offers: items of different kinds, each with so many bonuses in all. */
	WARLORDSSPIKE_API TArray<FWarItem> Choices(FRandomStream& Dice, int32 Total);

	/** What is left of a time when one who has Share of it gets so many levels more. */
	WARLORDSSPIKE_API double Faster(double Share, int32 Levels);
}
