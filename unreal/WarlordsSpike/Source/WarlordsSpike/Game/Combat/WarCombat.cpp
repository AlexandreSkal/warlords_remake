#include "Game/Combat/WarCombat.h"

#include "Game/WarTiming.h"
#include "Animation/AnimSequence.h"
#include "Engine/World.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarGarrison.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Magic/WarMagic.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Game/Weather/WarWeather.h"
#include "GameFramework/Actor.h"
#include "RTSUnitClips.h"
#include "RTSUnitMovement.h"
#include "RTSUnitOrders.h"
#include "RTSUnitWay.h"

namespace
{
	constexpr float GridSide = 1000.f;     // cm
	constexpr float BuildingTop = 300.f;   // cm, for a body without a size
	constexpr float PostNear = 100.f;      // cm from its post at which a unit is home
	constexpr float TryAgain = 1.f;        // seconds after the way was closed
	constexpr float BreachWithin = 600.f;  // cm to the wall that closes the way
	constexpr int32 Immune = 9;            // the armor that lets nothing through
	constexpr int32 TooNearLess = 1000;    // points less for who stands nearer than an engine can hit
	constexpr double BackSeconds = 1.0;    // an engine that falls back looks again after this who is near
	constexpr float BreachLook = 2.f;      // seconds between two looks for a way beside it
	// Places beside an enemy, for who fights by hand (T713)
	constexpr float SeatFrom = 900.f;      // cm to the enemy from where it looks for one
	constexpr float SeatFar = 1000.f;      // cm around it where it looks
	constexpr float SeatReach = 0.8f;      // of its reach, so that a small step of the enemy does not take him out of it
	constexpr float SeatAhead = 0.5f;      // seconds it goes ahead of an enemy who walks away; longer than between two paths, or it would stop behind him
	constexpr double SeatSeconds = 0.4;    // a place is kept for him so long after he last asked
	constexpr double SeatAgain = 0.5;      // seconds between two looks for a way
	constexpr double SeatPause = 0.3;      // and between two searches in any case, whatever the first one found
	constexpr double SeatGoOn = 4.0;       // seconds it keeps to an enemy farther off, when the near ones have no place left
	constexpr int32 AirPlaces = 12;        // round an enemy that one who flies looks at
	constexpr double AirShared = 350.0;   // cm it would rather fly on for each flier who is at an enemy already
	constexpr float SeatWait = 450.f;      // cm to the enemy at which it waits when all places are taken
	const FName InTerror(TEXT("terror")), InAwe(TEXT("awe")), InChaos(TEXT("chaos"));
	const FName Poisoned(TEXT("poison")), Diseased(TEXT("disease"));
	// Names asked of every unit in every step: made once, not from text each time.
	const FName TagHero(TEXT("hero")), TagTitan(TEXT("titan")), TagSiege(TEXT("siege")), TagCavalry(TEXT("cavalry")), TagBuilder(TEXT("builder")), TagFlier(TEXT("flier")), RaceUndead(TEXT("undead")), RaceMachines(TEXT("machines"));
	const FName ImmuneFire(TEXT("immune-fire")), ImmuneMagic(TEXT("immune-magic"));
	const FName RecoveryLevel(TEXT("recovery-level")); // of the whole Elcor's Treasure, which keeps poison and disease away too

	double Number(const TCHAR* Mechanic, const TCHAR* Name) { return FWarCatalog::Get().Number(Mechanic, Name); }
	double Cell(const TCHAR* Mechanic, const TCHAR* Table, const FString& Row, int32 Column)
	{
		const FWarTable* Found = FWarCatalog::Get().Table(Mechanic, Table);
		return Found ? Found->At(Row, Column) : 0.0;
	}

	/** The word beside Key; empty when it is not there. */
	FString Word(const TCHAR* Mechanic, const TCHAR* Table, const FString& Key)
	{
		const FWarTable* Found = FWarCatalog::Get().Table(Mechanic, Table);
		const TArray<FString>* Row = Found ? Found->Rows.FindByPredicate([&](const TArray<FString>& Each) { return Each[0] == Key; }) : nullptr;
		return Row ? (*Row)[1] : FString();
	}

	/** The row of unit-spells: Unit, Spell, Mana, Points, Radius in cells, Stones, Seconds. */
	const TArray<FString>* SpellOf(FName Unit, FName Spell)
	{
		const FWarTable* Table = FWarCatalog::Get().Table(TEXT("spellcaster"), TEXT("unit-spells"));
		return Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Unit && FName(*Each[1]) == Spell; }) : nullptr;
	}

	/** The table of race bonuses has the short names of the manual. */
	FString Short(FName Race)
	{
		static const TMap<FName, FString> Names = {{TEXT("barbarians"), TEXT("Barb.")}, {TEXT("daemons"), TEXT("Daem.")}, {TEXT("dark-dwarves"), TEXT("D.Dwf.")},
			{TEXT("dark-elves"), TEXT("D.Elf")}, {TEXT("dwarves"), TEXT("Dwarf")}, {TEXT("fey"), TEXT("Fey")}, {TEXT("high-elves"), TEXT("H.Elf")}, {TEXT("humans"), TEXT("Hum.")},
			{TEXT("minotaurs"), TEXT("Mino.")}, {TEXT("orcs"), TEXT("Orc")}, {TEXT("undead"), TEXT("Und.")}, {TEXT("wood-elves"), TEXT("W.Elf")}};
		return Names.FindRef(Race);
	}

	FName RaceOf(const UWarUnit& Unit) { return WarRules::RaceOf(Unit.UnitType()); }

	/** Engines and golems: the mark C in Army.cfg of WBC2. */
	bool IsMachine(const UWarUnit& Unit) { return Unit.Has(TagSiege) || RaceOf(Unit) == RaceMachines; }

	/** Heroes, titans, machines and the Undead feel nothing. */
	bool FeelsNothing(const UWarUnit& Unit)
	{
		return Unit.Has(TagHero) || Unit.Has(TagTitan) || IsMachine(Unit) || RaceOf(Unit) == RaceUndead;
	}

	/** What the race of a unit does with an effect on it: its Resistance after that, or nothing for one it never feels. */
	TOptional<float> Withstands(const FString& Rule, float Resistance)
	{
		if (Rule == TEXT("immune")) { return {}; }
		return Rule == TEXT("none") ? 0.f : Resistance + FCString::Atof(*Rule);
	}

	/** The row of fear-effect by-race: Race, Effect, Resistance, Times as long. */
	const TArray<FString>* Bears(const UWarUnit& Unit, FName Effect)
	{
		static const FWarTable* Table = FWarCatalog::Get().Table(TEXT("fear-effect"), TEXT("by-race"));
		return Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == RaceOf(Unit) && FName(*Each[1]) == Effect; }) : nullptr;
	}

	/** Alive, and not inside a building: only then it can fight and be fought. */
	bool IsOut(const UWarBody& Body) { return Body.IsAlive() && Body.IsOnMap(); }

	/** The part of it that one at From strikes: the near side of a building. */
	float SwingRoom(float Radius)
	{
		return FMath::Min(0.45f * Radius, 28.f);
	}

	void SetRoom(UWarBody& Body, bool bSwing)
	{
		UWarUnit* Unit = Cast<UWarUnit>(&Body);
		if (Unit && Unit->Character())
		{
			Body.GetWorld()->GetSubsystem<URTSUnitMovement>()->SetSwingRoom(*Unit->Character(), bSwing ? SwingRoom(Body.Radius()) : 0.f);
		}
	}

	FVector Front(const UWarBody& Body, const FVector& From) { return Body.IsA<UWarUnit>() ? Body.Place() : Body.EdgeFrom(From); }

	bool IsWall(const UWarBody& Body)
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
		return Building && !Building->Plan().Wall.IsNone();
	}
}

bool UWarCombat::FLead::IsThere() const { return Hero.IsValid() && Hero->IsAlive(); }

void UWarCombat::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (!Match)
	{
		return;
	}
	const auto Chosen = [](const TCHAR* Name) { return float(Number(TEXT("target-choice"), Name)); };
	Choice = {Chosen(TEXT("base")), Chosen(TEXT("distance")), Chosen(TEXT("attacker")), Chosen(TEXT("harmless")), Chosen(TEXT("near-cells")), Chosen(TEXT("look-seconds")),
		Chosen(TEXT("lose-cells")), Chosen(TEXT("post-cells")), Chosen(TEXT("guard-cells")), Chosen(TEXT("flee-cells")), Chosen(TEXT("engine-back-cells")), Chosen(TEXT("alarm-seconds"))};
	if (const FWarTable* Mana = FWarCatalog::Get().Table(TEXT("spellcaster"), TEXT("unit-mana")))
	{
		for (const TArray<FString>& Row : Mana->Rows)
		{
			Casters.Add(FName(*Row[0]), {FCString::Atof(*Row[1]), FCString::Atof(*Row[2]), FCString::Atof(*Row[3]), {}});
		}
	}
	if (const FWarTable* Self = FWarCatalog::Get().Table(TEXT("spellcaster"), TEXT("self-cast")))
	{
		const FName Whom[] = {TEXT("enemies"), TEXT("hurt"), TEXT("afraid"), TEXT("fire"), TEXT("mana"), TEXT("both")}; // as EWhom
		for (const TArray<FString>& Row : Self->Rows)
		{
			const TArray<FString>* Spell = SpellOf(FName(*Row[0]), FName(*Row[1]));
			const int32 Who = MakeArrayView(Whom).Find(FName(*Row[2]));
			if (FMana* Caster = Casters.Find(FName(*Row[0])); Caster && Spell && Who != INDEX_NONE)
			{
				Caster->Self.Add({FName(*Row[1]), EWhom(Who), FCString::Atoi(*Row[3]), FCString::Atof(*Row[4]) * War::Cell, FCString::Atof(*Row[5]), FCString::Atof(*(*Spell)[2])});
			}
		}
	}
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Killed, UWarBody* By)
	{
		const UWarUnit* Killer = ::Cast<UWarUnit>(By);
		if (Killer && Killer->IsAlive() && Killed.IsA<UWarUnit>() && Killer->IsEnemyOf(Killed))
		{
			GiveMana(*Killer, FWarArms::Of(Killer->UnitType()).KillMana);
		}
	});

	Match->Teach(EWarOrder::Attack, [this](UWarUnit& Unit, FWarOrder& Order, float) { return DoAttack(Unit, Order); });
	Match->Teach(EWarOrder::AttackMove, [this](UWarUnit& Unit, FWarOrder& Order, float) { return DoAttackMove(Unit, Order); });
	Match->Teach(EWarOrder::Hold, [this](UWarUnit& Unit, FWarOrder&, float) { return DoHold(Unit); });
	Match->Teach(EWarOrder::Patrol, [this](UWarUnit& Unit, FWarOrder& Order, float) { return DoPatrol(Unit, Order); });
	Match->Teach(EWarOrder::Guard, [this](UWarUnit& Unit, FWarOrder& Order, float) { return DoGuard(Unit, Order); });
	Match->Teach(EWarOrder::Cast, [this](UWarUnit& Unit, FWarOrder& Order, float) { return DoCast(Unit, Order); });
	Match->TeachClick(100, [this](const UWarUnit& Unit, UWarBody* Target, const FVector&, FWarOrder& Out)
	{
		Out.Kind = EWarOrder::Attack;
		Out.Target = Target;
		return Target && Unit.IsEnemyOf(*Target) && CanAttack(Unit, *Target);
	});
	Match->TeachCommand(TEXT("stance"), [this](AWarSide& Side, const FWarCommand& Wanted) -> FString
	{
		const int64 Stance = StaticEnum<EWarStance>()->GetValueByNameString(Wanted.What.ToString());
		if (Stance == INDEX_NONE)
		{
			return FString::Printf(TEXT("There is no stance %s"), *Wanted.What.ToString());
		}
		TArray<TObjectPtr<UWarBody>> Bodies = Wanted.Units;
		Bodies.Add(Wanted.Subject);
		for (UWarBody* Body : Bodies)
		{
			if (IsValid(Body) && Body->GetSide() == Side.Number)
			{
				SetStance(*Body, EWarStance(Stance));
			}
		}
		return FString();
	});

	Match->OnAdded.AddLambda([this](UWarBody& Body)
	{
		GatheredAt = -1.0;
		State(Body);
		const UWarUnit* Unit = Cast<UWarUnit>(&Body);
		if (Unit && Body.Stance == EWarStance::Standard)
		{
			Body.Stance = Unit->Has(TagBuilder) ? EWarStance::Cowardly : Casters.Contains(Body.Type) ? EWarStance::Magic : EWarStance::Standard;
		}
	});
	Match->OnSideChanged.AddLambda([this](UWarBody&, int32) { GatheredAt = -1.0; });
	Match->OnRemoved.AddLambda([this](UWarBody& Body)
	{
		GatheredAt = -1.0;
		States.Remove(&Body);
	});
	Match->OnHurt.AddLambda([this](UWarBody& Body, float Amount, UWarBody* By)
	{
		FState& Mine = State(Body);
		Mine.Attacker = By;
		Mine.HurtAt = Now();
		Wounded(Body, Mine, Amount, By);
		if (UWarUnit* Unit = ::Cast<UWarUnit>(&Body)) { DrinkAlone(*Unit); }
	});
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Body, UWarBody*) { BurstApart(Body); });
	Match->OnOrderEnded.AddLambda([this](UWarUnit& Unit, const FWarOrder& Ended)
	{
		FState& Mine = State(Unit);
		Drop(Unit, Mine);
		Mine.Post = Unit.Place();
		Mine.bErrand = Mine.bTurn = false;
		Mine.WaitUntil = Mine.SeatUntil = 0.0;
		Mine.Breach = nullptr;
		Mine.bRound = Mine.bRound && Unit.Doing(EWarOrder::Patrol);
	});
	Match->On(EWarPhase::Combat).AddUObject(this, &UWarCombat::Step);
	Match->OnPart().AddWeakLambda(this, [this](int32 Part, float Seconds)
	{
		WAR_TIME(Combat);
		Turn(Part, Seconds);
	});
}

bool UWarCombat::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

UWarCombat::FState& UWarCombat::State(const UWarBody& Body)
{
	TUniquePtr<FState>& Mine = States.FindOrAdd(&Body);
	if (!Mine)
	{
		Mine = MakeUnique<FState>();
		Mine->Post = Mine->Walked = Body.Place();
		Mine->LookAt = Now() + (States.Num() % 5) * War::StepSeconds; // not all in the same step
		Mine->Mana = StartMana(Body);
	}
	return *Mine;
}

const UWarCombat::FState* UWarCombat::Known(const UWarBody& Body) const
{
	const TUniquePtr<FState>* Mine = States.Find(&Body);
	return Mine ? Mine->Get() : nullptr;
}

// What is asked from outside

UWarBody* UWarCombat::Victim(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	UWarBody* Found = Mine ? Mine->Victim.Get() : nullptr;
	return Found && IsOut(*Found) ? Found : nullptr;
}

FName UWarCombat::Dread(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine ? Mine->Dread : FName();
}

