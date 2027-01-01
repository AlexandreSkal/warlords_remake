#pragma once

#include "CoreMinimal.h"
#include "Game/Combat/WarRules.h"
#include "Game/WarMatch.h"
#include "Subsystems/WorldSubsystem.h"
#include "WarCombat.generated.h"

class UWarBody;
class UWarMissiles;
enum class EWarWalk : uint8;
struct FWarSpell;
struct FWarUnitType;
class UWarUnit;

/** A blow arrives, well aimed or not, before it hurts. */
/** Somebody begins an attack that leaves his hands in so many seconds, if nothing stops him. */
DECLARE_MULTICAST_DELEGATE_ThreeParams(FWarOnWindUp, const UWarBody& /*By*/, const UWarBody& /*Target*/, float /*Seconds*/);
/** A spell worked: where, and how many cm around it. */
DECLARE_MULTICAST_DELEGATE_FourParams(FWarOnCast, const UWarBody& /*By*/, FName /*Spell*/, const FVector& /*Ground*/, float /*Radius*/);
/** A missile of a spell is lifted, a stone or a shard of ice: to where, toward whom, within Rises seconds, and after how many it flies if there is somebody to strike. */
DECLARE_MULTICAST_DELEGATE_SixParams(FWarOnLift, const UWarBody& /*By*/, FName /*Kind*/, const FVector& /*Place*/, const FVector& /*Goal*/, float /*Rises*/, float /*Flies*/);
/** A spell worked on this body. By may be null: he fell before it got there. */
DECLARE_MULTICAST_DELEGATE_ThreeParams(FWarOnTouch, const UWarBody* /*By*/, FName /*Spell*/, UWarBody& /*Body*/);
DECLARE_MULTICAST_DELEGATE_TwoParams(FWarOnBlow, const UWarBody& /*By*/, const UWarBody& /*Target*/);

/**
 * Fighting: the orders Attack, AttackMove, Hold, Patrol, Guard and Cast, what
 * units and towers do by themselves, blows and shots, fear, the hero's hold on
 * his army and the recovery of hits. WarRules has the numbers of a blow.
 */
