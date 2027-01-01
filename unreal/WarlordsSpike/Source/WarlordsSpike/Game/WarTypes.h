#pragma once

#include "CoreMinimal.h"
#include "WarTypes.generated.h"

class UWarBody;

DECLARE_LOG_CATEGORY_EXTERN(LogWar, Log, All);

UENUM(BlueprintType) // the map scripts set it by name
enum class EWarResource : uint8 { Gold, Metal, Crystal, Stone };

UENUM()
enum class EWarDamage : uint8 { Piercing, Crushing, Slashing, Fire, Magic };

/** What a hero is made of. */
enum class EWarAttribute : uint8 { Str, Dex, Int, Cha };

/** What his attributes make (content/mechanics/hero-skills.json). */
enum class EWarSkill : uint8 { Combat, Health, Speed, Resistance, Magery, Command, Morale, Conversion, Training, Merchant };

/** Rules a test may switch off for the player's side, each on its own (T330). */
enum class EWarCheat : uint8 { Free, Instant, Unlocked, NoLimit, Count };

namespace War
{
	constexpr int32 Resources = 4;
	constexpr int32 DamageTypes = 5;
	constexpr int32 Attributes = 4;
	constexpr int32 Skills = 10;
	constexpr float Cell = 200.f;          // cm a side of a cell: the measure of ground, sight and speed; that of a shot is ShotCell
	constexpr float StepSeconds = 0.05f;   // the rules advance in steps of this length
	constexpr int32 Neutral = 0;           // the side of nobody

	/** cm of a cell of range: how far a shot goes, strays and is too near (content/mechanics/missile-flight.json, T724). */
	WARLORDSSPIKE_API float ShotCell();

	/** cm a side of a cell of what is built and of the mines (content/mechanics/building-scale.json, T420), times BuildPercent. */
	WARLORDSSPIKE_API float BuildCell();
	/** A place beside the middle of a building that is turned so many times by 45 degrees (T569), as its yaw does. */
	WARLORDSSPIKE_API FVector2D Turned(const FVector2D& Local, int32 Turns);
	constexpr int32 LeastBuildPercent = 50, MostBuildPercent = 130;
	/** The size the player tries for all buildings and mines (T530); 100 is that of the file. */
	WARLORDSSPIKE_API int32 BuildPercent();
	/** Only the number: UWarBuildings::Resize changes what stands too. */
	WARLORDSSPIKE_API void SetBuildPercent(int32 Percent);
	/** Their models are made for cells of War::Cell; in the match they are this many times as large. */
	WARLORDSSPIKE_API float ModelScale();

	WARLORDSSPIKE_API const TCHAR* Name(EWarResource Kind);
	WARLORDSSPIKE_API const TCHAR* Name(EWarDamage Kind);
	WARLORDSSPIKE_API const TCHAR* Name(EWarAttribute Kind);
	WARLORDSSPIKE_API const TCHAR* Name(EWarSkill Kind);
}

/** An amount of each resource: a price or a stock. */
USTRUCT()
struct WARLORDSSPIKE_API FWarCost
{
	GENERATED_BODY()

	UPROPERTY() int32 Gold = 0;
	UPROPERTY() int32 Metal = 0;
	UPROPERTY() int32 Crystal = 0;
	UPROPERTY() int32 Stone = 0;

	int32& operator[](EWarResource Kind);
	int32 operator[](EWarResource Kind) const { return const_cast<FWarCost&>(*this)[Kind]; }
	bool operator==(const FWarCost&) const = default;
};

/** What a unit can be told. The system that owns an order teaches UWarMatch to carry it out. */
UENUM()
enum class EWarOrder : uint8 { Move, Attack, AttackMove, Hold, Patrol, Guard, Convert, Work, Build, Repair, Garrison, Cast, Climb };

/** What a unit does without an order. Magic is Standard, and casts by itself. */
UENUM()
enum class EWarStance : uint8 { Standard, Aggressive, Defensive, StandGround, Cowardly, Rampant, Scout, Magic };

/** How a group stands and marches (content/mechanics-map, control/formations). TwoFlanks is ours, the others are of WBC2. */
UENUM()
enum class EWarFormation : uint8 { Block, Line, WideLine, Column, SingleFile, Wedge, Skirmish, DefensiveCircle, TwoFlanks };

USTRUCT()
struct FWarOrder
{
	GENERATED_BODY()

	UPROPERTY() EWarOrder Kind = EWarOrder::Move;
	UPROPERTY() FVector Place = FVector::ZeroVector;
	UPROPERTY() TObjectPtr<UWarBody> Target;
	/** A type or a spell, when the order needs one. */
	UPROPERTY() FName What;
	/** A group walks at the speed of its slowest, in cm/s, until an enemy is near (UWarCombat::IsFree); 0: at its own. UWarMatch::Order sets it. */
	UPROPERTY() float MostSpeed = 0.f;
	/** Where the whole group was sent; Place is that of the unit in it. Zero: it was sent alone. */
	UPROPERTY() FVector Aim = FVector::ZeroVector;
	/** Where it takes its place in the formation before the group sets out, and which group; 0: it sets out at once. UWarMatch::Order sets both. */
	UPROPERTY() FVector Form = FVector::ZeroVector;
	UPROPERTY() int32 Muster = 0;
	/** Turns of 45 degrees of a building to place. */
	UPROPERTY() int32 Number = 0;
	/** A piece of a line of walls: its builder waits for what it costs. */
	UPROPERTY() bool bWaits = false;
	/** The player has heard what it waits for. */
	UPROPERTY() bool bTold = false;
	/** Set once the unit has begun it. */
	float Seconds = 0.f;
};

/** What a player asks of a building or of the side itself: train, research, place a building. */
USTRUCT()
struct FWarCommand
{
	GENERATED_BODY()

	UPROPERTY() FName Verb;
	UPROPERTY() TObjectPtr<UWarBody> Subject;
	UPROPERTY() TArray<TObjectPtr<UWarBody>> Units;
	UPROPERTY() FName What;
	/** What is wanted for it, in a trade. */
	UPROPERTY() FName For;
	UPROPERTY() FVector Place = FVector::ZeroVector;
	/** The other end of a line of walls that begins at Place. */
	UPROPERTY() FVector To = FVector::ZeroVector;
	UPROPERTY() int32 Number = 0;
	/** The builders finish what they do first (Shift). */
	UPROPERTY() bool bQueue = false;
};