float UWarCombat::Resistance(const UWarUnit& Unit) const
{
	static const FWarTable* Table = FWarCatalog::Get().Table(TEXT("fear-effect"), TEXT("resistance"));
	static const float Usual = Number(TEXT("fear-effect"), TEXT("resistance")), Most = Number(TEXT("unit-experience"), TEXT("most"));
	const FString Name = Unit.Type.ToString();
	const TArray<FString>* Row = Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return Each[0] == Name; }) : nullptr;
	const float Born = Unit.Has(TagHero) ? Unit.UnitType().Skill(EWarSkill::Resistance) : Row ? FCString::Atof(*(*Row)[1]) : Usual;
	const float Own = FMath::Min(Born + Unit.MoreResistance, FMath::Max(Born, Most)) + Charmed(Unit, TEXT("resistance")) + Unit.Learned().Items.Bonus(EWarSkill::Resistance);
	const FLead* Lead = Leads.Find(Unit.GetSide());
	return Lead && Lead->IsThere() && Dread(Unit) != InChaos ? FMath::Max(Own, float(Lead->Resistance)) : Own;
}

int32 UWarCombat::RaceCombat(FName SideRace, FName HeroRace, bool bMachine)
{
	if (bMachine && HeroRace == TEXT("dark-dwarves"))
	{
		return Number(TEXT("race-bonus"), TEXT("machines"));
	}
	static const FWarTable* Table = FWarCatalog::Get().Table(TEXT("race-bonus"), TEXT("combat-by-hero-race"));
	const FString Row = Short(SideRace);
	const int32 Column = Table ? Table->Columns.IndexOfByKey(Short(HeroRace)) : INDEX_NONE;
	return Column != INDEX_NONE && !Row.IsEmpty() ? int32(Table->At(Row, Column)) : 0;
}

float UWarCombat::Mana(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine ? Mine->Mana : 0.f;
}

void UWarCombat::GiveMana(const UWarBody& Body, float Points)
{
	if (const FMana* Caster = CasterOf(Body))
	{
		FState& Mine = State(Body);
		Mine.Mana = FMath::Min(Mine.Mana + Points, Caster->Most + Mine.MoreMana);
	}
}

float UWarCombat::MostMana(const UWarBody& Body) const
{
	const FMana* Caster = CasterOf(Body);
	const FState* Mine = Known(Body);
	return Caster ? Caster->Most + (Mine ? Mine->MoreMana : 0) : 0.f;
}

FName UWarCombat::Illness(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine ? Mine->Ill : FName();
}

int32 UWarCombat::Weakened(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine ? Mine->IllPoints : 0;
}

bool UWarCombat::Berserk(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine && Now() < Mine->BerserkUntil;
}

bool UWarCombat::Alight(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine && Now() < Mine->AlightUntil;
}

bool UWarCombat::Drinks(const UWarUnit& Unit)
{
	static const FName Dwarves(TEXT("dwarves"));
	return Unit.IsAlive() && RaceOf(Unit) == Dwarves && !Unit.Has(TagHero) && !Unit.Has(TagTitan) && !Unit.Has(TagSiege) && !Unit.Has(TagFlier);
}

bool UWarCombat::Drunk(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine && Now() < Mine->DrunkUntil;
}

bool UWarCombat::Drink(UWarUnit& Unit)
{
	if (!Drinks(Unit) || Drunk(Unit))
	{
		return false;
	}
	static const float Lasts = Number(TEXT("dwarven-brew"), TEXT("seconds"));
	State(Unit).DrunkUntil = Now() + Lasts;
	OnTouch.Broadcast(&Unit, TEXT("dwarven-brew"), Unit);
	return true;
}

void UWarCombat::DrinkAlone(UWarUnit& Unit)
{
	static const FName Brew(TEXT("dwarven-brew"));
	static const int32 Gold = Number(TEXT("dwarven-brew"), TEXT("gold"));
	const AWarSide* Side = Match->Side(Unit.GetSide());
	if (Side && Side->bComputer && Side->Known.Contains(Brew) && Side->Stock.Gold >= Gold)
	{
		Drink(Unit); // it must have the gold, but does not pay it (0x51e2e0)
	}
}

bool UWarCombat::Fireproof(const UWarBody& Body) const
{
	const FState* Mine = Known(Body);
	return Mine && Now() < Mine->FireproofUntil;
}

void UWarCombat::SetStance(UWarBody& Body, EWarStance Stance)
{
	Body.Stance = Stance;
	FState& Mine = State(Body);
	Mine.Post = Body.Place();
	Mine.bErrand = false;
	UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (Unit && !Unit->Now())
	{
		Drop(Body, Mine);
		Unit->Halt();
	}
}

bool UWarCombat::CanAttack(const UWarBody& By, const UWarBody& Target) const
{
	FWarFighter Mine = Fighter(By);
	Mine.bCannotShoot = false; // Awe passes
	return IsOut(Target) && Target.GetSide() != By.GetSide() && WarRules::CanStrike(Mine, Fighter(Target));
}

float UWarCombat::DamagePerSecond(const UWarBody& By, const UWarBody& Against) const
{
	return WarRules::DamagePerSecond(Fighter(By), Fighter(Against));
}

float UWarCombat::DamagePerSecond(FName By, FName Against)
{
	const auto Paper = [](FName Id, FWarFighter& Out)
	{
		const FWarCatalog& Values = FWarCatalog::Get();
		const FWarUnitType* Unit = Values.Unit(Id);
		const FWarBuildingType* Building = Unit ? nullptr : Values.Building(Id);
		if (Unit || Building)
		{
			Out = Unit ? WarRules::OnPaper(*Unit) : WarRules::OnPaper(*Building, true);
		}
		return Unit || Building;
	};
	FWarFighter Mine, Theirs;
	return Paper(By, Mine) && Paper(Against, Theirs) ? WarRules::DamagePerSecond(Mine, Theirs) : 0.f;
}

float UWarCombat::SecondsToKill(const UWarBody& By, const UWarBody& Against) const
{
	const float Each = DamagePerSecond(By, Against);
	return Each > 0.f ? Against.Hits / Each : MAX_flt;
}

// Who stands where

float UWarCombat::GroundOf(const UWarBody& Body)
{
	return Body.Place().Z - (Body.IsA<UWarUnit>() ? Body.GetOwner()->GetSimpleCollisionHalfHeight() : 0.f);
}

float UWarCombat::TopOf(const UWarBody& Body)
{
	const float Tall = 2.f * Body.GetOwner()->GetSimpleCollisionHalfHeight();
	return GroundOf(Body) + (Body.IsA<UWarUnit>() ? Tall : FMath::Max(Tall, BuildingTop));
}

void UWarCombat::Gather() const
{
	if (GatheredAt == Match->Seconds())
	{
		return;
	}
	WAR_TIME(Gather);
	GatheredAt = Match->Seconds();
	for (auto& Place : Grid)
	{
		Place.Value.Reset();
	}
	Wide.Reset();
	for (UWarBody* Body : Match->Bodies())
	{
		if (IsValid(Body) && Body->IsAlive())
		{
			const FVector At = Body->Place();
			const bool bUnit = Body->IsA<UWarUnit>();
			const FSpot Spot = {Body, FVector2D(At), Reach(*Body), bUnit ? Body->Radius() : 0.f, Body->GetSide(), bUnit};
			if (bUnit)
			{
				Grid.FindOrAdd(FIntPoint(FMath::FloorToInt32(At.X / GridSide), FMath::FloorToInt32(At.Y / GridSide))).Add(Spot);
			}
			else
			{
				Wide.Add(Spot);
			}
		}
	}
}

float UWarCombat::FSpot::DistanceTo(const FVector& From) const
{
	return bUnit ? FMath::Max(float(FVector2D::Distance(At, FVector2D(From))) - Radius, 0.f) : Body->DistanceTo(From);
}

void UWarCombat::Near(const FVector& At, float Radius, TFunctionRef<void(UWarBody&)> Do) const
{
	Spots(At, Radius, [&](const FSpot& Spot)
	{
		if (IsOut(*Spot.Body) && Spot.DistanceTo(At) <= Radius)
		{
			Do(*Spot.Body);
		}
	});
}

void UWarCombat::Spots(const FVector& At, float Radius, TFunctionRef<void(const FSpot&)> Do) const
{
	Gather();
	// First the plain numbers; the exact edge is asked only of those that pass.
	const FVector2D Flat(At);
	const auto Offer = [&](const FSpot& Spot)
	{
		if (FVector2D::DistSquared(Flat, Spot.At) <= FMath::Square(double(Radius) + Spot.Reach))
		{
			Do(Spot);
		}
	};
	const float Out = Radius + 200.f; // the widest unit, and its last steps
	const auto Line = [](double Value) { return FMath::FloorToInt32(Value / GridSide); };
	for (int32 X = Line(At.X - Out); X <= Line(At.X + Out); ++X)
	{
		for (int32 Y = Line(At.Y - Out); Y <= Line(At.Y + Out); ++Y)
		{
			if (const auto* Here = Grid.Find(FIntPoint(X, Y)))
			{
				for (const FSpot& Spot : *Here) { Offer(Spot); }
			}
		}
	}
	for (const FSpot& Spot : Wide) { Offer(Spot); }
}

float UWarCombat::Reach(const UWarBody& Body)
{
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	if (!Building)
	{
		return Body.Radius() + 1.f;
	}
	double Far = 0.0; // the corner of its ground farthest from its middle
	for (const FBox2D& Each : Building->Plan().Blocks)
	{
		Far = FMath::Max(Far, FVector2D(FMath::Max(FMath::Abs(Each.Min.X), FMath::Abs(Each.Max.X)), FMath::Max(FMath::Abs(Each.Min.Y), FMath::Abs(Each.Max.Y))).Size());
	}
	return float(Far) + 1.f;
}

// What counts about a body

const UWarCombat::FLearned& UWarCombat::LearnedBy(const UWarUnit& Unit) const
{
	return LearnedBy(Unit.UnitType(), Unit.GetSide());
}

const UWarCombat::FLearned& UWarCombat::LearnedBy(const FWarUnitType& Type, int32 Number) const
{
	static const FLearned Nothing;
	const AWarSide* Side = Match->Side(Number);
	if (!Side || Side->Known.IsEmpty())
	{
		return Nothing;
	}
	FLearned& Mine = Learned.FindOrAdd({Side->Number, Type.Id});
	if (Mine.Count != Side->KnownStamp())
	{
		const UWarBuildings& Rules = *GetWorld()->GetSubsystem<UWarBuildings>();
		const auto Get = [&](const TCHAR* Stat) { return FMath::RoundToInt32(Rules.LearnedFor(Side->Number, Stat, &Type)); };
		Mine = {Side->KnownStamp(), Get(TEXT("damage")), Get(TEXT("range")), Get(TEXT("armor")), Get(TEXT("speed")), Get(TEXT("morale")), Get(TEXT("combat")),
			Get(TEXT("missile-resistance")), Get(TEXT("against-missile-units")), Get(TEXT("disease")), Get(TEXT("against-units")), Get(TEXT("against-undead")), Get(TEXT("flaming")), Get(TEXT("mana"))};
	}
	return Mine;
}

FIntPoint UWarCombat::Morale(const UWarBody& Body, const FState* Mine) const
{
	const FLead* Lead = Leads.Find(Body.GetSide());
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (!Mine || !Unit || Unit->Has(TagHero) || !Lead || !Lead->IsThere())
	{
		return FIntPoint::ZeroValue;
	}
	FIntPoint Bonus = Mine->MoraleUntil > Now() ? Lead->Inside : Lead->Outside;
	if (RaceOf(*Unit) == RaceUndead)
	{
		Bonus = Bonus / 2;
	}
	return Bonus + FIntPoint(IsMachine(*Unit) ? Lead->MachineCombat : Lead->RaceCombat, 0);
}

void UWarCombat::Equip(FWarFighter& Made, const FLearned& Has)
{
	static const int32 MostArmor = Number(TEXT("research"), TEXT("armor-most"));
	Made.bResistsMissiles |= Has.ResistsMissiles > 0;
	Made.MoreAgainstShooters = Has.AgainstShooters;
	Made.MoreAgainstUnits = Has.AgainstUnits;
	Made.MoreAgainstUndead = Has.AgainstUndead;
	Made.bFlaming = Has.Flaming > 0;
	Made.Disease = FMath::Max(Made.Disease, Has.Disease);
	Made.Damage += Made.Damage > 0 ? Has.Damage : 0;
	Made.Range += Made.Range > 0 ? Has.Range : 0;
	for (int32& Each : Made.Armor)
	{
		Each = FMath::Max(Each, FMath::Min(Each + Has.Armor, MostArmor));
	}
}

FWarFighter UWarCombat::Newcomer(const FWarUnitType& Type, int32 Side) const
{
	FWarFighter Made = WarRules::OnPaper(Type);
	const FLearned& Has = LearnedBy(Type, Side);
	Made.Combat += Has.Combat;
	Made.Speed += Made.Speed > 0.f ? Has.Speed : 0;
	Equip(Made, Has);
	return Made;
}

int32 UWarCombat::MoraleOf(const UWarUnit& Hero) const
{
	const FLead* Lead = Leads.Find(Hero.GetSide());
	return Hero.UnitType().Skill(EWarSkill::Morale) + Hero.Learned().Items.Bonus(EWarSkill::Morale) + LearnedBy(Hero).Morale + Charmed(Hero, TEXT("morale")) + (Lead ? Lead->Lords : 0);
}