UCLASS()
class WARLORDSSPIKE_API UWarCombat : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** All that counts about a body in a fight now: research, hero, fear, the ground. */
	FWarFighter Fighter(const UWarBody& Body) const;
	/** What a new unit of a type would be: its sheet and the researches of the side. */
	FWarFighter Newcomer(const FWarUnitType& Type, int32 Side) const;
	/** The Morale of a hero with what research adds: what those around him fight by. */
	int32 MoraleOf(const UWarUnit& Hero) const;
	/** Whether an order to attack makes sense: not its own side, and within what it can strike. */
	bool CanAttack(const UWarBody& By, const UWarBody& Target) const;
	/** Expected hits a second of one against the other as they stand; the distance does not count. */
	float DamagePerSecond(const UWarBody& By, const UWarBody& Against) const;
	/** The same for types on paper, without research or hero; units and buildings. 0 for unknown ones. */
	static float DamagePerSecond(FName By, FName Against);
	/** Seconds By alone needs to bring Against down; MAX_flt when it cannot. */
	float SecondsToKill(const UWarBody& By, const UWarBody& Against) const;

	/** Whom it is fighting or walking up to; may be null. */
	UWarBody* Victim(const UWarBody& Body) const;
	/** terror, fear, awe or chaos; None when it is itself. */
	FName Dread(const UWarBody& Body) const;
	/** What it sets against fear: its own, with its levels, or that of its living hero if better. */
	float Resistance(const UWarUnit& Unit) const;
	/** Combat that a living hero of a race gives to, or takes from, the units of a side; bMachine: an engine or a golem. */
	static int32 RaceCombat(FName SideRace, FName HeroRace, bool bMachine);
	/** Mana of a unit that casts; 0 for others. */
	float Mana(const UWarBody& Body) const;
	/** Up to the most it can hold. */
	void GiveMana(const UWarBody& Body, float Points);
	/** The most it can hold, with what its side learned; 0 for who does not cast. */
	float MostMana(const UWarBody& Body) const;
	/** poison or disease; None when it is well. */
	FName Illness(const UWarBody& Body) const;
	/** Points of Combat and of Speed a disease has taken so far. */
	int32 Weakened(const UWarBody& Body) const;
	/** What the spells of heroes change about a body now: combat, speed, command, merchant and so on (hero-magic.json, charms). */
	int32 Charmed(const UWarBody& Body, FName What) const;
	bool IsCharmed(const UWarBody& Body, FName Spell) const;
	/** How far a spell of his reaches, in cm; 0 for himself. */
	float SpellReach(const UWarUnit& Hero, const FWarSpell& Spell, int32 Degree) const;
	static float SpellReach(int32 Command, const FWarSpell& Spell, int32 Degree);
	/** Why a hero cannot cast it where he is, whatever his mana; empty when he can. */
	FString WhyNotCast(const UWarUnit& Hero, const FWarSpell& Spell) const;
	/** A Goblin Shaman drove it wild. */
	bool Berserk(const UWarBody& Body) const;
	/** Burning arrows set it alight. */
	bool Alight(const UWarBody& Body) const;
	/** Dwarven Brew (T725): of the race of the Dwarves, no hero, titan, flier or engine. */
	static bool Drinks(const UWarUnit& Unit);
	bool Drunk(const UWarBody& Body) const;
	/** False for who does not drink, or is drunk already. */
	bool Drink(UWarUnit& Unit);
	/** The evil units of enemies within Reach of a building, the nearest first. */
	TArray<UWarBody*> Evil(const UWarBody& By, float Reach) const;
	/** Lightning on each of them (Holy Word). */
	void Smite(UWarBody& By, float Reach, int32 Damage);
	/** What a blow or shot of By brings besides the damage, once it hurt: poison, disease, stone. Side is that of By, who may have fallen. */
	void Follow(const FWarFighter& By, int32 Side, UWarBody& Body);
	/** Resist Fire is on it. */
	bool Fireproof(const UWarBody& Body) const;
	void SetStance(UWarBody& Body, EWarStance Stance);

	/** Whether By can strike Target from where it stands. */
	bool InReach(const UWarBody& By, const UWarBody& Target) const;
	/** Of one that shoots, on level ground: X the least and Y the most cm from its middle to the edge of what it hits; both 0 for others. */
	FVector2f ShotReach(const UWarBody& Body) const;
	/** No edge of it is farther than this from its middle, in cm. */
	static float Reach(const UWarBody& Body);

	FWarOnBlow OnBlow;
	FWarOnWindUp OnWindUp;
	FWarOnCast OnCast;
	FWarOnLift OnLift;
	FWarOnTouch OnTouch;

	/** Living bodies whose edge is within Radius of At. */
	void Near(const FVector& At, float Radius, TFunctionRef<void(UWarBody&)> Do) const;
	/** Where the ground is under it, and the height of its head. */
	static float GroundOf(const UWarBody& Body);
	static float TopOf(const UWarBody& Body);
	/** From the middle of a building to where its missile leaves (T691). Front and Way: flat, as long as 1. */
	static FVector LeavesAt(const FWarArms& Arms, const FVector& Front, const FVector& Way);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override;

