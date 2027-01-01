#pragma once

#include "CoreMinimal.h"
#include "Game/Hero/WarItem.h"
#include "Game/Hero/WarRetinue.h"
#include "Game/Magic/WarHeroMagic.h"
#include "Game/WarTypes.h"
#include "WarHero.generated.h"

struct FWarAbility;
struct FWarUnitType;

/** What a hero has learned in all his matches (content/mechanics/hero-levels.json). Base is his sheet at level 1. */
USTRUCT()
struct WARLORDSSPIKE_API FWarHero
{
	GENERATED_BODY()

	UPROPERTY() int32 Experience = 0;
	UPROPERTY() int32 Level = 1;
	/** Ability points not spent yet. */
	UPROPERTY() int32 Points = 0;
	UPROPERTY() FName Profession;
	UPROPERTY() FName Class;
	/** Points of each EWarAttribute he bought; the hero of the computer may have some below 0. */
	UPROPERTY() int32 Bought[4] = {};
	/** Points of each EWarSkill on top of what his attributes give. */
	UPROPERTY() int32 Extra[10] = {};
	/** His spells and his skill in the spheres (Game/Magic). */
	UPROPERTY() FWarHeroMagic Magic;
	/** The units that stay with him. */
	UPROPERTY() FWarRetinue Retinue;
	/** The abilities he bought (WarAbility.h). */
	UPROPERTY() TArray<FName> Abilities;

	/** What he wears and carries (WarItem.h). Its bonuses are not in Grown: they are added where a skill is used. */
	UPROPERTY() FWarHeroItems Items;

	/** The body he wears, by its id in `heroBodies` (content/art/<race>/style.json), none for his own: looks only, chosen for the match and not saved. */
	FName Body;

	/** Experience at which the level after his begins; 0 at the last. */
	int32 Next() const;
	/** Adds experience and the levels it reaches. */
	void Learn(const FWarUnitType& Base, int32 More);

	/** The professions or classes he may choose between now. */
	TArray<FName> Choices(FName Race) const;
	/** False when What is none of them. */
	bool Choose(FName Race, FName What);

	/** Ability points for one more of an attribute; 0 when he cannot have more, or has no class yet. */
	int32 Price(const FWarUnitType& Base, EWarAttribute What) const;
	/** False when he cannot have it or pay for it. */
	bool Buy(const FWarUnitType& Base, EWarAttribute What);
	/** What the game has not got yet for a point of a skill to do something; empty when it is sold. */
	static FString Waits(EWarSkill What);
	/** The same for one more of a single skill. */
	int32 Price(const FWarUnitType& Base, EWarSkill What) const;
	bool Buy(const FWarUnitType& Base, EWarSkill What);

	/** The abilities of his race and class, those he has and those nobody can have yet too; none without a class. */
	TArray<const FWarAbility*> Offered(FName Race) const;
	/** Why he cannot buy one of them now; empty when he can. */
	FString WhyNot(FName Race, FName Ability) const;
	bool Buy(FName Race, FName Ability);
	/** What his abilities add to a stat, in all (the rows of FWarGift). */
	double Gift(FName Stat, FName For) const;
	/** The part of a price or a time that is left: the best of his abilities counts alone, but two that each halve a price leave less. */
	double Share(FName Stat, FName What) const;

	/** His sheet now. */
	FWarUnitType Grown(const FWarUnitType& Base) const;
};