FWarFighter UWarCombat::Fighter(const UWarBody& Body) const
{
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	const FWarSheet* Sheet = Body.Sheet();
	FWarFighter Made;
	Made.bBuilding = !Unit;
	if (Sheet)
	{
		Made = WarRules::OnPaper(*Sheet, !Unit);
	}
	Made.Height = GroundOf(Body);
	if (!Unit || !Sheet)
	{
		Made.Combat += FWarComputerLevel::Of(Match->Side(Body.GetSide())).BuildingCombat;
		if (const UWarBuilding* Building = Cast<UWarBuilding>(&Body); Building && !Building->Crew.IsEmpty())
		{
			UWarGarrison::Strengthen(*Building, Made);
		}
		if (const FState* Spells = Known(Body)) { Enchant(Made, *Spells); }
		return Made;
	}
	const FState* Mine = Known(Body);
	const bool bLost = Mine && Mine->Dread == InChaos;
	if (Unit->Upon())
	{
		static const float Level = Number(TEXT("high-ground"), TEXT("level-cm"));
		Made.bUp = true;
		Made.Height += Level; // a wall is lower than a hill, but counts as one
	}
	Made.Speed = Unit->SpeedPoints();
	Made.Combat += Unit->MoreCombat;
	const int32 Own = Made.Combat;
	const bool bFireproof = Mine && Now() < Mine->FireproofUntil;
	const int32 Weaker = Mine ? Mine->IllPoints : 0;
	static const int32 Passes = Number(TEXT("disease"), TEXT("passed-on"));
	Made.Disease = FMath::Max(Made.Disease, Mine && Mine->Ill == Diseased ? Passes : 0);
	const FWarHero& He = Unit->Learned();
	static const FName HisOwn(TEXT("own")), AgainstUndead(TEXT("against-undead"));
	if (!He.Abilities.IsEmpty())
	{
		Made.Assassin = He.Gift(TEXT("assassin"), HisOwn);
		Made.Drain = He.Gift(TEXT("drain"), HisOwn);
		Made.bKindles = He.Gift(TEXT("kindles"), HisOwn) > 0.0;
	}
	Made.Combat += He.Items.Bonus(EWarSkill::Combat);
	if (!He.Items.Places.IsEmpty())
	{
		static const float Both = WarItems::Number(TEXT("both-drains"));
		const float Drinks = He.Items.Gift(TEXT("drain"));
		Made.Assassin += He.Items.Gift(TEXT("assassin"));
		Made.Drain = Made.Drain > 0.f && Drinks > 0.f ? Both : Made.Drain + Drinks;
	}
	if (Mine && Now() < Mine->BerserkUntil)
	{
		static const TArray<FString>* Row = SpellOf(TEXT("goblin-shaman"), TEXT("berserker"));
		static const int32 Wild = Row ? FCString::Atoi(*(*Row)[3]) : 0;
		Made.Combat += Wild + Mine->Wilder.X;
	}
	if (Mine && Now() < Mine->DrunkUntil)
	{
		static const int32 Brave = Number(TEXT("dwarven-brew"), TEXT("combat"));
		Made.Combat += Brave;
	}
	Made.Combat += (Mine ? Mine->Morphed[0] + Charmed(*Mine, TEXT("combat")) : 0) + ForDaemons(*Unit, TEXT("combat"));
	const FLearned& Has = LearnedBy(*Unit);
	Made.Combat = FMath::Max(Made.Combat + Morale(Body, Mine).X + GetWorld()->GetSubsystem<UWarWeather>()->CombatOf(Body) + Has.Combat - Weaker, 1);
	if (bLost)
	{
		Made.Combat = FMath::Min(Made.Combat, Own); // a bonus still makes up for a disease (0x512a20)
		FMemory::Memzero(Made.Armor);
		Made.Armor[int32(EWarDamage::Fire)] = bFireproof ? Immune : 0;
		return Made;
	}
	Equip(Made, Has);
	Made.MoreAgainstUndead += He.Gift(AgainstUndead, HisOwn);
	if (Mine) { Enchant(Made, *Mine); }
	if (bFireproof || He.Items.Gift(ImmuneFire) > 0.0)
	{
		Made.Armor[int32(EWarDamage::Fire)] = Immune;
	}
	if (He.Items.Gift(ImmuneMagic) > 0.0)
	{
		Made.Armor[int32(EWarDamage::Magic)] = Immune;
	}
	if (Mine && !Mine->Dread.IsNone())
	{
		Made.DamageShare = Cell(TEXT("fear-effect"), TEXT("effects"), Mine->Dread.ToString(), 4);
		Made.HitLoss = 20.f;
		Made.bCannotShoot = Mine->Dread == InAwe && Made.Range > 0;
	}
	return Made;
}

// One fight

bool UWarCombat::InReach(const UWarBody& Body, const UWarBody& Target) const
{
	const FWarFighter Mine = Fighter(Body), Theirs = Fighter(Target);
	const float Apart = Target.DistanceTo(Body.Place()) - (Mine.bBuilding ? 0.f : Body.Radius());
	return WarRules::CanStrike(Mine, Theirs) && Apart <= WarRules::Reach(Mine, Theirs) && Apart >= WarRules::LeastReach(Mine) && GetWorld()->GetSubsystem<UWarSight>()->Sees(Body.GetSide(), Target);
}

FVector2f UWarCombat::ShotReach(const UWarBody& Body) const
{
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	if (!Body.Sheet() || !Body.IsAlive() || !Body.IsOnMap() || (Building && !Building->IsFinished()))
	{
		return FVector2f::ZeroVector;
	}
	const FWarFighter Mine = Fighter(Body);
	if (Mine.Damage <= 0 || Mine.Range <= 0 || !Mine.Arms || !Mine.Missile)
	{
		return FVector2f::ZeroVector;
	}
	const float Edge = Mine.bBuilding ? 0.f : Body.Radius(), Least = WarRules::LeastReach(Mine);
	return FVector2f(Least > 0.f ? Least + Edge : 0.f, WarRules::Reach(Mine, Mine) + Edge); // against itself: the same height
}

void UWarCombat::Fight(UWarBody& Body, FState& Mine, UWarBody& Target, bool bWalk)
{
	Mine.Victim = &Target;
	if (Swing(Body, Mine) || (bWalk && FallsBack(Body, Mine, Target)))
	{
		return;
	}
	if (InReach(Body, Target))
	{
		Mine.SeatUntil = 0.0;
		if (Now() >= Mine.EndsAt)
		{
			Begin(Body, Mine, Target);
		}
		return;
	}
	UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (!Unit || !bWalk || Now() < Mine.WaitUntil)
	{
		return;
	}
	const FWarFighter Self = Fighter(Body);
	const float Reach = WarRules::Reach(Self, Fighter(Target));
	const bool bSees = GetWorld()->GetSubsystem<UWarSight>()->Sees(Body.GetSide(), Target);
	if (bSees && Target.DistanceTo(Body.Place()) - Body.Radius() <= Reach)
	{
		Unit->Walk(Unit->Place()); // too near for a siege weapon, or awed: it stands
		return;
	}
	const bool bByHand = Self.Range <= 0 && Target.IsA<UWarUnit>();
	const bool bNear = bByHand && FVector::Dist2D(Unit->Place(), Target.Place()) < SeatFrom + Target.Radius();
	if (!bNear && Mine.SeatTarget != &Target)
	{
		Mine.SeatUntil = 0.0;
	}
	if ((bNear ? TakeSeat(*Unit, Mine, Target, Reach) : Unit->WalkTo(Target, bSees ? Reach : 0.f)) == EWarWalk::Blocked) // nearer, until he sees it
	{
		Mine.SeatUntil = 0.0;
		// The places around the target are taken: it asks for a way again in a while.
		Unit->Halt();
		Mine.WaitUntil = Now() + TryAgain;
		LookForBreach(*Unit, Mine, Target.Place());
	}
}

bool UWarCombat::FallsBack(UWarBody& Body, FState& Mine, const UWarBody& Target)
{
	UWarUnit* Unit = Cast<UWarUnit>(&Body);
	Unit = Unit && Unit->Has(TagSiege) ? Unit : nullptr;
	const FWarFighter Self = Unit ? Fighter(Body) : FWarFighter();
	const float Least = Unit && Self.Arms ? WarRules::LeastReach(Self) : 0.f;
	if (Least <= 0.f || Unit->Stance == EWarStance::StandGround)
	{
		return false;
	}
	if (Now() < Mine.BackUntil && Unit->Walk(Mine.Back, 50.f) == EWarWalk::Walking)
	{
		return true;
	}
	// Away from all who are too near, most from the nearest.
	const FVector From = Unit->Place();
	const float Own = Unit->Radius(), Arrived = InReach(Body, Target) ? FMath::Min(Choice.EngineBackCells * War::Cell, Least) : Least;
	float Nearest = MAX_flt;
	FVector Away = FVector::ZeroVector;
	Near(From, Least + Own, [&](UWarBody& Other)
	{
		if (Other.IsA<UWarUnit>() && Unit->IsEnemyOf(Other) && CanAttack(Other, Body))
		{
			const float Apart = FMath::Max(Other.DistanceTo(From) - Own, 1.f);
			Nearest = FMath::Min(Nearest, Apart);
			Away += (From - Other.Place()).GetSafeNormal2D() / Apart;
		}
	});
	if (Nearest >= Arrived)
	{
		return false;
	}
	Away = Away.GetSafeNormal2D();
	Away = Away.IsNearlyZero() ? -Unit->Facing().Vector().GetSafeNormal2D() : Away;
	const float Far = Least - Nearest + War::Cell;
	for (const float Turn : {0.f, 50.f, -50.f, 100.f, -100.f}) // a wall behind it: along that
	{
		const FVector Goal = URTSUnitOrders::WalkableGoal(Unit->GetOwner(), From + Away.RotateAngleAxis(Turn, FVector::UpVector) * Far);
		if (FVector::Dist2D(Goal, From) > FMath::Min(Far * 0.5f, 2.f * War::Cell) && Unit->Walk(Goal, 50.f) == EWarWalk::Walking)
		{
			Mine.Back = Goal;
			Mine.BackUntil = Now() + BackSeconds;
			return true;
		}
	}
	return false; // no way out: it stays, and shoots if it can
}

UWarBody* UWarCombat::Seat(const UWarUnit& Unit, const FState& Mine) const
{
	UWarBody* Foe = Mine.SeatUntil > Now() ? Mine.SeatTarget.Get() : nullptr;
	return Foe && IsOut(*Foe) && Unit.IsEnemyOf(*Foe) ? Foe : nullptr;
}

FVector UWarCombat::Lead(const UWarUnit& Unit, const UWarBody& Foe) const
{
	const FVector Way = Foe.GetOwner()->GetVelocity() * FVector(SeatAhead, SeatAhead, 0.f), From = Unit.Place();
	const bool bAway = !Way.IsNearlyZero() && (Way | (Foe.Place() - From)) > 0.0;
	const URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>();
	return bAway && Unit.Character() && Army->IsOpen(*Unit.Character(), From, Foe.Place() + Way) ? Way : FVector::ZeroVector;
}

bool UWarCombat::TakeAir(UWarUnit& Unit, FState& Mine, UWarBody& Target, float Reach, EWarWalk& Went)
{
	const FWarOrder* Order = Unit.Now();
	const bool bOnlyHim = Order && Order->Kind == EWarOrder::Attack;
	const FVector From = Unit.Place();
	const FVector2D Here(From);
	const double Radius = Unit.Radius(), Own = Radius * RTSUnitSpacing::AirShare;
	const FWarFighter Self = Fighter(Unit);
	const bool bPost = !Order && Unit.Stance == EWarStance::Defensive && !Berserk(Unit);
	TArray<RTSUnitWay::FClosed> Taken; // where others hang, or will
	TMap<const UWarBody*, int32> Has;  // how many of its own side are at each enemy
	TArray<UWarBody*, TInlineAllocator<32>> Foes = {&Target};
	Near(From, SeatFar + Radius, [&](UWarBody& Other)
	{
		const UWarUnit* Them = Cast<UWarUnit>(&Other);
		if (!Them || Them == &Unit) { return; }
		if (Unit.IsEnemyOf(Other) && &Other != &Target && !bOnlyHim && Worth(Unit, Self, Other) && !(bPost && Other.DistanceTo(Mine.Post) > Choice.PostCells * War::Cell))
		{
			Foes.Add(&Other);
		}
		if (!Them->Has(TagFlier)) { return; }
		const FState* Theirs = Known(Other);
		const UWarBody* Foe = Theirs ? Seat(*Them, *Theirs) : nullptr;
		if (const UWarBody* His = Foe ? Foe : Theirs ? Theirs->Victim.Get() : nullptr; His && !Unit.IsEnemyOf(Other)) { ++Has.FindOrAdd(His); }
		Taken.Add({FVector2D(Foe ? Foe->Place() + Theirs->SeatOffset : Other.Place()), Own + Other.Radius() * RTSUnitSpacing::AirShare});
	});
	const auto Go = [&](UWarBody& Foe, const FVector2D& Place)
	{
		Mine.Victim = Mine.SeatTarget = &Foe;
		Mine.SeatOffset = FVector(Place, Foe.Place().Z) - Foe.Place();
		Mine.SeatUntil = Now() + SeatSeconds;
		Went = Unit.Walk(FVector(Place, From.Z) + Lead(Unit, Foe), Reach * 0.2f);
		return true;
	};
	const auto IsFree = [&](const FVector2D& Place) { return RTSUnitWay::IsClear(Taken, Place, Place, 2.0); };
	if (UWarBody* Old = Seat(Unit, Mine); Old && (!bOnlyHim || Old == &Target))
	{
		if (const FVector2D Place(Old->Place() + Mine.SeatOffset); IsFree(Place)) { return Go(*Old, Place); }
	}
	// The nearest place beside any of them, rather at one no other flier is after: so they go over the first line and spread out.
	UWarBody* Best = nullptr;
	FVector2D BestPlace = FVector2D::ZeroVector;
	double Least = MAX_dbl;
	for (UWarBody* Foe : Foes)
	{
		const FVector2D At(Foe->Place()), Back = (Here - At).GetSafeNormal();
		const double Out = Foe->Radius() + Radius + Reach * SeatReach * 0.9, Shared = AirShared * Has.FindRef(Foe);
		for (int32 Turn = 0; Turn < AirPlaces; ++Turn)
		{
			const FVector2D Place = At + Back.GetRotated(360.0 * Turn / AirPlaces) * Out;
			const double Way = FVector2D::Distance(Here, Place) + Shared - (Foe == &Target ? Radius : 0.0);
			if (Way < Least && IsFree(Place))
			{
				Least = Way;
				Best = Foe;
				BestPlace = Place;
			}
		}
	}
	return Best && Go(*Best, BestPlace);
}