private:
	/** A spell of a hero that lasts (T730). */
	struct FCharm { const FWarSpell* Spell = nullptr; int32 Degree = 0; double Until = 0.0; };
	/** What the fight knows about one body. */
	struct FState
	{
		TWeakObjectPtr<UWarBody> Victim;
		double LookAt = 0.0;          // next choice of a target

		// Where an engine falls back to, and until when it does not look again who is near
		FVector Back = FVector::ZeroVector;
		double BackUntil = 0.0;

		// Short approach to a free position relative to a moving enemy.
		TWeakObjectPtr<UWarBody> SeatTarget;
		FVector SeatOffset = FVector::ZeroVector;
		double SeatUntil = 0.0;
		double SeatNext = 0.0;        // no search before this
		double SeatLook = 0.0;        // next search for a way round the others to it

		// The blow in hand
		TWeakObjectPtr<UWarBody> Struck;
		FVector StruckAt = FVector::ZeroVector;
		double ClipAt = 0.0, LandsAt = 0.0, EndsAt = 0.0;
		float ClipSeconds = 0.f;
		EWarBlow Blow = EWarBlow::Miss;
		bool bMurders = false;        // this blow kills a unit outright
		int32 MissedBy = 0;           // points above the chance of the shot; 0 or less is a hit
		bool bSwinging = false, bClip = false, bLanded = false;
		bool bBack = true;            // the blow in hand is the one that follows another (URTSUnitClips::AttackBack); so the next is not

		// Standing by itself
		FVector Post = FVector::ZeroVector;
		FVector Errand = FVector::ZeroVector; // where it runs or wanders to
		bool bErrand = false;
		double WaitUntil = 0.0;       // the way was closed
		TWeakObjectPtr<UWarBody> Breach; // the piece of a wall it breaks through, for its order leads behind it
		double BreachAt = 0.0;        // looks then whether a way is open
		TWeakObjectPtr<UWarBody> Attacker;
		double HurtAt = -1000.0;
		bool bRound = false, bTurn = false; // of a patrol

		// Its condition
		FName Dread;
		double DreadUntil = 0.0;
		double SafeUntil = 0.0;
		double FireproofUntil = 0.0;
		FName Ill;                    // poison or disease
		double IllUntil = 0.0, IllAt = 0.0; // ends; takes the next point
		float IllEvery = 1.f;
		int32 IllPoints = 0;          // of Combat and Speed
		double BerserkUntil = 0.0, BerserkAt = 0.0; // ends; costs the next hits
		double AlightUntil = 0.0, AlightAt = 0.0;   // burns; the next hits it loses
		FIntPoint Wilder = FIntPoint::ZeroValue;    // Combat and Speed on top, by Mastery
		double DrunkUntil = 0.0;
		TArray<FCharm> Charms;
		int32 Morphed[3] = {};        // Combat, Speed and damage, for good
		int32 MoreMana = 0;           // of a research, given already
		double MoraleUntil = 0.0;     // counts as near the hero
		float Rest = 0.f;             // part of the next hit recovered
		float Mana = 0.f;
		float Pace = 0.f, Slope = 1.f, Group = 1.f; // set on the unit
		double FreeUntil = 0.0, FreeAt = 0.0; // walks at its own speed, not that of its group; looks again for an enemy near
		FVector Walked = FVector::ZeroVector;
	};
	/** What the hero of a side gives, found once a second. */
	struct FLead
	{
		TWeakObjectPtr<UWarBody> Hero;
		float RestSeconds = 0.f;      // for one hit of his army, by his Health
		int32 Resistance = 0;
		FIntPoint Inside = FIntPoint::ZeroValue, Outside = FIntPoint::ZeroValue; // Combat and Speed of his Morale, near him and elsewhere
		int32 RaceCombat = 0, MachineCombat = 0;
		int32 Lords = 0;              // Morale of his Knight Lords
		bool IsThere() const;
	};
	/** What the researches of a side add to a type; Count of them are known. */
	struct FLearned { int32 Count = 0, Damage = 0, Range = 0, Armor = 0, Speed = 0, Morale = 0, Combat = 0, ResistsMissiles = 0, AgainstShooters = 0, Disease = 0, AgainstUnits = 0, AgainstUndead = 0, Flaming = 0, Mana = 0; };
	/** Whom a unit counts before it casts by itself. */
	enum class EWhom : uint8 { Enemies, Hurt, Afraid, Fire, Mana, Both };
	/** When it casts one of its spells: with so many of them within reach (cm), or any when it is weak itself. */
	struct FSelfCast { FName Spell; EWhom Whom; int32 Count; float Within, Weak, Price; };
	struct FMana { float Most, Start, Seconds; TArray<FSelfCast> Self; };

	// The spells of heroes: Game/Magic/WarCombatMagic.cpp
	int32 Charmed(const FState& Mine, FName What) const;
	/** Armor, missiles and morphs; Combat and Speed only of a building. */
	void Enchant(FWarFighter& Made, const FState& Mine) const;
	/** What a Daemonlord gives to the Daemons of his side. */
	int32 ForDaemons(const UWarUnit& Unit, FName Stat) const;
	/** Life Ward and Vampirism, as soon as somebody is hurt. */
	void Wounded(UWarBody& Body, FState& Mine, float Amount, UWarBody* By);
	/** The mana of a type, or of a hero by his Magery; null for who has none. */
	const FMana* CasterOf(const UWarBody& Body) const;
	float StartMana(const UWarBody& Body) const;
	/** On whom a spell of this hero works now, the nearest first. */
	TArray<UWarBody*> Struck(UWarUnit& Unit, const FWarSpell& Spell, int32 Degree) const;
	bool CastLearned(UWarUnit& Unit, FState& Mine, FName Id);
	void Work(UWarUnit& Unit, FState& Mine, const FWarSpell& Spell, int32 Degree);
	void Jump(UWarUnit& Unit, FState& Mine, const FVector& To);
	void HeroesCast();
	/** Fear, terror or awe without dice, on who can feel it. */
	void Shake(UWarUnit& By, UWarUnit& Victim, FName Dread);
	/** Poison or disease without dice; not on who is immune or ill already. */
	void Sicken(UWarUnit& Unit, FName What);
	void FallIll(const UWarUnit& Unit, FName What, float Resists);
	/** The gesture of the attack, which strikes nobody. */
	void Gesture(UWarUnit& Unit, FState& Mine);
	bool bSpellHurts = false;
	double CastAt = 0.0;

	FState& State(const UWarBody& Body);
	const FState* Known(const UWarBody& Body) const;
	double Now() const { return Match->Seconds() + 0.001; }

	void Step(float Seconds);
	/** The turn of every third body of the step, from the Part-th on (UWarMatch::OnPart). */
	void Turn(int32 Part, float Seconds);
	void EverySecond();
	void Alone(UWarUnit& Unit, FState& Mine);
	void Tower(UWarBody& Body, FState& Mine);
	void Flee(UWarUnit& Unit, FState& Mine, const FVector& From);
	void Wander(UWarUnit& Unit, FState& Mine);
	/** Poison and disease go on; Berserk and fire cost their hits. */
	void Suffer(UWarUnit& Unit, FState& Mine);
	/** The units of a computer see to their Brew themselves, as in WBC2. */
	void DrinkAlone(UWarUnit& Unit);
	void BackToPost(UWarUnit& Unit, FState& Mine);
	void Condition(UWarUnit& Unit, FState& Mine, float Seconds);
	/** An enemy is near, or was a moment ago: it no longer keeps the speed of its group (T721). */
	bool IsFree(const UWarUnit& Unit, FState& Mine);

	EWarStep DoAttack(UWarUnit& Unit, FWarOrder& Order);
	EWarStep DoAttackMove(UWarUnit& Unit, FWarOrder& Order);
	EWarStep DoHold(UWarUnit& Unit);
	EWarStep DoPatrol(UWarUnit& Unit, FWarOrder& Order);
	EWarStep DoGuard(UWarUnit& Unit, FWarOrder& Order);
	EWarStep DoCast(UWarUnit& Unit, FWarOrder& Order);
	bool Cast(UWarUnit& Unit, FState& Mine, FName Spell);
	/** The living bodies within Reach that May says, the nearest first, as many as one spell can work on. */
	TArray<UWarBody*> Around(const UWarBody& By, float Reach, TFunctionRef<bool(UWarBody&)> May) const;
	/** Whether a unit is worth counting for it. */
	bool Counts(const UWarUnit& Unit, UWarBody& Body, EWhom Whom) const;
	/** Fire that runs outwards from him and burns the units of his enemies as it passes them. */
	void Burn();
	/** A shard of ice for each enemy within Reach; false when there is none. */
	bool Freeze(UWarUnit& Unit, int32 Damage, float Reach);
	/** Lifts Count stones round Unit, to be hurled one by one; false when nobody is within Reach. */
	bool Lift(UWarUnit& Unit, FState& Mine, int32 Count, int32 Damage, float Reach);
	/** The stones and shards that are due. */
	void Hurl();
	/** The nearest enemy within Reach of the place, a unit if there is one. */
	UWarBody* Nearest(const UWarBody& By, float Reach) const;
	/** The middle of Target when a missile from From gets there. */
	FVector Aim(const FVector& From, const UWarBody& Target, float Speed) const;
	void CastByItself(UWarUnit& Unit, FState& Mine);

	/** One step of the fight with Target: walks up, strikes. bWalk false stays where it is. */
	void Fight(UWarBody& Body, FState& Mine, UWarBody& Target, bool bWalk);
	/** An engine with a least range leaves enemies who have come too near (T717); false: it has no reason to, or no way. */
	bool FallsBack(UWarBody& Body, FState& Mine, const UWarBody& Target);
	/** The enemy beside whom it has a place and is on its way to; null without one. */
	UWarBody* Seat(const UWarUnit& Unit, const FState& Mine) const;
	/** Walks to the nearest free place from where it can strike by hand: at Target, or at any other enemy unless it was sent against him. */
	EWarWalk TakeSeat(UWarUnit& Unit, FState& Mine, UWarBody& Target, float Reach);
	/** How far ahead of an enemy who walks away it goes, so that it catches him (T721). */
	FVector Lead(const UWarUnit& Unit, const UWarBody& Foe) const;
	/** The same for one who flies: over all below, straight to a place no other flier has. False: there is none near. */
	bool TakeAir(UWarUnit& Unit, FState& Mine, UWarBody& Target, float Reach, EWarWalk& Went);
	/** The way to To ended: when walls of an enemy close it, the piece next to it is to fall. */
	void LookForBreach(UWarUnit& Unit, FState& Mine, const FVector& To);
	/** Fights that piece, while it stands and no way is open; false when there is none. */
	bool Breach(UWarUnit& Unit, FState& Mine, const FVector& To);
	/** Goes on with the blow in hand; false when there is none. */
	bool Swing(UWarBody& Body, FState& Mine);
	void Begin(UWarBody& Body, FState& Mine, UWarBody& Target);
	void Land(UWarBody& Body, FState& Mine);
	void Shoot(UWarBody& Body, FState& Mine);
	/** A titan throws its blasts as it dies. */
	void BurstApart(UWarBody& Body);
	/** Leaves the fight; the time of a blow that landed still has to pass. */
	void Drop(UWarBody& Body, FState& Mine);

	/** Looks when it is time: keeps the victim or takes a better one within Radius cells of At, 0 for what it reaches. */
	UWarBody* Look(UWarBody& Body, FState& Mine, const FVector& At, float Cells);
	int32 Score(const UWarBody& Body, const FWarFighter& Mine, const UWarBody& Target) const;
	/** Apart: from the edge of Target to the edge of Body, in cm. */
	int32 Score(const UWarBody& Body, const FWarFighter& Mine, const UWarBody& Target, float Apart) const;
	bool Worth(const UWarBody& Body, const FWarFighter& Mine, const UWarBody& Target) const;
	float NearCells(const FWarFighter& Mine) const;
	const FLearned& LearnedBy(const UWarUnit& Unit) const;
	const FLearned& LearnedBy(const FWarUnitType& Type, int32 Side) const;
	/** All but Combat and Speed, which hero, sky and illness change too. */
	static void Equip(FWarFighter& Made, const FLearned& Has);
	/** Combat and Speed from the hero; both 0 without one. */
	FIntPoint Morale(const UWarBody& Body, const FState* Mine) const;

	void Gather() const;

	/** The stones or shards somebody has lifted and not hurled yet. */
	struct FVolley
	{
		TWeakObjectPtr<UWarUnit> By;
		TWeakObjectPtr<UWarBody> Target;
		TArray<TWeakObjectPtr<UWarBody>> Own; // when each has a target of its own, as many as Places
		const FWarMissileKind* Kind = nullptr;
		EWarDamage DamageType = EWarDamage::Crushing;
		float Gap = 0.f;          // seconds between two
		TArray<FVector> Places;   // where they hang; the first is the next to go
		int32 Damage = 0;
		float Reach = 0.f;        // cm
		double NextAt = 0.0;
	};
	TArray<FVolley> Volleys;
	struct FRing
	{
		TWeakObjectPtr<UWarUnit> By;
		TSet<TWeakObjectPtr<UWarBody>> Burnt;
		FVector At = FVector::ZeroVector;
		int32 Side = War::Neutral, Damage = 0;
		EWarDamage DamageType = EWarDamage::Fire;
		float Reach = 0.f, Speed = 0.f; // cm, cm/s
		double Born = 0.0;
	};
	TArray<FRing> Blazes;

	UPROPERTY(Transient) TObjectPtr<UWarMatch> Match;
	/** The bodies of the step that is being played; a death or a spell may change the match's own list. */
	UPROPERTY(Transient) TArray<TObjectPtr<UWarBody>> InStep;
	TMap<const UWarBody*, TUniquePtr<FState>> States;
	TMap<int32, FLead> Leads;
	TMap<FName, FMana> Casters;
	mutable TMap<int32, TUniquePtr<FMana>> HeroMana; // by Magery
	/** content/mechanics/target-choice.json, read once. */
	struct FChoice { float Base = 0.f, Distance = 0.f, Attacker = 0.f, Harmless = 0.f, NearCells = 0.f, LookSeconds = 0.f, LoseCells = 0.f, PostCells = 0.f, GuardCells = 0.f, FleeCells = 0.f, EngineBackCells = 0.f, AlarmSeconds = 0.f; };
	FChoice Choice;
	mutable TMap<TPair<int32, FName>, FLearned> Learned; // UWarBuildings::Learned, kept: it is asked thousands of times a step
	double SecondAt = 0.0;

	// Bodies by where they stand, gathered again in each step; those wide or few apart.
	/** A body as it stood when the step began: plain numbers, so that most of a crowd is passed over without asking the body. */
	struct FSpot
	{
		UWarBody* Body;
		FVector2D At;
		float Reach;  // no edge of it is farther than this from its middle, in cm
		float Radius;
		int32 Side;
		bool bUnit;
		/** As UWarBody::DistanceTo. */
		float DistanceTo(const FVector& From) const;
	};
	mutable TMap<FIntPoint, TArray<FSpot, TInlineAllocator<8>>> Grid;
	mutable TArray<FSpot> Wide;
	/** Every body that may be within Radius of At; the caller asks the rest. */
	void Spots(const FVector& At, float Radius, TFunctionRef<void(const FSpot&)> Do) const;
	mutable double GatheredAt = -1.0;
};
