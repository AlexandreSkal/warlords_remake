#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarRetinue.generated.h"

class AWarSide;
class UWarBody;
class UWarHeroes;
class UWarMatch;
class UWarUnit;
struct FRandomStream;
struct FWarHero;

/** A unit that stays with the hero from match to match, or did until it fell. */
USTRUCT()
struct WARLORDSSPIKE_API FWarVeteran
{
	GENERATED_BODY()

	/** From 1, never given twice by one hero: "play again" must call the same ones, also when another has fallen. */
	UPROPERTY() int32 Id = 0;
	UPROPERTY() FName Type;
	/** Its own, such as "Galad". */
	UPROPERTY() FString Name;
	UPROPERTY() int32 Level = 1;
	UPROPERTY() int32 Experience = 0;
	/** With what its levels gave it. */
	UPROPERTY() int32 Combat = 0;
	/** Matches of its hero since it joined, also those it stayed out of. */
	UPROPERTY() int32 Battles = 0;

	// In its grave.
	UPROPERTY() FName KilledBy;
	/** Matches since it fell. */
	UPROPERTY() int32 Ago = 0;
};

/** What a hero keeps of his armies, saved with him (T732, content/mechanics/retinue.json). */
USTRUCT()
struct WARLORDSSPIKE_API FWarRetinue
{
	GENERATED_BODY()

	UPROPERTY() TArray<FWarVeteran> Members;
	UPROPERTY() int32 LastId = 0;
	/** The strongest first. */
	UPROPERTY() TArray<FWarVeteran> Graves;
};

/** The retinue as plain rules. */
namespace WarRetinue
{
	/** Places by the Command of the hero. */
	WARLORDSSPIKE_API int32 Places(int32 Command);
	/** Set-up points to bring it along. */
	WARLORDSSPIKE_API int32 Price(const FWarVeteran& Who);
	WARLORDSSPIKE_API int32 Spent(const FWarRetinue& Retinue, TConstArrayView<int32> Members);
	/** The places of the members whose Id is in a text such as "1.3", each once and in its order, as far as the points pay them. */
	WARLORDSSPIKE_API TArray<int32> Called(const FWarRetinue& Retinue, const FString& Text, int32 Points);
	/** Why a unit cannot be kept after the match, or an empty text. */
	WARLORDSSPIKE_API FString WhyNot(const UWarUnit& Unit);
	/** Adds one to the recruits. When there is no room it may take the place of the weakest. */
	WARLORDSSPIKE_API void Enlist(TArray<FWarVeteran>& Recruits, const FWarVeteran& Who);
	/** Gives one who was a member a grave. */
	WARLORDSSPIKE_API void Bury(FWarRetinue& Retinue, FWarVeteran Who, FName KilledBy);
	WARLORDSSPIKE_API FString NameFor(FName Type, FRandomStream& Dice);
	/** Who offers to join a hero of this race; none when the game has a model for nobody of his list. */
	WARLORDSSPIKE_API FName Stranger(FName Race, FRandomStream& Dice);
}

/** At the end of a match: who of the retinue fell, what the others learned, and who may join it. Only for the hero of the player. */
UCLASS()
class WARLORDSSPIKE_API UWarVeterans : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Who may join now; none before the match has ended. */
	const TArray<FWarVeteran>& Recruits() const { return Offered; }
	/** Empty without a hero. */
	const FWarRetinue& Own() const;
	int32 Places() const;

	/** False when there is no free place. */
	bool Take(int32 Recruit);
	/** A recruit takes the place of a member, who stands among the recruits then. */
	bool Swap(int32 Recruit, int32 Member);
	/** He stands among the recruits until the next match begins. False when there is no room. */
	bool Dismiss(int32 Member);
	/** No member can be sent away: as many wait as are offered at most. */
	bool IsFull() const;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	void Gather(const AWarSide& Side);
	/** Gives the hero what Who became, with a number if he is new to him. */
	void Join(FWarVeteran Who, int32 Place);

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	UPROPERTY(Transient) TObjectPtr<UWarHeroes> Heroes;
	TArray<FWarVeteran> Offered;
	TArray<TPair<int32, FName>> Fallen; // members, and who killed them
	bool bGathered = false;
};