EWarWalk UWarCombat::TakeSeat(UWarUnit& Unit, FState& Mine, UWarBody& Target, float Reach)
{
	if (EWarWalk Went; Unit.Has(TagFlier) && TakeAir(Unit, Mine, Target, Reach, Went))
	{
		return Went;
	}
	const FWarOrder* Order = Unit.Now();
	const bool bOnlyHim = Order && Order->Kind == EWarOrder::Attack; // the player chose him
	const FVector From = Unit.Place();
	const float Radius = Unit.Radius();
	const bool bFlies = Unit.Has(TagFlier);
	URTSUnitMovement& Army = *GetWorld()->GetSubsystem<URTSUnitMovement>();

	// Who stands is in the way. So is the place an ally walks to, unless this one is nearer to it: then the ally looks for another.
	// Who flies is in the way of fliers only.
	// Thus the first rank gets the front, and those behind it already turn to the sides while the armies come on.
	RTSUnitWay::FAsk Ask;
	TArray<UWarBody*, TInlineAllocator<32>> Enemies, Foes;
	Near(From, SeatFar + Radius, [&](UWarBody& Other)
	{
		const UWarUnit* Them = Cast<UWarUnit>(&Other);
		if (!Them || Them == &Unit) { return; }
		const bool bMeets = Them->Has(TagFlier) == bFlies;
		const double Touch = Radius + Other.Radius();
		const FVector2D At(Other.Place());
		if (Unit.IsEnemyOf(Other))
		{
			Enemies.Add(&Other);
			if (!Them->Upon() && bMeets) { Ask.Closed.Add({At, Touch}); }
			return;
		}
		if (Them->Upon() || !bMeets) { return; } // on a wall: the ground below is free
		const FState* Theirs = Known(Other);
		const UWarBody* Foe = Theirs ? Seat(*Them, *Theirs) : nullptr;
		if (!Foe)
		{
			if (!Them->Character() || !Army.IsWalking(*Them->Character())) { Ask.Closed.Add({At, Touch}); }
			return;
		}
		const FVector2D Place(Foe->Place() + Theirs->SeatOffset);
		if (FVector2D::DistSquared(At, Place) < FVector2D::DistSquared(FVector2D(From), Place)) { Ask.Closed.Add({Place, Touch}); }
	});

	const auto Take = [&](UWarBody& Foe, const FVector2D& Place)
	{
		Mine.Victim = Mine.SeatTarget = &Foe;
		Mine.SeatOffset = FVector(Place, Foe.Place().Z) - Foe.Place();
		Mine.SeatUntil = Now() + SeatSeconds;
	};
	// The place it has already, and otherwise the one straight ahead: most of the time no more is needed.
	const auto Straight = [&](UWarBody& Foe, const FVector2D& Place)
	{
		return RTSUnitWay::IsClear(Ask.Closed, FVector2D(From), Place, 2.0) && Army.IsOpen(*Unit.Character(), From, FVector(Place, From.Z));
	};
	UWarBody* Old = Seat(Unit, Mine);
	if (Old && (!bOnlyHim || Old == &Target))
	{
		const FVector2D Place(Old->Place() + Mine.SeatOffset);
		if (Straight(*Old, Place))
		{
			Take(*Old, Place);
			return Unit.Walk(FVector(Place, From.Z) + Lead(Unit, *Old), Reach * 0.2f);
		}
		if (Now() < Mine.SeatLook && RTSUnitWay::IsClear(Ask.Closed, Place, Place, 2.0) && Army.IsWalking(*Unit.Character()))
		{
			Mine.Victim = Old;
			Mine.SeatUntil = Now() + SeatSeconds;
			return EWarWalk::Walking; // on its way round the others
		}
	}
	const FVector Ahead = Target.Place() + (From - Target.Place()).GetSafeNormal2D() * (Target.Radius() + Radius + Reach * SeatReach * 0.9f);
	if (Straight(Target, FVector2D(Ahead)))
	{
		Take(Target, FVector2D(Ahead));
		return Unit.Walk(FVector(Ahead.X, Ahead.Y, From.Z) + Lead(Unit, Target), Reach * 0.2f);
	}
	Mine.SeatUntil = 0.0;
	if (!Unit.Character())
	{
		return EWarWalk::Blocked;
	}
	if (Now() < Mine.SeatNext)
	{
		return EWarWalk::Walking; // it looked a moment ago, and goes on as it did
	}
	// Whom it may turn to by itself: never farther from its post than its stance lets it go.
	const FWarFighter Self = Fighter(Unit);
	const bool bPost = !Order && Unit.Stance == EWarStance::Defensive && !Berserk(Unit);
	const auto May = [&](const UWarBody& Foe)
	{
		return Worth(Unit, Self, Foe) && !(bPost && Foe.DistanceTo(Mine.Post) > Choice.PostCells * War::Cell);
	};
	for (UWarBody* Enemy : Enemies)
	{
		if (Enemy == &Target || (!bOnlyHim && May(*Enemy)))
		{
			const double Touch = Radius + Enemy->Radius();
			Ask.Ends.Add({FVector2D(Enemy->Place()), Touch + 2.0, Touch + Reach * SeatReach});
			Foes.Add(Enemy);
		}
	}
	Ask.From = FVector2D(From);
	Ask.Far = SeatFar;
	Ask.Cell = FMath::Clamp(Radius * 0.6, 20.0, 45.0);
	TArray<FVector2D> Points;
	int32 End = INDEX_NONE;
	const RTSUnitWay::EFound Found = Army.FindRound(*Unit.Character(), Ask, Points, End);
	Mine.SeatNext = Found == RTSUnitWay::EFound::Later ? 0.0 : Now() + SeatPause;
	switch (Found)
	{
	case RTSUnitWay::EFound::Way:
		Take(*Foes[End], Points.Last());
		Mine.SeatLook = Now() + SeatAgain;
		return Unit.WalkAlong(Points, FMath::Max(Reach * 0.1f, 5.f));
	case RTSUnitWay::EFound::Later:
		return EWarWalk::Walking; // it goes on as it did until its turn
	case RTSUnitWay::EFound::Ground:
		return Unit.WalkTo(Target, Reach); // a wall between them: the nav mesh knows the way
	default:
		// Every place is taken: on to an enemy farther off, if it sees one that this search did not reach.
		if (!bOnlyHim)
		{
			UWarBody* Next = nullptr;
			float Least = NearCells(Self) * War::Cell;
			Spots(From, Least, [&](const FSpot& Spot)
			{
				if (const float Apart = Spot.DistanceTo(From); Apart < Least && Spot.Body != &Target && Unit.IsEnemyOf(*Spot.Body) && !Foes.Contains(Spot.Body) && May(*Spot.Body))
				{
					Least = Apart;
					Next = Spot.Body;
				}
			});
			if (Next && Unit.WalkTo(*Next, Reach) != EWarWalk::Blocked)
			{
				Take(*Next, FVector2D(Next->Place()));
				Mine.SeatOffset = (From - Next->Place()).GetSafeNormal2D() * (Next->Radius() + Radius);
				Mine.SeatUntil = Now() + SeatGoOn;
				return EWarWalk::Walking;
			}
		}
		// It waits for its turn, not too far behind.
		if (FVector::Dist2D(From, Target.Place()) > SeatWait && Unit.WalkTo(Target, SeatWait - Target.Radius()) != EWarWalk::Blocked)
		{
			return EWarWalk::Walking;
		}
		Unit.Halt();
		Mine.WaitUntil = Now() + SeatAgain;
		return EWarWalk::Walking;
	}
}

void UWarCombat::LookForBreach(UWarUnit& Unit, FState& Mine, const FVector& To)
{
	const FWarOrder* Order = Unit.Now();
	const bool bSent = Order && (Order->Kind == EWarOrder::Attack || Order->Kind == EWarOrder::AttackMove || Order->Kind == EWarOrder::Patrol);
	if (!bSent || Mine.Breach.IsValid())
	{
		return; // by itself it does not run against walls
	}
	const FWarFighter Self = Fighter(Unit);
	UWarBody* Best = nullptr;
	float Least = BreachWithin;
	Near(Unit.Place(), BreachWithin, [&](UWarBody& Body)
	{
		if (IsWall(Body) && Unit.IsEnemyOf(Body) && Body.DistanceTo(Unit.Place()) < Least && WarRules::CanStrike(Self, Fighter(Body)))
		{
			Least = Body.DistanceTo(Unit.Place());
			Best = &Body;
		}
	});
	if (Best && GetWorld()->GetSubsystem<URTSUnitMovement>()->IsShut(*Unit.Character(), To))
	{
		Mine.Breach = Best;
		Mine.BreachAt = Now() + BreachLook;
	}
}

bool UWarCombat::Breach(UWarUnit& Unit, FState& Mine, const FVector& To)
{
	UWarBody* Wall = Mine.Breach.Get();
	if (Wall && Now() >= Mine.BreachAt)
	{
		Mine.BreachAt = Now() + BreachLook;
		Wall = GetWorld()->GetSubsystem<URTSUnitMovement>()->IsShut(*Unit.Character(), To) ? Wall : nullptr;
	}
	if (!Wall || !IsOut(*Wall) || !Unit.IsEnemyOf(*Wall))
	{
		Mine.Breach = nullptr;
		return false;
	}
	Fight(Unit, Mine, *Wall, true);
	return true;
}

void UWarCombat::Begin(UWarBody& Body, FState& Mine, UWarBody& Target)
{
	if (UWarUnit* Unit = Cast<UWarUnit>(&Body))
	{
		DrinkAlone(*Unit);
		Unit->Halt();
	}
	const FWarFighter By = Fighter(Body), Against = Fighter(Target);
	// Blow follows blow without losing the rest of a step.
	const bool bFollows = Match->Seconds() - Mine.EndsAt < War::StepSeconds;
	const double Start = bFollows ? Mine.EndsAt : Match->Seconds();
	Mine.bBack = bFollows && !Mine.bBack;
	Mine.ClipSeconds = WarRules::ClipSeconds(By.Speed, By.bBuilding);
	Mine.ClipAt = Start + By.Arms->Delay;
	Mine.LandsAt = Mine.ClipAt + (By.bBuilding ? 0.f : By.Arms->Contact * Mine.ClipSeconds); // a building has no clip to wait for: it shoots, then loads
	Mine.EndsAt = Mine.ClipAt + Mine.ClipSeconds;
	Mine.Struck = &Target;
	Mine.StruckAt = Target.Place();
	if (By.Range <= 0 && !By.Arms->bFlies && Target.IsA<UWarUnit>())
	{
		SetRoom(Body, true);
	}
	Mine.bSwinging = true;
	Mine.bClip = Mine.bLanded = false;
	const int32 Roll = Match->Dice.RandRange(1, 100);
	if (By.Range > 0)
	{
		const bool bNextTo = Target.DistanceTo(Body.Place()) - Body.Radius() < War::ShotCell();
		Mine.MissedBy = Roll - WarRules::ShotChance(By, Against, bNextTo);
	}
	else
	{
		Mine.Blow = WarRules::Blow(By, Against, Roll);
	}
	Mine.bMurders = false;
	if (const UWarUnit* Victim = By.Assassin > 0 && By.Range <= 0 ? Cast<UWarUnit>(&Target) : nullptr)
	{
		// The same roll; a hero has his Resistance against it, but is never safe (program 0x429180).
		static const float AgainstHero = Number(TEXT("hero-abilities"), TEXT("assassin-hero"));
		Mine.bMurders = Roll <= (Victim->Has(TagHero) ? FMath::Max(By.Assassin + AgainstHero - Resistance(*Victim), 1.f) : By.Assassin);
	}
	OnWindUp.Broadcast(Body, Target, float(Mine.LandsAt - Match->Seconds()));
	Swing(Body, Mine);
}

bool UWarCombat::Swing(UWarBody& Body, FState& Mine)
{
	if (!Mine.bSwinging)
	{
		return false;
	}
	UWarUnit* Unit = Cast<UWarUnit>(&Body);
	// Turn during the wind-up without delaying the damage or moving the target of the blow.
	if (Unit && Mine.Struck.IsValid() && !Mine.bLanded)
	{
		const FVector Way = Front(*Mine.Struck, Body.Place()) - Body.Place();
		if (Way.SizeSquared2D() > 0.01)
		{
			const float Yaw = Body.GetOwner()->GetActorRotation().Yaw;
			const float Next = FMath::FixedTurn(Yaw, float(Way.Rotation().Yaw), 720.f * War::StepSeconds);
			if (!FMath::IsNearlyZero(FMath::FindDeltaAngleDegrees(Yaw, Next)))
			{
				Body.GetOwner()->SetActorRotation(FRotator(0.f, Next, 0.f));
			}
		}
	}
	URTSUnitClips* Clips = Unit ? Unit->Clips() : nullptr;
	if (!Mine.bClip && Now() >= Mine.ClipAt)
	{
		Mine.bClip = true;
		if (Clips && Clips->Attack)
		{
			UAnimSequence* Blow = Mine.bBack && Clips->AttackBack ? Clips->AttackBack : Clips->Attack;
			Unit->Act(Blow, false, Blow->GetPlayLength() / FMath::Max(Mine.ClipSeconds, 0.01f));
		}
	}
	if (!Mine.bLanded && Now() >= Mine.LandsAt)
	{
		Mine.bLanded = true;
		Land(Body, Mine);
	}
	if (Now() < Mine.EndsAt)
	{
		return true;
	}
	SetRoom(Body, false);
	Mine.bSwinging = false;
	if (Clips && Clips->Strikes(Clips->Action))
	{
		Unit->Act(nullptr);
	}
	return false;
}

void UWarCombat::Drop(UWarBody& Body, FState& Mine)
{
	Mine.SeatUntil = 0.0;
	Mine.Victim = nullptr;
	if (!Mine.bSwinging)
	{
		return;
	}
	SetRoom(Body, false);
	Mine.bSwinging = false;
	Mine.bBack = true; // his arms come to rest: the next blow is a first one
	if (!Mine.bLanded)
	{
		Mine.EndsAt = 0.0;
	}
	UWarUnit* Unit = Cast<UWarUnit>(&Body);
	const URTSUnitClips* Clips = Unit ? Unit->Clips() : nullptr;
	if (Clips && Clips->Strikes(Clips->Action))
	{
		Unit->Act(nullptr);
	}
}

void UWarCombat::Land(UWarBody& Body, FState& Mine)
{
	const FWarFighter By = Fighter(Body);
	if (By.Range > 0)
	{
		Shoot(Body, Mine);
		return;
	}
	static const float Lost = Number(TEXT("attack-rate"), TEXT("melee-miss-cells")) * War::Cell;
	UWarBody* Target = Mine.Struck.Get();
	if (!Target || !IsOut(*Target) || Target->GetSide() == Body.GetSide() || Target->DistanceTo(Body.Place()) - Body.Radius() > Lost)
	{
		return;
	}
	OnBlow.Broadcast(Body, *Target);
	TArray<UWarBody*> Struck = {Target};
	if (By.Arms->bSplashes)
	{
		static const float Around = Number(TEXT("splash-damage"), TEXT("radius")) * War::Cell;
		Near(Front(*Target, Body.Place()), Around, [&](UWarBody& Other)
		{
			const UWarUnit* Unit = Cast<UWarUnit>(&Other);
			if (&Other != Target && Body.IsEnemyOf(Other) && (!Unit || !Unit->Upon() || By.Arms->bFlies)) { Struck.Add(&Other); }
		});
	}
	for (UWarBody* Each : Struck)
	{
		static const int32 Murder = Number(TEXT("hero-abilities"), TEXT("assassin-damage"));
		const int32 Damage = Mine.bMurders && Each == Target ? Murder : WarRules::BlowDamage(By, Fighter(*Each), Mine.Blow);
		Each->Hurt(Damage, &Body);
		if (By.Drain > 0.f && Each->IsA<UWarUnit>())
		{
			Body.Heal(FMath::FloorToFloat(Damage * By.Drain));
		}
		if (Damage > 0)
		{
			Follow(By, Body.GetSide(), *Each);
		}
	}
}

