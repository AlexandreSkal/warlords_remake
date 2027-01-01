#pragma once

#include "CoreMinimal.h"
#include "Game/Magic/WarHeroMagic.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarMagic.generated.h"

class AWarSide;
class UWarMatch;
class UWarUnit;

/**
 * The magic of the heroes in one match (T730): what they know in it, how well
 * they cast, what Spell and Arcane Research bring, and the spells that work on
 * a side or on all. Casting itself is UWarCombat's, as for every caster
 * (WarCombatMagic.cpp); the rules without a world are WarMagic.
 */
UCLASS()
class WARLORDSSPIKE_API UWarMagic : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	static bool IsHero(const UWarUnit& Unit);
	/** From before the match, or learned in it. */
	bool Knows(const UWarUnit& Hero, const FWarSpell& Spell) const;
	/** All a hero can cast, in the order of the table; none for other units. */
	TArray<const FWarSpell*> Known(const UWarUnit& Hero) const;
	/** His skill with this spell, all in: sphere, Magery, the spell's own modifier and this battle. */
	int32 Skill(const UWarUnit& Hero, const FWarSpell& Spell) const;
	/** In 100. */
	int32 Chance(const UWarUnit& Hero, const FWarSpell& Spell) const;
	/** 0, 1 Mastery or 2 Grand Mastery. */
	int32 Degree(const UWarUnit& Hero, const FWarSpell& Spell) const;
	/** Throws the dice for a spell that is cast now; a Gem of Wisdom is used up by it. */
	bool Succeeds(const UWarUnit& Hero, const FWarSpell& Spell);

	/** A random spell of these levels for this battle, or more skill in it if he knows it; null for a side without a living hero. */
	const FWarSpell* Teach(int32 Side, int32 FromLevel, int32 ToLevel);
	/** The next spell of the hero of a side works so many times in 100 more often. */
	void SetGem(int32 Side, int32 More) { Gems.Add(Side, More); }
	void Dig(int32 Side, int32 Percent, float Seconds);
	/** What the seconds to build are multiplied by. */
	float BuildTimes(int32 Side) const;
	/** Nobody regains mana, and the spells of ice go better. */
	void FreezeMagic(int32 More, float Seconds);
	bool IsFrozen() const;
	/** To the player of the side. */
	void Tell(int32 Side, const FString& Text) const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	/** Spell and Arcane Research that are done, or undone on the bench. */
	void LookAtResearches();

	struct FDug { int32 Percent = 0; double Until = 0.0; };
	struct FGiven { int32 Side = 0; FName Research, Spell; };

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	TMap<TPair<int32, FName>, int32> Better; // skill of a side in one spell, for this battle
	TArray<FGiven> Given;
	TMap<int32, int32> Gems;
	TMap<int32, FDug> Dug;
	int32 Ice = 0;
	double FrozenUntil = 0.0;
	double LookAt = 0.0;
};
