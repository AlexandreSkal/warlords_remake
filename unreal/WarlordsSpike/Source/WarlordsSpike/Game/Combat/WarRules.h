#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"

struct FWarSheet;
struct FWarUnitType;

/** A kind of missile, from content/mechanics/missile-flight.json. */
struct FWarMissileKind
{
	FName Id;
	float Speed = 0.f; // cm/s
	float Arc = 0.f;   // height by distance
	bool bPierces = false;
	bool bBursts = false;
	bool bWeakOnBuildings = false;
	bool bHeightDamage = false;
	bool bHeightRange = false;
	int32 Around = 0;  // a breath: how many beside the one it hits it burns at most
};

/** What a type throws around itself when it dies, from content/mechanics/death-explosion.json. */
struct FWarDeathBurst
{
	const FWarMissileKind* Missile = nullptr;
	float Seconds = 0.f;      // from its death to the burst of its clip
	int32 Damage = 0;         // of one blast, before the armor
	float Radius = 0.f;       // cm from where a blast lands to the edge of a body
	TArray<FVector2D> Places; // cm from the unit
};

/** How a type fights, read once from its sheet and its rules. */
struct FWarArms
{
	const FWarMissileKind* Missile = nullptr; // null: it strikes by hand
	float Delay = 0.f;       // seconds added to each shot
	float Contact = 0.5f;    // part of the clip at which it lands
	FVector2f Leaves = FVector2f::ZeroVector; // cm in front of its middle and over the ground where its missile starts; zero: as high as its body tells
	float LeavesAside = 0.f; // cm to the side, of a building: at a target behind it, which it does not turn to
	bool bLeastRange = false;
	bool bGround = true;
	bool bAir = false;
	bool bBuildings = true;
	bool bIgnoresArmor = false;
	bool bResistsMissiles = false;
	bool bSplashes = false;
	bool bFlies = false;
	bool bDwarfOnFoot = false;
	TSharedPtr<const FWarDeathBurst> Death; // null: it just dies
	FName Dread;             // terror, fear, awe or chaos it spreads
	float DreadPower = 0.f;  // against Resistance
	float DreadRadius = 0.f; // cm
	int32 Poison = 0;        // power of the poison in its blows; 0 for none
	int32 Disease = 0;       // and of a disease
	int32 Stone = 0;         // its side gets for each enemy unit it kills
	float RestTimes = 1.f;   // recovers hits so many times as fast
	bool bShoots = false;    // what the Cowards! of the Orcs is for: those with the mark M in Army.cfg
	FName Rider;             // its missile is a creature that may live where it lands,
	int32 RiderOneIn = 0;    // one in so many
	float KillMana = 0.f;    // for each enemy unit it kills
	int32 HeroMorale = 0;    // the Morale of the hero of its side grows by this while it lives
	TArray<TPair<FName, float>> Bonuses; // damage times this against a tag, a race or "building"

	/** From a unit's or a building's sheet; kept by its id. */
	WARLORDSSPIKE_API static const FWarArms& Of(const FWarSheet& Sheet);
};

/** All that counts in a fight about one side of it, at one moment. */
struct FWarFighter
{
	const FWarArms* Arms = nullptr;
	const FWarSheet* Sheet = nullptr;  // null for a mine
	int32 Combat = 0;
	int32 Damage = 0;
	int32 Range = 0;                   // cells; 0 is by hand
	EWarDamage DamageType = EWarDamage::Crushing;
	const FWarMissileKind* Missile = nullptr; // what it throws; null: it strikes by hand
	float Speed = 0.f;                 // points
	int32 Armor[War::DamageTypes] = {2, 2, 2, 2, 2}; // 2 lets all through
	float Height = 0.f;                // cm of the ground it stands on
	float DamageShare = 1.f;
	float HitLoss = 0.f;               // points off the chance of its shots
	float MoreAgainstShooters = 0.f;   // so many times its damage on top against units that shoot
	float MoreAgainstUnits = 0.f;      // the same of its blows by hand against any unit,
	float MoreAgainstUndead = 0.f;     // and on top of that against the Undead
	bool bFlaming = false;             // its arrows burn: half the fire armor counts beside the piercing one, and they set alight
	int32 Disease = 0;                 // power of the disease its blows pass on
	// Of a hero, by his abilities:
	int32 Assassin = 0;                // percent of his blows by hand that kill a unit outright
	float Drain = 0.f;                 // this part of the damage of a blow at a unit heals him
	bool bKindles = false;             // his blows may set alight
	bool bResistsMissiles = false;
	bool bBuilding = false;
	bool bCannotShoot = false;
	bool bStrikesAir = false;          // whatever its arms say: a spell gave it missiles
	bool bUp = false;                  // on a wall, where only missiles and fliers reach it
};

/** How well a blow lands, in halves of the damage. */
enum class EWarBlow : int32 { Miss = 0, Marginal = 1, Good = 2, Critical = 4, Death = 8 };

/** The rules of a blow and of a shot, without the world. Numbers come from content/mechanics. */
namespace WarRules
{
	/** A type as its sheet says it. */
	WARLORDSSPIKE_API FWarFighter OnPaper(const FWarSheet& Sheet, bool bBuilding = false);

	/** Its race for fear, poison, disease, morale and Grand Paladin; None for monsters, of no race whoever trains them. */
	WARLORDSSPIKE_API FName RaceOf(const FWarUnitType& Type);

	/** A row of missile-flight.json; null for none. */
	WARLORDSSPIKE_API const FWarMissileKind* Missile(FName Kind);

	/** What passes the armor: at least 1, or 0 when it is immune. */
	WARLORDSSPIKE_API int32 Through(int32 Damage, int32 Armor);
	/** Above 30 it counts half, above 40 a quarter; a shooter has a quarter of his by hand. */
	WARLORDSSPIKE_API int32 MeleeCombat(int32 Combat, bool bShooter);
	WARLORDSSPIKE_API EWarBlow Blow(const FWarFighter& By, const FWarFighter& Against, int32 Roll);
	WARLORDSSPIKE_API int32 BlowDamage(const FWarFighter& By, const FWarFighter& Against, EWarBlow How);
	/** Percent, 1 to 99. */
	WARLORDSSPIKE_API int32 ShotChance(const FWarFighter& By, const FWarFighter& Against, bool bNextTo); // at a building neither its Speed nor bNextTo counts
	WARLORDSSPIKE_API int32 ShotDamage(const FWarFighter& By, const FWarFighter& Against);

	/** -1 below, 0 level, 1 above: By's ground as seen from Against. */
	WARLORDSSPIKE_API int32 Above(const FWarFighter& By, const FWarFighter& Against);
	/** From edge to edge, in cm; of a building that shoots, from its middle to the edge of the other. */
	WARLORDSSPIKE_API float Reach(const FWarFighter& By, const FWarFighter& Against);
	/** Nearer than this a siege weapon cannot shoot. */
	WARLORDSSPIKE_API float LeastReach(const FWarFighter& By);
	WARLORDSSPIKE_API bool CanStrike(const FWarFighter& By, const FWarFighter& Against);

	/** One attack without the delay of the shot. */
	WARLORDSSPIKE_API float ClipSeconds(float Speed, bool bBuilding = false);
	WARLORDSSPIKE_API float BlowSeconds(const FWarFighter& By);
	/** Expected hits a second in a long fight at a usual distance; 0 when it cannot strike it. */
	WARLORDSSPIKE_API float DamagePerSecond(const FWarFighter& By, const FWarFighter& Against);
}