void UWarCombat::Follow(const FWarFighter& By, int32 Side, UWarBody& Body)
{
	UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (!Unit || !By.Arms || Side == War::Neutral || Unit->GetSide() == War::Neutral || Unit->GetSide() == Side)
	{
		return;
	}
	if (!Unit->IsAlive())
	{
		if (AWarSide* Owner = By.Arms->Stone > 0 ? Match->Side(Side) : nullptr)
		{
			Owner->Receive(EWarResource::Stone, By.Arms->Stone);
		}
		return;
	}
	if ((By.bFlaming && By.Range > 0) || By.bKindles)
	{
		// One to two, and two more, against its fire armor; who burns already goes on from then. It puts an end to Berserk, whose place it takes (0x51dce0).
		FState& Mine = State(*Unit);
		static const float Lasts = Number(TEXT("flaming-arrows"), TEXT("seconds"));
		if (Now() >= Mine.AlightUntil && Match->Dice.RandRange(3, 4) > Fighter(*Unit).Armor[int32(EWarDamage::Fire)])
		{
			Mine.AlightUntil = Now() + Lasts;
			Mine.AlightAt = Now() + 1.0;
			Mine.BerserkUntil = FMath::Min(Mine.BerserkUntil, Now());
			OnTouch.Broadcast(nullptr, TEXT("alight"), *Unit);
		}
	}
	if ((By.Arms->Poison <= 0 && By.Disease <= 0) || Unit->Has(TagTitan) || IsMachine(*Unit) || Unit->Learned().Items.Gift(RecoveryLevel) > 0.0)
	{
		return;
	}
	const TOptional<float> Resists = Withstands(Word(TEXT("poison"), TEXT("by-race"), RaceOf(*Unit).ToString()), Resistance(*Unit));
	if (!Resists)
	{
		return;
	}
	const FWarFighter Self = Fighter(*Unit);
	const auto Try = [&](FName What, int32 Power, bool bItsOwn)
	{
		// One illness at a time, and its own does nothing to it.
		if (Power <= 0 || bItsOwn || !Illness(*Unit).IsNone()
			|| Match->Dice.RandRange(1, 100) > FMath::Max((Power - *Resists + 10.f) * Number(TEXT("poison"), TEXT("chance-per-point")), 1.0))
		{
			return;
		}
		FallIll(*Unit, What, *Resists);
	};
	Try(Poisoned, By.Arms->Poison, Self.Arms->Poison > 0);
	Try(Diseased, By.Disease, Self.Disease > 0); // a poisoner passes on the one it caught too
}

void UWarCombat::FallIll(const UWarUnit& Unit, FName What, float Resists)
{
	const TCHAR* Mechanic = What == Diseased ? TEXT("disease") : TEXT("poison");
	FState& Mine = State(Unit);
	Mine.Ill = What;
	Mine.IllPoints = 0;
	Mine.IllEvery = FMath::Max(Number(Mechanic, TEXT("seconds")) + Resists * Number(Mechanic, TEXT("seconds-per-resistance")), 0.1);
	Mine.IllAt = Now() + Mine.IllEvery;
	Mine.IllUntil = Now() + Number(Mechanic, TEXT("duration"));
}

void UWarCombat::Sicken(UWarUnit& Unit, FName What)
{
	const TOptional<float> Resists = Withstands(Word(TEXT("poison"), TEXT("by-race"), RaceOf(Unit).ToString()), Resistance(Unit));
	if (Resists && Unit.Learned().Items.Gift(RecoveryLevel) <= 0.0 && !Unit.Has(TagTitan) && !IsMachine(Unit) && Illness(Unit).IsNone())
	{
		FallIll(Unit, What, *Resists);
	}
}

void UWarCombat::Shake(UWarUnit& By, UWarUnit& Victim, FName Spreads)
{
	FState& Theirs = State(Victim);
	const TArray<FString>* Race = Bears(Victim, Spreads);
	if (FeelsNothing(Victim) || Drunk(Victim) || !FWarArms::Of(Victim.UnitType()).Dread.IsNone() || !Theirs.Dread.IsNone() || (Race && (*Race)[2] == TEXT("immune")))
	{
		return;
	}
	Theirs.Dread = Spreads;
	Theirs.DreadUntil = Now() + Cell(TEXT("fear-effect"), TEXT("effects"), Spreads.ToString(), 1) * (Race ? FCString::Atof(*(*Race)[3]) : 1.f);
	Theirs.Attacker = &By;
	Theirs.MoraleUntil = 0.0;
}

void UWarCombat::Suffer(UWarUnit& Unit, FState& Mine)
{
	if (!Mine.Ill.IsNone())
	{
		static const float Share = Number(TEXT("poison"), TEXT("least-share"));
		static const int32 Most = Number(TEXT("disease"), TEXT("most"));
		for (; Now() >= Mine.IllAt; Mine.IllAt += Mine.IllEvery)
		{
			if (Mine.Ill == Diseased)
			{
				Mine.IllPoints = FMath::Min(Mine.IllPoints + 1, Most);
			}
			else if (Unit.Hits - 1.f >= FMath::Max(Unit.MaxHits * Share, 1.f))
			{
				Unit.Hits -= 1.f; // no blow: nobody runs from it or strikes back
			}
		}
		if (Now() >= Mine.IllUntil)
		{
			Mine.Ill = FName();
			Mine.IllPoints = 0;
		}
	}
	for (; Mine.AlightAt > 0.0 && Now() >= Mine.AlightAt && Unit.IsAlive(); Mine.AlightAt += 1.0)
	{
		static const float Costs = Number(TEXT("flaming-arrows"), TEXT("loss"));
		if (Mine.AlightAt > Mine.AlightUntil)
		{
			Mine.AlightAt = 0.0;
			break;
		}
		if (!Unit.IsOnMap())
		{
			Unit.Hits = FMath::Max(Unit.Hits - Costs, FMath::Min(Unit.Hits, 1.f)); // nobody dies inside a building
			continue;
		}
		if (Unit.Hits <= Costs)
		{
			Unit.Hurt(Unit.Hits, nullptr); // the fire kills, unlike poison (0x513957)
			return;
		}
		Unit.Hits -= Costs;
	}
	for (; Mine.BerserkAt > 0.0 && Now() >= Mine.BerserkAt; Mine.BerserkAt += 1.0)
	{
		static const float Costs = Number(TEXT("spellcaster"), TEXT("berserk-loss"));
		if (Mine.BerserkAt > Mine.BerserkUntil)
		{
			Mine.BerserkAt = 0.0;
			Mine.Post = Unit.Place(); // he stays where it left him
			Mine.bErrand = false;
			break;
		}
		Unit.Hits = FMath::Max(Unit.Hits - Costs, FMath::Min(Unit.Hits, 1.f));
	}
}

void UWarCombat::BurstApart(UWarBody& Body)
{
	const FWarFighter By = Fighter(Body);
	const FWarDeathBurst* Death = By.Arms ? By.Arms->Death.Get() : nullptr;
	if (!Death || !Body.IsOnMap())
	{
		return;
	}
	for (const FVector2D& Place : Death->Places)
	{
		FWarShot Ball;
		Ball.By = By;
		Ball.Shooter = &Body;
		Ball.Side = Body.GetSide();
		Ball.Kind = Death->Missile;
		Ball.Wait = Death->Seconds;
		Ball.BlastDamage = Death->Damage;
		Ball.BlastRadius = Death->Radius;
		Ball.From = Body.Place();
		Ball.To = Ball.From + FVector(Place, 0.0);
		FHitResult Hit;
		const FVector Up(0.f, 0.f, 20000.f);
		// Units are pawns and buildings are WorldDynamic, so only the land answers; without land it is off the map.
		if (GetWorld()->LineTraceSingleByObjectType(Hit, Ball.To + Up, Ball.To - Up, FCollisionObjectQueryParams(ECC_WorldStatic)))
		{
			Ball.To.Z = Hit.ImpactPoint.Z;
			GetWorld()->GetSubsystem<UWarMissiles>()->Launch(MoveTemp(Ball));
		}
	}
}

FVector UWarCombat::Aim(const FVector& From, const UWarBody& Target, float Speed) const
{
	// Ahead of a target that walks: only a turn dodges it.
	const FVector Way = Target.GetOwner()->GetVelocity();
	FVector At = Target.Place();
	for (int32 Closer = 0; Closer < 3; ++Closer)
	{
		At = Target.Place() + Way * (FVector::Dist2D(From, At) / Speed);
	}
	At.Z += (GroundOf(Target) + FMath::Min(TopOf(Target) - GroundOf(Target), BuildingTop) / 2.f) - Target.Place().Z;
	return At;
}

FVector UWarCombat::LeavesAt(const FWarArms& Arms, const FVector& Front, const FVector& Way)
{
	// It does not turn: out of its front, on the side of the target, and wider the farther behind it that is, or its head would hide the start.
	const FVector Right = FVector::UpVector ^ Front;
	const float Behind = (1.f - float(Front | Way)) / 2.f, Side = (Right | Way) < 0.f ? -1.f : 1.f;
	return Front * Arms.Leaves.X + Right * (Side * Arms.LeavesAside * FMath::Lerp(0.33f, 1.f, Behind));
}

void UWarCombat::Shoot(UWarBody& Body, FState& Mine)
{
	FWarShot Shot;
	Shot.By = Fighter(Body);
	if (Shot.By.bCannotShoot)
	{
		return;
	}
	Shot.Shooter = &Body;
	Shot.Side = Body.GetSide();
	Shot.Kind = Shot.By.Missile;
	const bool bUnit = Body.IsA<UWarUnit>();
	Shot.From = Body.Place();
	Shot.From.Z = bUnit ? FMath::Lerp(GroundOf(Body), TopOf(Body), 0.7f) : TopOf(Body);
	const UWarBody* Target = Mine.Struck.Get();
	if (Target && IsOut(*Target))
	{
		Shot.Meant = Mine.Struck;
		Mine.StruckAt = Aim(Shot.From, *Target, Shot.Kind->Speed);
	}
	Shot.To = Mine.StruckAt;
	if (const FVector2f& Leaves = Shot.By.Arms->Leaves; !Leaves.IsZero())
	{
		const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D();
		Shot.From += bUnit ? Way * FMath::Min(Leaves.X, 0.8f * float(FVector::Dist2D(Shot.From, Shot.To))) // not past somebody who stands at his knees
			: LeavesAt(*Shot.By.Arms, Body.Facing().Vector(), Way);
		Shot.From.Z = GroundOf(Body) + Leaves.Y;
	}
	if (Mine.MissedBy > 0)
	{
		static const float Most = Number(TEXT("missile-flight"), TEXT("stray-cells")), Steady = Number(TEXT("missile-flight"), TEXT("steady-cells")),
			SteadyMiss = Number(TEXT("missile-flight"), TEXT("steady-miss"));
		const float Cells = FVector::Dist2D(Shot.From, Shot.To) / War::ShotCell();
		if (Cells >= Steady || Mine.MissedBy >= SteadyMiss)
		{
			// Beside it at least; farther out the longer the way and the worse the miss.
			const float Aside = 1.f + (Most - 1.f) * FMath::Min(Cells / 12.f * Mine.MissedBy / 50.f, 1.f);
			const float Turn = Match->Dice.FRandRange(0.f, 2.f * UE_PI);
			Shot.To += FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * (Aside * War::ShotCell());
		}
	}
	if (Shot.Kind->bPierces)
	{
		const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D();
		Shot.To = FVector(Shot.From.X, Shot.From.Y, Shot.To.Z) + Way * FMath::Max(FVector::Dist2D(Shot.From, Shot.To), double((Shot.By.Range + 1) * War::ShotCell())); // its reach counts from edge to edge
	}
	GetWorld()->GetSubsystem<UWarMissiles>()->Launch(MoveTemp(Shot));
}

// Whom to fight

float UWarCombat::NearCells(const FWarFighter& Mine) const
{
	return FMath::Max(Choice.NearCells, Mine.Range * War::ShotCell() / War::Cell);
}

bool UWarCombat::Worth(const UWarBody& Body, const FWarFighter& Mine, const UWarBody& Target) const
{
	return IsOut(Target) && Body.IsEnemyOf(Target) && !IsWall(Target) && WarRules::CanStrike(Mine, Fighter(Target))
		&& GetWorld()->GetSubsystem<UWarSight>()->Sees(Body.GetSide(), Target) && !GetWorld()->GetSubsystem<UWarEconomy>()->IsBeingTaken(Target, Body.GetSide());
}

int32 UWarCombat::Score(const UWarBody& Body, const FWarFighter& Mine, const UWarBody& Target) const
{
	return Score(Body, Mine, Target, Target.DistanceTo(Body.Place()) - Body.Radius());
}

int32 UWarCombat::Score(const UWarBody& Body, const FWarFighter& Mine, const UWarBody& Target, float Apart) const
{
	const int32 Cells = FMath::FloorToInt32(FMath::Max(Apart, 0.f) / War::Cell) + 1;
	int32 Points = Choice.Base + FMath::Max(int32(Choice.Distance) - Cells, 0);
	const UWarBody* Theirs = Victim(Target);
	Points += Theirs && Theirs->GetSide() == Body.GetSide() ? Choice.Attacker : 0.f;
	const FWarSheet* Sheet = Target.Sheet();
	Points += Mine.Sheet && Sheet && Sheet->Armor[int32(Mine.DamageType)] >= 9 && !(Mine.bFlaming && Sheet->Armor[int32(EWarDamage::Fire)] < 9) ? Choice.Harmless : 0.f;
	return Points;
}

UWarBody* UWarCombat::Look(UWarBody& Body, FState& Mine, const FVector& At, float Cells)
{
	const bool bDue = Now() >= Mine.LookAt;
	UWarBody* Best = Mine.Victim.Get();
	if (!bDue && (!Best || (IsOut(*Best) && Body.IsEnemyOf(*Best))))
	{
		return Best;
	}
	WAR_TIME(Look);
	Mine.LookAt = Now() + Choice.LookSeconds;
	const FWarFighter Self = Fighter(Body);
	const auto Fits = [&](const UWarBody& Each) { return Worth(Body, Self, Each) && (Cells > 0.f || InReach(Body, Each)); };
	if (Best && (!Fits(*Best) || (Cells > 0.f && Best->DistanceTo(At) > Choice.LoseCells * War::Cell)))
	{
		Best = nullptr;
	}
	// An engine cannot hit who stands right before it: any other comes first.
	const float Least = WarRules::LeastReach(Self);
	const auto TooNear = [Least](float Apart) { return Least > 0.f && Apart < Least ? TooNearLess : 0; };
	int32 Most = Best ? Score(Body, Self, *Best) - TooNear(Best->DistanceTo(Body.Place()) - Body.Radius()) : MIN_int32;
	const float Radius = Cells > 0.f ? Cells * War::Cell : (Self.Range + 3) * War::ShotCell() + Body.Radius();
	// Hundreds stand within sight in a battle: friends and those too far are passed over by their numbers alone.
	const FVector Here = Body.Place();
	const float Own = Body.Radius();
	const int32 Side = Body.GetSide();
	Spots(At, Radius, [&](const FSpot& Spot)
	{
		UWarBody& Each = *Spot.Body;
		if (Spot.Side == Side || &Each == Best || !Body.IsEnemyOf(Each) || !IsOut(Each) || Spot.DistanceTo(At) > Radius)
		{
			return;
		}
		// The score is cheap, so the rest is asked only of a better one.
		const int32 Points = Score(Body, Self, Each, Spot.DistanceTo(Here) - Own) - TooNear(Spot.DistanceTo(Here) - Own);
		const bool bContactTie = Points == Most && Self.Range <= 0 && Best && !InReach(Body, *Best) && InReach(Body, Each);
		if ((Points > Most || bContactTie) && Fits(Each))
		{
			Most = Points;
			Best = &Each;
		}
	});
	// He is on his way to a free place: only one he can strike at once makes him leave it.
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	if (UWarBody* Foe = Unit && Cells > 0.f && Best ? Seat(*Unit, Mine) : nullptr; Foe && Foe != Best && (Unit->Has(TagFlier) || !InReach(Body, *Best)) && Fits(*Foe)) // who flies passes over those on its way
	{
		Best = Foe;
	}
	Mine.Victim = Best;
	return Best;
}

