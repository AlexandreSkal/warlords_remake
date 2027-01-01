#pragma once

#include "CoreMinimal.h"
#include "WarHeroMagic.generated.h"

struct FWarHero;

namespace War
{
	constexpr int32 Spheres = 10; // without the common spells
}

/** The magic a hero has learned in all his matches, saved with him (T730). What his class gives is not in it: WarMagic knows that. */
USTRUCT()
struct WARLORDSSPIKE_API FWarHeroMagic
{
	GENERATED_BODY()

	/** Bought with ability points, or given by an ability; ids of content/mechanics/hero-magic.json. */
	UPROPERTY() TArray<FName> Spells;
	/** Points of skill in each sphere he bought. The first is Healing. */
	UPROPERTY() int32 Bought[10] = {};
	/** Skill in a sphere that the hero of a computer has for his race. What abilities give comes from FWarHero::Gift. */
	UPROPERTY() int32 Extra[10] = {};
};

/** One spell of a hero, from content/mechanics/hero-magic.json. Three numbers: normal, Mastery, Grand Mastery. */
struct FWarSpell
{
	FName Id;
	FString Name;
	int32 Sphere = 0;             // 0 common, then 1 to 10
	int32 Place = 0;              // 1 to 10 in its sphere
	int32 Mana = 0;
	int32 Modifier = 0;
	FName Does, Whom, More, Look, Computer;
	int32 Points[3] = {};
	float Seconds[3] = {};
	FString Radius[3];
	FString Says;
	FString Waits;                // why it cannot be had yet
	struct FChange { FName What; int32 By[3]; };
	TArray<FChange> Changes;      // of a spell that lasts

	bool Works() const { return Waits.IsEmpty(); }
	int32 Level() const;
};

/** What a hero may learn now: a spell, or one more point of skill in a sphere. */
struct FWarLesson
{
	FName Id;
	FString Name;
	int32 Price = 0;
	/** Empty when he can have it. */
	FString Why;
};

/** The magic of the heroes as plain rules, without the world. */
namespace WarMagic
{
	WARLORDSSPIKE_API const TArray<FWarSpell>& Spells();
	WARLORDSSPIKE_API const FWarSpell* Find(FName Id);
	/** common, healing and so on. */
	WARLORDSSPIKE_API FName SphereName(int32 Sphere);
	WARLORDSSPIKE_API double Number(const TCHAR* Parameter);

	/** His skill in a sphere by class, ability and ability points, without Magery. */
	WARLORDSSPIKE_API int32 Skill(const FWarHero& Hero, int32 Sphere);
	/** 0, 1 Mastery or 2 Grand Mastery by his abilities, only in a sphere of his class; Computer: by level, as its heroes have it. */
	WARLORDSSPIKE_API int32 Degree(const FWarHero& Hero, int32 Sphere, bool bComputer = false);
	/** What the spell does by its degree: hits healed, damage and so on, with what Touch of Purity adds. */
	WARLORDSSPIKE_API int32 Points(const FWarHero& Hero, const FWarSpell& Spell, int32 Degree);
	/** Whether he has it from match to match. One that waits for its rules is never known. */
	WARLORDSSPIKE_API bool Knows(const FWarHero& Hero, const FWarSpell& Spell);
	/** Chance in 100 for a skill with all its modifiers. */
	WARLORDSSPIKE_API int32 Chance(int32 Index);

	struct FMana { int32 Most = 0; float Seconds = 0.f; int32 Bonus = 0; };
	/** By the Magery skill: the most mana, seconds for a point, and what it adds to the skill in a sphere. */
	WARLORDSSPIKE_API FMana Mana(int32 Magery);

	/** All a hero can spend ability points on in magic; the id of a point of skill is that of its sphere. Empty for who has no sphere. */
	WARLORDSSPIKE_API TArray<FWarLesson> Lessons(const FWarHero& Hero);
	/** Learns it and pays; false when he cannot. */
	WARLORDSSPIKE_API bool Learn(FWarHero& Hero, FName What);

	/** The spells WBC2 gives the hero of a computer: his class and, from some level on, his race. */
	WARLORDSSPIKE_API void Teach(FWarHero& Hero, FName Race, FRandomStream& Dice);
}