// Orders

EWarStep UWarCombat::DoAttack(UWarUnit& Unit, FWarOrder& Order)
{
	FState& Mine = State(Unit);
	if (!IsValid(Order.Target) || !CanAttack(Unit, *Order.Target))
	{
		return Swing(Unit, Mine) ? EWarStep::Going : EWarStep::Done;
	}
	if (Unit.Upon() && !InReach(Unit, *Order.Target) && !Swing(Unit, Mine))
	{
		return EWarStep::Done; // it does not leave the wall for that
	}
	if (Breach(Unit, Mine, Order.Target->Place()))
	{
		return EWarStep::Going;
	}
	Fight(Unit, Mine, *Order.Target, true);
	return EWarStep::Going;
}

EWarStep UWarCombat::DoAttackMove(UWarUnit& Unit, FWarOrder& Order)
{
	FState& Mine = State(Unit);
	UWarBody* Target = Look(Unit, Mine, Unit.Place(), NearCells(Fighter(Unit)));
	const bool bBehind = Target && Target != Mine.Breach && !InReach(Unit, *Target); // of the wall it breaks
	if (Mine.Breach.IsValid() && (!Target || bBehind || Target == Mine.Breach) && Breach(Unit, Mine, bBehind ? Target->Place() : Order.Place))
	{
		return EWarStep::Going;
	}
	if (Target)
	{
		Match->SetOut(Order);
		Fight(Unit, Mine, *Target, true);
		return EWarStep::Going;
	}
	if (Swing(Unit, Mine) || Match->FormsUp(Unit, Order) || Unit.Walk(Order.Place) == EWarWalk::Walking)
	{
		return EWarStep::Going;
	}
	LookForBreach(Unit, Mine, Order.Place);
	return Mine.Breach.IsValid() ? EWarStep::Going : EWarStep::Done;
}

EWarStep UWarCombat::DoHold(UWarUnit& Unit)
{
	FState& Mine = State(Unit);
	if (UWarBody* Target = Look(Unit, Mine, Unit.Place(), 0.f))
	{
		Fight(Unit, Mine, *Target, false);
	}
	else
	{
		Swing(Unit, Mine);
	}
	return EWarStep::Going;
}

EWarStep UWarCombat::DoPatrol(UWarUnit& Unit, FWarOrder& Order)
{
	FState& Mine = State(Unit);
	if (Mine.bTurn)
	{
		Mine.bTurn = false;
		return EWarStep::Done; // its copy waits at the end of the queue
	}
	if (!Mine.bRound)
	{
		// The round comes back to where it began.
		Mine.bRound = true;
		FWarOrder Back = Order;
		Back.Place = Unit.Place();
		Unit.Give(Back, true);
		return EWarStep::Going;
	}
	if (UWarBody* Target = Look(Unit, Mine, Unit.Place(), NearCells(Fighter(Unit))))
	{
		Fight(Unit, Mine, *Target, true);
		return EWarStep::Going;
	}
	if (!Swing(Unit, Mine) && Unit.Walk(Order.Place) != EWarWalk::Walking)
	{
		Mine.bTurn = true;
		const FWarOrder Again = Order;
		Unit.Give(Again, true);
	}
	return EWarStep::Going;
}

EWarStep UWarCombat::DoGuard(UWarUnit& Unit, FWarOrder& Order)
{
	FState& Mine = State(Unit);
	const UWarBody* Ward = Order.Target;
	if (!IsValid(Ward) || !Ward->IsAlive() || Ward->GetSide() != Unit.GetSide() || Ward == &Unit)
	{
		return EWarStep::Done;
	}
	const float Away = Ward->DistanceTo(Unit.Place()) / War::Cell;
	if (Away >= Choice.PostCells)
	{
		Drop(Unit, Mine);
		Mine.bErrand = true;
	}
	if (!Mine.bErrand)
	{
		const float Cells = NearCells(Fighter(Unit));
		const bool bDue = Now() >= Mine.LookAt;
		UWarBody* Target = Look(Unit, Mine, Ward->Place(), Cells);
		if (!Target && bDue)
		{
			Mine.LookAt = 0.0;
			Target = Look(Unit, Mine, Unit.Place(), Cells);
		}
		if (Target)
		{
			Fight(Unit, Mine, *Target, true);
			return EWarStep::Going;
		}
		if (Swing(Unit, Mine))
		{
			return EWarStep::Going;
		}
		Mine.bErrand = Away >= Choice.GuardCells;
	}
	if (Mine.bErrand)
	{
		Mine.bErrand = Unit.WalkTo(*Ward, War::Cell) == EWarWalk::Walking;
	}
	else
	{
		Unit.Walk(Unit.Place());
	}
	return EWarStep::Going;
}

EWarStep UWarCombat::DoCast(UWarUnit& Unit, FWarOrder& Order)
{
	FState& Mine = State(Unit);
	if (Order.Seconds <= War::StepSeconds * 1.5f)
	{
		return Cast(Unit, Mine, Order.What) ? EWarStep::Going : EWarStep::Done;
	}
	return Swing(Unit, Mine) ? EWarStep::Going : EWarStep::Done;
}

bool UWarCombat::Cast(UWarUnit& Unit, FState& Mine, FName Spell)
{
	if (Unit.Has(TagHero)) { return CastLearned(Unit, Mine, Spell); }
	const TArray<FString>* Row = SpellOf(Unit.Type, Spell);
	const float Price = Row ? FCString::Atof(*(*Row)[2]) : 0.f;
	if (!Row || Mine.Mana < Price)
	{
		return false;
	}
	const int32 Points = FCString::Atoi(*(*Row)[3]);
	const float Reach = FCString::Atof(*(*Row)[4]) * War::Cell, Lasts = FCString::Atof(*(*Row)[6]);
	// On each of those it can work on; without any it is not cast.
	const auto Each = [&](TFunctionRef<bool(UWarBody&)> May, TFunctionRef<void(FState&, UWarBody&)> Do)
	{
		const TArray<UWarBody*> Found = Around(Unit, Reach, May);
		if (Found.IsEmpty())
		{
			return false;
		}
		OnCast.Broadcast(Unit, Spell, FVector(Unit.Place().X, Unit.Place().Y, GroundOf(Unit)), Reach);
		for (UWarBody* Body : Found)
		{
			Do(State(*Body), *Body);
			OnTouch.Broadcast(&Unit, Spell, *Body);
		}
		return true;
	};
	const auto Friend = [&](const UWarBody& Body) { return Body.IsA<UWarUnit>() && Body.GetSide() == Unit.GetSide(); };
	bool bDone = true;
	if (Spell == TEXT("doomstones"))
	{
		bDone = Lift(Unit, Mine, FCString::Atoi(*(*Row)[5]), Points, Reach);
	}
	else if (Spell == TEXT("heal-group"))
	{
		bDone = Each([&](UWarBody& Body) { return Friend(Body) && Body.Hits < Body.MaxHits; }, [&](FState&, UWarBody& Body) { Body.Heal(Points); });
	}
	else if (Spell == TEXT("cure"))
	{
		static const float Safe = Number(TEXT("fear-effect"), TEXT("resist-seconds"));
		bDone = Each([&](UWarBody& Body) { return Friend(Body) && (!Dread(Body).IsNone() || !Illness(Body).IsNone()); }, [&](FState& Theirs, UWarBody&)
		{
			Theirs.DreadUntil = Now(); // over with his next turn, as when it passes by itself
			Theirs.SafeUntil = Now() + Safe;
			Theirs.Ill = FName();
			Theirs.IllPoints = 0;
		});
	}
	else if (Spell == TEXT("resist-fire"))
	{
		bDone = Each(Friend, [&](FState& Theirs, UWarBody&) { Theirs.FireproofUntil = Now() + Lasts; });
	}
	else if (Spell == TEXT("drain-mana"))
	{
		bDone = Each([&](UWarBody& Body) { return Unit.IsEnemyOf(Body) && MostMana(Body) > 0.f && Mana(Body) >= 1.f; }, [&](FState& Theirs, UWarBody&) { Theirs.Mana = FMath::Max(Theirs.Mana - Points, 0.f); });
	}
	else if (Spell == TEXT("ring-of-fire"))
	{
		bDone = !Around(Unit, Reach, [&](UWarBody& Body) { return Unit.IsEnemyOf(Body) && Body.IsA<UWarUnit>(); }).IsEmpty();
		if (bDone)
		{
			static const float Speed = Number(TEXT("spellcaster"), TEXT("ring-speed"));
			FRing& New = Blazes.AddDefaulted_GetRef();
			New.By = &Unit;
			New.At = FVector(Unit.Place().X, Unit.Place().Y, GroundOf(Unit));
			New.Side = Unit.GetSide();
			New.Damage = Points;
			New.Reach = Reach;
			New.Speed = Speed * War::Cell;
			New.Born = Match->Seconds();
			OnCast.Broadcast(Unit, Spell, New.At, Reach);
		}
	}
	else if (Spell == TEXT("lightning"))
	{
		const TArray<UWarBody*> Found = Around(Unit, Reach, [&](UWarBody& Body) { return Unit.IsEnemyOf(Body) && Body.IsA<UWarUnit>(); });
		bDone = !Found.IsEmpty();
		if (bDone)
		{
			OnCast.Broadcast(Unit, Spell, FVector(Unit.Place().X, Unit.Place().Y, GroundOf(Unit)), Reach);
		}
		for (UWarBody* Body : Found)
		{
			if (IsValid(Body) && IsOut(*Body)) // the death of one may lead to anything
			{
				OnTouch.Broadcast(&Unit, Spell, *Body);
				Body->Hurt(WarRules::Through(Points, Fighter(*Body).Armor[int32(EWarDamage::Magic)]), &Unit);
			}
		}
	}
	else if (Spell == TEXT("berserker"))
	{
		bDone = Each([&](UWarBody& Body) { return Friend(Body) && !CastChecked<UWarUnit>(&Body)->Has(TagSiege) && !Alight(Body); }, [&](FState& Theirs, UWarBody&)
		{
			Theirs.BerserkUntil = Now() + Lasts;
			Theirs.BerserkAt = Theirs.BerserkAt > 0.0 ? Theirs.BerserkAt : Now() + 1.0;
			Theirs.Wilder = FIntPoint::ZeroValue;
		});
	}
	else if (Spell == TEXT("light-darkness"))
	{
		bDone = GetWorld()->GetSubsystem<UWarWeather>()->Turn();
		if (bDone)
		{
			OnCast.Broadcast(Unit, Spell, FVector(Unit.Place().X, Unit.Place().Y, GroundOf(Unit)), 0.f);
		}
	}
	else if (Spell == TEXT("hand-of-ice"))
	{
		bDone = Freeze(Unit, Points, Reach);
	}
	else if (Spell == TEXT("stonecall"))
	{
		const FName Called(TEXT("earth-elemental"));
		const AWarSide* Side = Match->Side(Unit.GetSide());
		const FWarUnitType* Type = FWarCatalog::Get().Unit(Called);
		if (!Side || !Type || Side->ArmyUsed + Type->ArmyPoints > Side->ArmyLimit)
		{
			return false;
		}
		FVector At = Unit.Place() + Unit.Facing().Vector() * War::Cell;
		At.Z = GroundOf(Unit);
		Match->SpawnUnit(Called, Unit.GetSide(), At, Unit.Facing().Yaw)->bSummoned = true;
		OnCast.Broadcast(Unit, Spell, At, 0.f);
	}
	else
	{
		return false;
	}
	if (!bDone)
	{
		return false;
	}
	Mine.Mana -= Price;
	Gesture(Unit, Mine);
	return true;
}

void UWarCombat::Gesture(UWarUnit& Unit, FState& Mine)
{
	Unit.Halt();
	Mine.ClipSeconds = WarRules::ClipSeconds(Fighter(Unit).Speed);
	Mine.ClipAt = Mine.LandsAt = Match->Seconds();
	Mine.EndsAt = Mine.ClipAt + Mine.ClipSeconds;
	if (const FVolley* Own = Volleys.FindByPredicate([&](const FVolley& Each) { return Each.By == &Unit; }))
	{
		Mine.EndsAt = FMath::Max(Mine.EndsAt, Own->NextAt + Own->Gap * Own->Places.Num()); // he stands until the last has left
	}
	Mine.bSwinging = Mine.bLanded = true;
	Mine.bClip = Mine.bBack = false;
}

TArray<UWarBody*> UWarCombat::Around(const UWarBody& By, float Reach, TFunctionRef<bool(UWarBody&)> May) const
{
	static const int32 Most = Number(TEXT("spellcaster"), TEXT("most-targets"));
	TArray<TPair<float, UWarBody*>> Found;
	Near(By.Place(), Reach, [&](UWarBody& Body)
	{
		if (IsOut(Body) && May(Body))
		{
			Found.Emplace(Body.DistanceTo(By.Place()), &Body);
		}
	});
	Found.StableSort([](const TPair<float, UWarBody*>& A, const TPair<float, UWarBody*>& B) { return A.Key < B.Key; });
	TArray<UWarBody*> Bodies;
	for (int32 Index = 0; Index < FMath::Min(Found.Num(), Most); ++Index)
	{
		Bodies.Add(Found[Index].Value);
	}
	return Bodies;
}

TArray<UWarBody*> UWarCombat::Evil(const UWarBody& By, float Reach) const
{
	static const FName TagEvil(TEXT("evil"));
	return Around(By, Reach, [&](UWarBody& Body)
	{
		const UWarUnit* Unit = ::Cast<UWarUnit>(&Body);
		return Unit && By.IsEnemyOf(Body) && Unit->Has(TagEvil);
	});
}

void UWarCombat::Smite(UWarBody& By, float Reach, int32 Damage)
{
	static const FName Lightning(TEXT("lightning"));
	const TArray<UWarBody*> Found = Evil(By, Reach);
	OnCast.Broadcast(By, Lightning, FVector(By.Place().X, By.Place().Y, GroundOf(By)), Reach);
	for (UWarBody* Body : Found)
	{
		if (IsValid(Body) && IsOut(*Body))
		{
			OnTouch.Broadcast(&By, Lightning, *Body);
			Body->Hurt(WarRules::Through(Damage, Fighter(*Body).Armor[int32(EWarDamage::Magic)]), &By);
		}
	}
}

void UWarCombat::Burn()
{
	for (int32 Index = Blazes.Num() - 1; Index >= 0; --Index)
	{
		FRing Ring = MoveTemp(Blazes[Index]); // a death may lead to anything
		Blazes.RemoveAt(Index);
		const float Far = FMath::Min(float(Match->Seconds() - Ring.Born) * Ring.Speed, Ring.Reach);
		static const int32 Most = Number(TEXT("spellcaster"), TEXT("most-targets"));
		TArray<UWarBody*> Caught;
		Near(Ring.At, Far, [&](UWarBody& Body)
		{
			const bool bEnemy = Body.GetSide() != Ring.Side && Body.GetSide() != War::Neutral;
			if (bEnemy && IsOut(Body) && Body.IsA<UWarUnit>() && !Ring.Burnt.Contains(&Body))
			{
				Caught.Add(&Body);
			}
		});
		for (UWarBody* Body : Caught)
		{
			if (Ring.Burnt.Num() >= Most || !IsValid(Body) || !IsOut(*Body))
			{
				continue;
			}
			Ring.Burnt.Add(Body);
			const int32 Damage = WarRules::Through(Ring.Damage, Fighter(*Body).Armor[int32(Ring.DamageType)]);
			if (Damage > 0)
			{
				OnTouch.Broadcast(Ring.By.Get(), TEXT("ring-of-fire"), *Body);
				TGuardValue<bool> Spells(bSpellHurts, true);
				Body->Hurt(Damage, Ring.By.Get());
			}
		}
		if (Far < Ring.Reach)
		{
			Blazes.Insert(MoveTemp(Ring), FMath::Min(Index, Blazes.Num()));
		}
	}
}

bool UWarCombat::Freeze(UWarUnit& Unit, int32 Damage, float Reach)
{
	const FWarFighter Self = Fighter(Unit);
	const TArray<UWarBody*> Found = Around(Unit, Reach, [&](UWarBody& Body) { return Unit.IsEnemyOf(Body) && Body.IsA<UWarUnit>() && WarRules::CanStrike(Self, Fighter(Body)); });
	const FWarMissileKind* Kind = WarRules::Missile(TEXT("ice"));
	if (Found.IsEmpty() || !Kind)
	{
		return false;
	}
	static const float Rise = Number(TEXT("spellcaster"), TEXT("shard-rise")), Gap = Number(TEXT("spellcaster"), TEXT("shard-gap"));
	Unit.Halt();
	Unit.Face(Found[0]->Place());
	OnCast.Broadcast(Unit, TEXT("hand-of-ice"), FVector(Unit.Place().X, Unit.Place().Y, GroundOf(Unit)), Reach);
	FVolley& New = Volleys.AddDefaulted_GetRef();
	New.By = &Unit;
	New.Kind = Kind;
	New.DamageType = EWarDamage::Magic;
	New.Gap = Gap;
	New.Damage = Damage;
	New.Reach = Reach;
	New.NextAt = Match->Seconds() + Rise;
	for (int32 Index = 0; Index < Found.Num(); ++Index)
	{
		// Each forms on the side of the one it is meant for, those of a crowd beside and above each other.
		const FVector Way = (Found[Index]->Place() - Unit.Place()).GetSafeNormal2D(UE_SMALL_NUMBER, Unit.Facing().Vector());
		FVector Place = Unit.Place() + Way * 85.f + FVector::CrossProduct(FVector::UpVector, Way) * ((Index % 5) - 2) * 26.f;
		Place.Z = GroundOf(Unit) + 150.f + (Index % 3) * 28.f;
		New.Places.Add(Place);
		New.Own.Add(Found[Index]);
		OnLift.Broadcast(Unit, Kind->Id, Place, Aim(Place, *Found[Index], Kind->Speed), Rise, Rise + Gap * Index);
	}
	return true;
}

UWarBody* UWarCombat::Nearest(const UWarBody& By, float Reach) const
{
	UWarBody* Best = nullptr;
	float Least = 0.f;
	const FWarFighter Self = Fighter(By);
	Near(By.Place(), Reach, [&](UWarBody& Body)
	{
		if (!IsOut(Body) || !By.IsEnemyOf(Body) || !WarRules::CanStrike(Self, Fighter(Body)))
		{
			return;
		}
		const float Away = Body.DistanceTo(By.Place()) + (Body.IsA<UWarUnit>() ? 0.f : Reach * 2.f);
		if (!Best || Away < Least)
		{
			Best = &Body;
			Least = Away;
		}
	});
	return Best;
}

bool UWarCombat::Lift(UWarUnit& Unit, FState& Mine, int32 Count, int32 Damage, float Reach)
{
	UWarBody* Target = Nearest(Unit, Reach);
	if (!Target || Count <= 0)
	{
		return false;
	}
	static const float Rise = Number(TEXT("spellcaster"), TEXT("volley-rise")), Gap = Number(TEXT("spellcaster"), TEXT("volley-gap"));
	const FVector Way = (Target->Place() - Unit.Place()).GetSafeNormal2D(UE_SMALL_NUMBER, Unit.Facing().Vector());
	Unit.Halt();
	Unit.Face(Target->Place());
	FVolley& New = Volleys.AddDefaulted_GetRef();
	New.By = &Unit;
	New.Target = Target;
	New.Kind = Fighter(Unit).Missile;
	New.Gap = Gap;
	New.Damage = Damage;
	New.Reach = Reach;
	New.NextAt = Match->Seconds() + Rise;
	for (int32 Index = 0; Index < Count; ++Index)
	{
		// A half ring before him, from one hand to the other and by turns: none flies through him.
		const int32 Pair = Index / 2;
		const float Part = Count > 1 ? 1.f - Pair / FMath::Max((Count - 1) / 2.f, 1.f) : 0.f;
		const float Turn = (Index % 2 ? 1.f : -1.f) * (15.f + 80.f * FMath::Max(Part, 0.f));
		FVector Place = Unit.Place() + Way.RotateAngleAxis(Turn, FVector::UpVector) * (Index % 4 < 2 ? 190.f : 165.f);
		Place.Z = GroundOf(Unit) + (Index % 3 == 0 ? 150.f : Index % 3 == 1 ? 125.f : 140.f);
		New.Places.Add(Place);
		OnLift.Broadcast(Unit, New.Kind->Id, Place, Target->Place(), Rise * (0.6f + 0.4f * Index / Count), Rise + Gap * Index);
	}
	return true;
}

void UWarCombat::Hurl()
{
	for (int32 Index = Volleys.Num() - 1; Index >= 0; --Index)
	{
		FVolley& Each = Volleys[Index];
		UWarUnit* By = Each.By.Get();
		while (By && IsOut(*By) && !Each.Places.IsEmpty() && Now() >= Each.NextAt)
		{
			UWarBody* Target = Each.Own.IsEmpty() ? Each.Target.Get() : Each.Own[0].Get();
			if (!Target || !IsOut(*Target) || !By->IsEnemyOf(*Target) || Target->DistanceTo(By->Place()) > Each.Reach)
			{
				Each.Target = Target = Nearest(*By, Each.Reach);
			}
			if (!Target)
			{
				Each.Places.Reset(); // they fall
				Each.Own.Reset();
				break;
			}
			FWarShot Shot;
			Shot.By = Fighter(*By);
			Shot.By.DamageType = Each.DamageType;
			Shot.Damage = Each.Damage;
			Shot.Shooter = By;
			Shot.Meant = Target;
			Shot.Side = By->GetSide();
			Shot.Kind = Each.Kind;
			Shot.From = Each.Places[0];
			Shot.To = Aim(Shot.From, *Target, Shot.Kind->Speed);
			// On through that place until it meets the ground: whoever stands behind is struck when the first has fallen.
			const FVector Way = Shot.To - Shot.From;
			const float Whole = Each.Reach / FMath::Max(float(Way.Size2D()), 1.f), Falls = -Way.Z;
			const float Floor = Falls > 1.f ? (Shot.From.Z - GroundOf(*Target)) / Falls : Whole;
			Shot.To = Shot.From + Way * FMath::Max(FMath::Min(Floor, Whole), 1.f);
			GetWorld()->GetSubsystem<UWarMissiles>()->Launch(MoveTemp(Shot));
			Each.Places.RemoveAt(0);
			if (!Each.Own.IsEmpty())
			{
				Each.Own.RemoveAt(0);
			}
			Each.NextAt += Each.Gap;
		}
		if (!By || !IsOut(*By) || Each.Places.IsEmpty())
		{
			Volleys.RemoveAt(Index);
		}
	}
}

void UWarCombat::CastByItself(UWarUnit& Unit, FState& Mine)
{
	const FMana* Caster = Casters.Find(Unit.Type);
	// Between two blows, or when it looks around.
	if (!Caster || Now() < (Mine.bSwinging ? Mine.EndsAt : Mine.LookAt))
	{
		return;
	}
	for (const FSelfCast& Each : Caster->Self)
	{
		if (Mine.Mana < Each.Price)
		{
			continue;
		}
		int32 Close = 0, Friends = 0;
		Near(Unit.Place(), Each.Within, [&](UWarBody& Body)
		{
			Close += Counts(Unit, Body, Each.Whom);
			Friends += Each.Whom == EWhom::Both && Body.GetSide() == Unit.GetSide() && IsOut(Body) && Body.IsA<UWarUnit>() && !Berserk(Body);
		});
		Close = Each.Whom == EWhom::Both ? FMath::Min(Close, Friends) : Close;
		if ((Close >= Each.Count || (Close > 0 && Unit.Hits < Each.Weak)) && Cast(Unit, Mine, Each.Spell))
		{
			return;
		}
	}
}

bool UWarCombat::Counts(const UWarUnit& Unit, UWarBody& Body, EWhom Whom) const
{
	if (!Body.IsA<UWarUnit>() || !IsOut(Body))
	{
		return false;
	}
	static const float Lack = Number(TEXT("spellcaster"), TEXT("self-heal-lack")), Worth = Number(TEXT("spellcaster"), TEXT("self-drain-mana"));
	const bool bEnemy = Unit.IsEnemyOf(Body), bFriend = Unit.GetSide() == Body.GetSide();
	switch (Whom)
	{
	case EWhom::Hurt: return bFriend && Body.MaxHits - Body.Hits > Lack;
	case EWhom::Afraid: return bFriend && (!Dread(Body).IsNone() || !Illness(Body).IsNone());
	case EWhom::Fire: return bEnemy && Body.Sheet() && Body.Sheet()->DamageType == EWarDamage::Fire && !Fireproof(Unit);
	case EWhom::Mana: return bEnemy && Mana(Body) >= Worth;
	default: return bEnemy;
	}
}

// Without an order

void UWarCombat::BackToPost(UWarUnit& Unit, FState& Mine)
{
	if (Unit.Walk(Mine.Post, PostNear) == EWarWalk::Blocked)
	{
		Unit.Halt();
		Mine.Post = Unit.Place();
	}
}

void UWarCombat::Flee(UWarUnit& Unit, FState& Mine, const FVector& From)
{
	if (Mine.bErrand && Unit.Walk(Mine.Errand, 50.f) == EWarWalk::Walking)
	{
		return;
	}
	FVector Away = (Unit.Place() - From).GetSafeNormal2D();
	if (Away.IsNearlyZero())
	{
		Away = FVector::ForwardVector;
	}
	if (Mine.bErrand && FVector::Dist2D(Unit.Place(), Mine.Errand) > War::Cell)
	{
		Away = Away.RotateAngleAxis(Match->Dice.RandRange(0, 1) ? 70.f : -70.f, FVector::UpVector); // a wall ahead: along it
	}
	Unit.Halt();
	Mine.bErrand = true;
	Mine.Errand = URTSUnitOrders::WalkableGoal(Unit.GetOwner(), Unit.Place() + Away * Choice.FleeCells * War::Cell);
	Unit.Walk(Mine.Errand, 50.f);
}

void UWarCombat::Wander(UWarUnit& Unit, FState& Mine)
{
	if (Mine.bErrand && Unit.Walk(Mine.Errand, 100.f) == EWarWalk::Walking)
	{
		return;
	}
	Unit.Halt();
	const float Turn = Match->Dice.FRandRange(0.f, 2.f * UE_PI);
	Mine.bErrand = true;
	Mine.Errand = URTSUnitOrders::WalkableGoal(Unit.GetOwner(), Unit.Place() + FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * Match->Dice.FRandRange(10.f, 20.f) * War::Cell);
}

void UWarCombat::Alone(UWarUnit& Unit, FState& Mine)
{
	if (Unit.Upon())
	{
		if (Unit.Stance == EWarStance::Magic)
		{
			CastByItself(Unit, Mine);
		}
		DoHold(Unit); // on a wall all shoot at what they reach
		return;
	}
	const float Cells = NearCells(Fighter(Unit));
	const EWarStance Stance = Berserk(Unit) ? EWarStance::Rampant : Unit.Stance;
	switch (Stance)
	{
	case EWarStance::Scout:
		Wander(Unit, Mine);
		return;
	case EWarStance::Cowardly:
	{
		if (Now() >= Mine.LookAt)
		{
			Mine.LookAt = Now() + Choice.LookSeconds;
			UWarBody* Danger = Now() - Mine.HurtAt < Choice.AlarmSeconds ? Mine.Attacker.Get() : nullptr;
			float Best = Danger ? 0.f : MAX_flt;
			Near(Unit.Place(), Cells * War::Cell, [&](UWarBody& Body)
			{
				if (Unit.IsEnemyOf(Body) && Body.DistanceTo(Unit.Place()) < Best && CanAttack(Body, Unit))
				{
					Best = Body.DistanceTo(Unit.Place());
					Danger = &Body;
				}
			});
			Mine.Victim = nullptr;
			Mine.Struck = Danger;
			Mine.bErrand &= Danger != nullptr;
		}
		if (const UWarBody* Danger = Mine.Struck.Get())
		{
			Flee(Unit, Mine, Danger->Place());
			return;
		}
		BackToPost(Unit, Mine);
		return;
	}
	case EWarStance::StandGround:
		DoHold(Unit);
		return;
	default:
		break;
	}
	if (Stance == EWarStance::Magic)
	{
		CastByItself(Unit, Mine);
	}
	UWarBody* Target = Look(Unit, Mine, Unit.Place(), Cells);
	if (Target && Stance == EWarStance::Defensive && Target->DistanceTo(Mine.Post) > Choice.PostCells * War::Cell)
	{
		Drop(Unit, Mine);
		Target = nullptr;
	}
	if (Target)
	{
		Mine.bErrand = false;
		Fight(Unit, Mine, *Target, true);
		return;
	}
	if (Swing(Unit, Mine))
	{
		return;
	}
	if (Stance == EWarStance::Rampant)
	{
		Wander(Unit, Mine);
	}
	else if (Stance == EWarStance::Aggressive)
	{
		Unit.Walk(Unit.Place()); // it stays where the fight ended
	}
	else
	{
		BackToPost(Unit, Mine);
	}
}

void UWarCombat::Tower(UWarBody& Body, FState& Mine)
{
	if (UWarBody* Target = Look(Body, Mine, Body.Place(), 0.f))
	{
		Fight(Body, Mine, *Target, false);
	}
	else
	{
		Swing(Body, Mine);
	}
}

// The state of an army

void UWarCombat::EverySecond()
{
	WAR_TIME(EverySecond);
	static const FWarTable* ByCommand = FWarCatalog::Get().Table(TEXT("morale-aura"), TEXT("command"));
	static const FWarTable* ByMorale = FWarCatalog::Get().Table(TEXT("morale-aura"), TEXT("morale"));
	static const int32 MostRadius = Number(TEXT("morale-aura"), TEXT("most-radius"));
	static const FWarTable* ByHealth = FWarCatalog::Get().Table(TEXT("regeneration"), TEXT("by-health"));
	static const float PerPoint = Number(TEXT("fear-effect"), TEXT("chance-per-point")), Safe = Number(TEXT("fear-effect"), TEXT("resist-seconds"));
	Leads.Reset();
	const TArray<TObjectPtr<UWarBody>> Bodies = Match->Bodies();
	TMap<int32, int32> Lords; // Morale that the units of a side give their hero
	for (const UWarBody* Body : Bodies)
	{
		const UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (const int32 More = IsValid(Unit) && Unit->IsAlive() ? FWarArms::Of(Unit->UnitType()).HeroMorale : 0)
		{
			Lords.FindOrAdd(Unit->GetSide()) += More;
		}
	}
	for (UWarBody* Body : Bodies)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (!IsValid(Unit) || !Unit->IsAlive())
		{
			continue;
		}
		if (Unit->Has(TagHero) && Unit->GetSide() != War::Neutral)
		{
			const AWarSide* Side = Match->Side(Unit->GetSide());
			const FWarUnitType& Hero = Unit->UnitType();
			const FWarHeroItems& Items = Unit->Learned().Items;
			const int32 Command = Hero.Skill(EWarSkill::Command) + Items.Bonus(EWarSkill::Command) + Charmed(*Unit, TEXT("command"));
			const double Morale = Hero.Skill(EWarSkill::Morale) + Items.Bonus(EWarSkill::Morale) + LearnedBy(*Unit).Morale + Charmed(*Unit, TEXT("morale")) + Lords.FindRef(Unit->GetSide());
			const auto Gives = [&](int32 Column) { return ByMorale ? FIntPoint(ByMorale->At(Morale, Column), ByMorale->At(Morale, Column + 1)) : FIntPoint::ZeroValue; };
			const FName Of = Side ? Side->Race : FName(), Race = Short(RaceOf(*Unit)).IsEmpty() ? Of : RaceOf(*Unit);
			const float Lasts = ByCommand ? ByCommand->At(double(Command), 3) : 0.f;
			Leads.Add(Unit->GetSide(), {Unit, ByHealth ? float(ByHealth->At(double(Hero.Skill(EWarSkill::Health) + Items.Bonus(EWarSkill::Health)))) / (1.f + float(Unit->Learned().Gift(TEXT("recovery"), TEXT("side")))) : 0.f, Hero.Skill(EWarSkill::Resistance) + Items.Bonus(EWarSkill::Resistance) + Charmed(*Unit, TEXT("resistance")),
				Gives(1), Gives(3), RaceCombat(Of, Race, false), RaceCombat(Of, Race, true), Lords.FindRef(Unit->GetSide())});
			// From middle to middle, out of a building too; its time begins at the first look that misses him (0x527d60).
			const double Within = FMath::Square(double(FMath::Min(Command, MostRadius) * War::Cell));
			for (UWarBody* Other : Bodies)
			{
				if (IsValid(Other) && Other != Unit && Other->GetSide() == Unit->GetSide() && Other->IsAlive() && FVector::DistSquared2D(Other->Place(), Unit->Place()) < Within)
				{
					FState& Theirs = State(*Other);
					Theirs.MoraleUntil = Theirs.Dread.IsNone() ? Now() + Lasts + 1.0 : 0.0;
				}
			}
		}
	}
	// Fear after all heroes: their Resistance counts.
	for (UWarBody* Body : Bodies)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (!IsValid(Unit) || !Unit->IsAlive() || !Unit->IsOnMap())
		{
			continue;
		}
		const FWarArms& Arms = FWarArms::Of(Unit->UnitType());
		const FName Spreads = Arms.Dread;
		if (Spreads.IsNone())
		{
			continue;
		}
		TArray<UWarUnit*> Shaken;
		Near(Unit->Place(), Arms.DreadRadius, [&](UWarBody& Other)
		{
			UWarUnit* Victim = Cast<UWarUnit>(&Other);
			if (!Victim || !Unit->IsEnemyOf(Other) || FeelsNothing(*Victim) || Drunk(Other) || !FWarArms::Of(Victim->UnitType()).Dread.IsNone())
			{
				return;
			}
			FState& Theirs = State(Other);
			if (!Theirs.Dread.IsNone() || Now() < Theirs.SafeUntil)
			{
				return;
			}
			const TArray<FString>* Race = Bears(*Victim, Spreads);
			const TOptional<float> Resists = Withstands(Race ? (*Race)[2] : FString(), Resistance(*Victim));
			if (!Resists)
			{
				return;
			}
			if (Match->Dice.RandRange(1, 100) > FMath::Max((Arms.DreadPower - *Resists + 10.f) * PerPoint, 1.f))
			{
				Theirs.SafeUntil = Now() + Safe;
				return;
			}
			Theirs.Dread = Spreads;
			Theirs.DreadUntil = Now() + Cell(TEXT("fear-effect"), TEXT("effects"), Spreads.ToString(), 1) * (Race ? FCString::Atof(*(*Race)[3]) : 1.f);
			Theirs.Attacker = Unit;
			Theirs.MoraleUntil = 0.0;
			Shaken.Add(Victim);
		});
		for (UWarUnit* Victim : Shaken)
		{
			if (Spreads == InTerror)
			{
				Victim->Stop();
				Drop(*Victim, State(*Victim));
			}
		}
	}
}

bool UWarCombat::IsFree(const UWarUnit& Unit, FState& Mine)
{
	if (Now() >= Mine.FreeAt)
	{
		static const float Within = Number(TEXT("formation"), TEXT("charge-cells")) * War::Cell, Goes = Number(TEXT("formation"), TEXT("charge-seconds"));
		Mine.FreeAt = Now() + Choice.LookSeconds;
		bool bNear = Mine.Victim.IsValid(); // a building it attacks counts, one it passes does not
		const FVector From = Unit.Place();
		const int32 Side = Unit.GetSide();
		if (!bNear)
		{
			Spots(From, Within, [&](const FSpot& Spot)
			{
				bNear = bNear || (Spot.bUnit && Spot.Side != Side && Spot.Side != War::Neutral && Spot.DistanceTo(From) <= Within && Unit.IsEnemyOf(*Spot.Body) && IsOut(*Spot.Body));
			});
		}
		Mine.FreeUntil = bNear ? Now() + Goes : Mine.FreeUntil;
	}
	return Now() < Mine.FreeUntil;
}

void UWarCombat::Condition(UWarUnit& Unit, FState& Mine, float Seconds)
{
	WAR_TIME(Condition);
	if (!Mine.Dread.IsNone() && Now() >= Mine.DreadUntil)
	{
		Mine.Dread = FName();
		Mine.Post = Unit.Place();
		Mine.bErrand = false;
	}

	Suffer(Unit, Mine);

	// Speed: hero, fear, disease and Berserker, on top of the research that UWarBuildings sets and of its levels.
	const FWarUnitType& Type = Unit.UnitType();
	if (Type.Speed > 0)
	{
		const float Own = Type.Speed + Unit.MoreSpeed;
		const float Base = Own + LearnedBy(Unit).Speed;
		// In the order of 0x5134c0: fear takes from his own, morale and disease, not from research or Berserker.
		float Points = Own + Morale(Unit, &Mine).Y - Mine.IllPoints + Mine.Morphed[1] + ForDaemons(Unit, TEXT("speed"));
		if (!Mine.Dread.IsNone())
		{
			const FString Row = Mine.Dread.ToString();
			Points = FMath::CeilToFloat((Points - Cell(TEXT("fear-effect"), TEXT("effects"), Row, 2)) * Cell(TEXT("fear-effect"), TEXT("effects"), Row, 3));
		}
		static const float Wild = Number(TEXT("spellcaster"), TEXT("berserk-speed"));
		static const float Brisk = Number(TEXT("dwarven-brew"), TEXT("speed"));
		Points += LearnedBy(Unit).Speed + (Now() < Mine.BerserkUntil ? Wild + Mine.Wilder.Y : 0.f) + Charmed(Mine, TEXT("speed")) + (Now() < Mine.DrunkUntil ? Brisk : 0.f);
		Points = Mine.Dread == InChaos ? FMath::Min(Points, Own) : Points;
		const float Pace = FMath::Clamp(Points, 1.f, 30.f) - Base;
		if (Pace != Mine.Pace)
		{
			Mine.Pace = Pace;
			Unit.AddSpeed(TEXT("combat"), Pace);
		}
	}

	// Slopes, read from the way it has just walked.
	const FWarArms& Arms = FWarArms::Of(Type);
	const FVector Place = Unit.Place();
	const double Way = FVector::Dist2D(Place, Mine.Walked);
	const bool bStands = Unit.GetOwner()->GetVelocity().SizeSquared2D() < 1.0;
	if (Way >= 50.0 || bStands)
	{
		static const auto Slope = [](const TCHAR* Name) { return float(Number(TEXT("slope-speed"), Name)); };
		static const float Least = Slope(TEXT("least-grade")), Up = Slope(TEXT("uphill")), Down = Slope(TEXT("downhill")), RiderUp = Slope(TEXT("uphill-cavalry")),
			RiderDown = Slope(TEXT("downhill-cavalry")), DwarfUp = Slope(TEXT("uphill-dwarves"));
		const double Grade = bStands || Arms.bFlies ? 0.0 : (Place.Z - Mine.Walked.Z) / Way;
		const bool bRider = Type.Tags.Contains(TagCavalry);
		const float Factor = Grade >= Least ? (bRider ? RiderUp : Arms.bDwarfOnFoot ? DwarfUp : Up) : Grade <= -Least ? (bRider ? RiderDown : Down) : 1.f;
		Mine.Walked = Place;
		if (Factor != Mine.Slope)
		{
			Mine.Slope = Factor;
			Unit.SetPace(TEXT("slope"), Factor);
		}
	}

	const float Most = Unit.Now() && !Unit.Now()->Muster ? Unit.Now()->MostSpeed : 0.f; // to its place in the formation it hurries
	const float Group = Most > 0.f && !IsFree(Unit, Mine) ? FMath::Min(Most / WarPace(Unit.SpeedPoints()), 1.f) : 1.f;
	if (Group != Mine.Group)
	{
		Mine.Group = Group;
		Unit.SetPace(TEXT("group"), Group);
	}

	static const float Plain = Number(TEXT("regeneration"), TEXT("seconds")), InTower = Number(TEXT("garrison"), TEXT("healing"));
	const FLead* Lead = Leads.Find(Unit.GetSide());
	static const float AtNight = Number(TEXT("regeneration"), TEXT("undead-night"));
	const float Times = RaceOf(Unit) != RaceUndead ? 1.f : GetWorld()->GetSubsystem<UWarWeather>()->IsNight() ? AtNight : 0.f;
	float Rests = (Unit.IsOnMap() ? Seconds : Seconds * InTower) * Arms.RestTimes * Times;
	if (const int32 Levels = Unit.Learned().Items.Gift(RecoveryLevel); Levels > 0)
	{
		const double Share = 1.0 / (1.0 + Unit.Learned().Gift(TEXT("recovery"), TEXT("side"))); // that of his army, which RestSeconds has
		Rests *= Share / WarItems::Faster(Share, Levels);
	}
	Mine.Rest = Unit.Hits < Unit.MaxHits && Mine.Ill.IsNone() && Times > 0.f ? Mine.Rest + Rests / (Lead && Lead->IsThere() && Lead->RestSeconds > 0.f ? Lead->RestSeconds : Plain) : 0.f;
	if (Mine.Rest >= 1.f)
	{
		Mine.Rest -= 1.f;
		Unit.Heal(1.f);
	}
	if (const FMana* Caster = CasterOf(Unit); Caster && !GetWorld()->GetSubsystem<UWarMagic>()->IsFrozen())
	{
		if (const int32 More = LearnedBy(Unit).Mana; More != Mine.MoreMana)
		{
			Mine.Mana = FMath::Max(Mine.Mana + More - Mine.MoreMana, 0.f);
			Mine.MoreMana = More;
		}
		const float Wait = Caster->Seconds * float(WarItems::Faster(1.0 + Unit.Learned().Gift(TEXT("mana-time"), TEXT("own")), Unit.Learned().Items.Gift(TEXT("mana-level"))));
		Mine.Mana = FMath::Min(Mine.Mana + Seconds / FMath::Max(Wait - FWarComputerLevel::Of(Match->Side(Unit.GetSide())).ManaSeconds, 0.1f), Caster->Most + Mine.MoreMana);
	}
}

void UWarCombat::Step(float Seconds)
{
	WAR_TIME(Combat);
	if (Now() >= SecondAt)
	{
		SecondAt = Now() + 1.0 - 0.002;
		EverySecond();
	}
	if (Now() >= CastAt)
	{
		static const double Pause = Number(TEXT("hero-magic"), TEXT("computer-seconds"));
		CastAt = Now() + Pause - 0.002;
		HeroesCast();
	}
	InStep = Match->Bodies();
	Hurl();
	Burn();
	Turn(0, Seconds);
}

void UWarCombat::Turn(int32 Part, float Seconds)
{
	for (int32 Index = Part; Index < InStep.Num(); Index += UWarMatch::Parts)
	{
		UWarBody* Body = InStep[Index];
		if (!IsValid(Body) || !Body->IsAlive())
		{
			continue;
		}
		FState& Mine = State(*Body);
		UWarUnit* Unit = Cast<UWarUnit>(Body);
		if (!Unit)
		{
			const UWarBuilding* Building = Cast<UWarBuilding>(Body);
			const FWarSheet* Sheet = Body->Sheet();
			if (Building && Building->IsFinished() && Sheet && Sheet->Damage > 0 && Sheet->Range > 0 && Body->GetSide() != War::Neutral)
			{
				Tower(*Body, Mine);
			}
			continue;
		}
		Condition(*Unit, Mine, Seconds);
		if (!Unit->IsOnMap())
		{
			Drop(*Unit, Mine);
			continue;
		}
		if (Mine.Dread == InTerror)
		{
			if (Unit->Now())
			{
				Unit->Stop(); // it hears no order
			}
			const UWarBody* From = Mine.Attacker.Get();
			Flee(*Unit, Mine, From ? From->Place() : Mine.Post);
			continue;
		}
		const FWarOrder* Order = Unit->Now();
		if (!Order)
		{
			if (Unit->GetSide() != War::Neutral)
			{
				Alone(*Unit, Mine);
			}
		}
		else if (Order->Kind == EWarOrder::Move || Order->Kind > EWarOrder::Guard)
		{
			if (Order->Kind != EWarOrder::Cast)
			{
				Drop(*Unit, Mine); // other work: it does not strike back
			}
		}
	}
}
