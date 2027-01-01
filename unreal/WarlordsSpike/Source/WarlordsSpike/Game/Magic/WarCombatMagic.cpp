// The spells of the heroes (T730): how UWarCombat casts them and what they leave on a body. Data: content/mechanics/hero-magic.json.

#include "Game/Combat/WarCombat.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarComputerLinks.h"
#include "Game/Economy/WarMine.h"
#include "Game/Hero/WarItems.h"
#include "Game/Magic/WarMagic.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Game/Weather/WarWeather.h"
#include "RTSUnitOrders.h"

namespace
{
	const FName CharmCombat(TEXT("combat")), CharmSpeed(TEXT("speed")), CharmArmor(TEXT("armor")), CharmWeaponArmor(TEXT("weapon-armor")), CharmMagicArmor(TEXT("magic-armor")),
		CharmGuard(TEXT("missile-guard")), CharmRange(TEXT("range")), CharmArrow(TEXT("arrow")), CharmFlame(TEXT("flame")), CharmShard(TEXT("shard")), CharmWard(TEXT("life-ward")), CharmVampire(TEXT("vampirism"));
	const FName SpellDisease(TEXT("disease")), SpellPoison(TEXT("poison"));
	constexpr int32 MostMorphed = 999;

	EWarDamage DamageOf(FName Word) { return Word == TEXT("fire") ? EWarDamage::Fire : Word == TEXT("crushing") ? EWarDamage::Crushing : EWarDamage::Magic; }
	int32 Magic(const TCHAR* Parameter) { return WarMagic::Number(Parameter); }
}

// What lasts

int32 UWarCombat::Charmed(const FState& Mine, FName What) const
{
	int32 Sum = 0;
	for (const FCharm& Each : Mine.Charms)
	{
		if (Now() < Each.Until)
		{
			for (const FWarSpell::FChange& Change : Each.Spell->Changes) { Sum += Change.What == What ? Change.By[Each.Degree] : 0; }
		}
	}
	return Sum;
}

int32 UWarCombat::Charmed(const UWarBody& Body, FName What) const
{
	const FState* Mine = Known(Body);
	return Mine ? Charmed(*Mine, What) : 0;
}

bool UWarCombat::IsCharmed(const UWarBody& Body, FName Spell) const
{
	const FState* Mine = Known(Body);
	return Mine && Mine->Charms.ContainsByPredicate([&](const FCharm& Each) { return Each.Spell->Id == Spell && Now() < Each.Until; });
}

void UWarCombat::Enchant(FWarFighter& Made, const FState& Mine) const
{
	if (Made.bBuilding) // of a unit they are added with the rest
	{
		Made.Combat = FMath::Max(Made.Combat + Mine.Morphed[0], 1);
		Made.Speed = FMath::Max(Made.Speed + Mine.Morphed[1], 1.f);
	}
	Made.Damage = Made.Damage > 0 ? FMath::Clamp(Made.Damage + Mine.Morphed[2], 1, MostMorphed) : 0;
	if (Mine.Charms.IsEmpty())
	{
		return;
	}
	static const int32 Most = Magic(TEXT("most-armor"));
	const int32 All = Charmed(Mine, CharmArmor), Weapons = Charmed(Mine, CharmWeaponArmor), Spells = Charmed(Mine, CharmMagicArmor);
	for (int32 Index = 0; Index < War::DamageTypes; ++Index)
	{
		const EWarDamage Kind = EWarDamage(Index);
		const int32 More = All + (Kind == EWarDamage::Magic ? Spells : Kind == EWarDamage::Fire ? 0 : Weapons);
		Made.Armor[Index] = FMath::Max(Made.Armor[Index], FMath::Min(Made.Armor[Index] + More, Most));
	}
	Made.bResistsMissiles |= Charmed(Mine, CharmGuard) > 0;
	// The last that gives him something to throw: it takes the place of his own weapon.
	static const auto Piercing = [] { FWarMissileKind Made; if (const FWarMissileKind* Ice = WarRules::Missile(TEXT("ice"))) { Made = *Ice; } Made.bPierces = true; return Made; };
	static const FWarMissileKind Floe = Piercing();
	const struct { FName What; const FWarMissileKind* Kind; EWarDamage Type; } Throws[] = {{CharmArrow, WarRules::Missile(TEXT("arrow")), EWarDamage::Piercing},
		{CharmFlame, WarRules::Missile(TEXT("fire")), EWarDamage::Fire}, {CharmShard, &Floe, EWarDamage::Magic}};
	for (const FCharm& Each : Mine.Charms)
	{
		const auto By = [&](FName What) { const FWarSpell::FChange* Found = Each.Spell->Changes.FindByPredicate([&](const FWarSpell::FChange& One) { return One.What == What; }); return Found ? Found->By[Each.Degree] : 0; };
		for (const auto& Throw : Throws)
		{
			if (const int32 Damage = By(Throw.What); Damage > 0 && Throw.Kind && Now() < Each.Until)
			{
				Made.Damage = Damage;
				Made.Range = By(CharmRange);
				Made.DamageType = Throw.Type;
				Made.Missile = Throw.Kind;
				Made.bStrikesAir = true;
			}
		}
	}
}

void UWarCombat::Wounded(UWarBody& Body, FState& Mine, float Amount, UWarBody* By)
{
	if (!Body.IsAlive() && Charmed(Mine, CharmWard) > 0)
	{
		Mine.Charms.RemoveAll([](const FCharm& Each) { return Each.Spell->Changes.ContainsByPredicate([](const FWarSpell::FChange& One) { return One.What == CharmWard; }); });
		Body.Hits = Body.MaxHits; // before he dies of it
		OnTouch.Broadcast(nullptr, TEXT("heal-group"), Body);
	}
	if (By && !bSpellHurts && By->IsAlive() && By->IsA<UWarUnit>())
	{
		if (const int32 Share = Charmed(*By, CharmVampire); Share > 0) { By->Heal(FMath::FloorToFloat(Amount / Share)); }
	}
}

int32 UWarCombat::ForDaemons(const UWarUnit& Unit, FName Stat) const
{
	static const FName Daemons(TEXT("daemons"));
	const UWarUnit* Lord = WarRules::RaceOf(Unit.UnitType()) == Daemons ? Match->Hero(Unit.GetSide()) : nullptr;
	return Lord && Lord->IsAlive() ? Lord->Learned().Gift(Stat, Daemons) : 0;
}

const UWarCombat::FMana* UWarCombat::CasterOf(const UWarBody& Body) const
{
	const UWarUnit* Unit = ::Cast<UWarUnit>(&Body);
	if (!Unit || !UWarMagic::IsHero(*Unit))
	{
		return Casters.Find(Body.Type);
	}
	const int32 Magery = Unit->UnitType().Skill(EWarSkill::Magery) + Unit->Learned().Items.Bonus(EWarSkill::Magery);
	TUniquePtr<FMana>& Found = HeroMana.FindOrAdd(Magery);
	if (!Found)
	{
		const WarMagic::FMana Has = WarMagic::Mana(Magery);
		Found = MakeUnique<FMana>(FMana{float(Has.Most), 0.f, FMath::Max(Has.Seconds, 0.1f), {}});
	}
	return Found.Get();
}

float UWarCombat::StartMana(const UWarBody& Body) const
{
	const FMana* Caster = CasterOf(Body);
	const UWarUnit* Unit = ::Cast<UWarUnit>(&Body);
	// A hero begins with a point for each of his levels.
	return !Caster ? 0.f : Unit && UWarMagic::IsHero(*Unit) ? FMath::Min(float(Unit->Learned().Level), Caster->Most) : Caster->Start;
}

// Casting

float UWarCombat::SpellReach(const UWarUnit& Hero, const FWarSpell& Spell, int32 Degree) const
{
	return SpellReach(Hero.UnitType().Skill(EWarSkill::Command) + Hero.Learned().Items.Bonus(EWarSkill::Command) + Charmed(Hero, TEXT("command")), Spell, Degree);
}

float UWarCombat::SpellReach(int32 Command, const FWarSpell& Spell, int32 Degree)
{
	static const TMap<FString, float> Times = {{TEXT("command"), 1.f}, {TEXT("half"), 0.5f}, {TEXT("more"), 1.5f}, {TEXT("twice"), 2.f}, {TEXT("thrice"), 3.f}, {TEXT("four-times"), 4.f}};
	const FString& Word = Spell.Radius[Degree];
	const float* Factor = Times.Find(Word);
	static const int32 Most = Magic(TEXT("most-radius"));
	return (Factor ? *Factor * FMath::Min(Command, Most) : FCString::Atof(*Word)) * War::Cell;
}

TArray<UWarBody*> UWarCombat::Struck(UWarUnit& Unit, const FWarSpell& Spell, int32 Degree) const
{
	static const FName Siege(TEXT("siege")), Cavalry(TEXT("cavalry")), Flier(TEXT("flier")), Undead(TEXT("undead")), Daemons(TEXT("daemons")), Machines(TEXT("machines"));
	const float Reach = SpellReach(Unit, Spell, Degree);
	const FName Whom = Spell.Whom;
	if (Whom == TEXT("self") || Reach <= 0.f)
	{
		return {&Unit};
	}
	return Around(Unit, Reach, [&](UWarBody& Body)
	{
		const UWarUnit* Who = ::Cast<UWarUnit>(&Body);
		const UWarBuilding* House = ::Cast<UWarBuilding>(&Body);
		const bool bOwn = Body.GetSide() == Unit.GetSide(), bEnemy = Unit.IsEnemyOf(Body);
		const FName Race = Who ? WarRules::RaceOf(Who->UnitType()) : FName();
		const bool bMachine = Who && (Race == Machines || Who->Has(Siege));
		return Whom == TEXT("enemies") ? bEnemy && Who
			: Whom == TEXT("enemies-and-buildings") ? bEnemy && (Who || House)
			: Whom == TEXT("walking-enemies") ? bEnemy && Who && !Who->Has(Flier)
			: Whom == TEXT("friends") ? bOwn && Who
			: Whom == TEXT("living-friends") ? bOwn && Who && Race != Undead
			: Whom == TEXT("others") ? bOwn && Who && Who != &Unit
			: Whom == TEXT("no-engines") ? bOwn && Who && !Who->Has(Siege)
			: Whom == TEXT("mortals") ? bOwn && Who && Race != Undead && Race != Daemons && !bMachine
			: Whom == TEXT("riders") ? bOwn && Who && Who->Has(Cavalry)
			: Whom == TEXT("own-buildings") ? bOwn && House && House->IsFinished()
			: Whom == TEXT("towers") ? House && House->IsFinished() && House->Sheet() && House->Sheet()->Range > 0 && House->Sheet()->Damage > 0
			: Whom == TEXT("mines") ? Body.IsA<UWarMine>() && !bOwn && Body.CanBeConverted()
			: Whom == TEXT("all") && Who;
	});
}

FString UWarCombat::WhyNotCast(const UWarUnit& Hero, const FWarSpell& Spell) const
{
	if (Spell.Does == TEXT("summon"))
	{
		const AWarSide* Side = Match->Side(Hero.GetSide());
		const FWarUnitType* Type = FWarCatalog::Get().Unit(Spell.More);
		return Side && Type && Side->ArmyUsed + Type->ArmyPoints <= Side->ArmyLimit ? FString() : FString(TEXT("You have no room for new units"));
	}
	if (Spell.Does == TEXT("make-item") && GetWorld()->GetSubsystem<UWarItems>()->Offered(Hero.GetSide()))
	{
		return TEXT("He has an item to choose first");
	}
	// The wall would not know that he has left.
	return Hero.Upon() && (Spell.Does == TEXT("home") || Spell.Does == TEXT("blink")) ? FString(TEXT("He has to come down from the wall first")) : FString();
}

bool UWarCombat::CastLearned(UWarUnit& Unit, FState& Mine, FName Id)
{
	UWarMagic& Rules = *GetWorld()->GetSubsystem<UWarMagic>();
	const FWarSpell* Spell = WarMagic::Find(Id);
	if (!Spell || !Rules.Knows(Unit, *Spell))
	{
		return false;
	}
	if (Mine.Mana < Spell->Mana)
	{
		Rules.Tell(Unit.GetSide(), FString::Printf(TEXT("%s: needs %d mana more"), *Spell->Name, FMath::CeilToInt32(Spell->Mana - Mine.Mana)));
		return false;
	}
	if (const FString Why = WhyNotCast(Unit, *Spell); !Why.IsEmpty())
	{
		Rules.Tell(Unit.GetSide(), Why);
		return false;
	}
	Mine.Mana -= Spell->Mana; // gone whether it works or not
	if (Rules.Succeeds(Unit, *Spell))
	{
		Work(Unit, Mine, *Spell, Rules.Degree(Unit, *Spell));
	}
	else
	{
		Rules.Tell(Unit.GetSide(), Spell->Name + TEXT(" has failed"));
	}
	Gesture(Unit, Mine);
	return true;
}

void UWarCombat::Work(UWarUnit& Unit, FState& Mine, const FWarSpell& Spell, int32 Degree)
{
	UWarMagic& Rules = *GetWorld()->GetSubsystem<UWarMagic>();
	UWarWeather& Weather = *GetWorld()->GetSubsystem<UWarWeather>();
	const FName Does = Spell.Does;
	const int32 Points = WarMagic::Points(Unit.Learned(), Spell, Degree);
	const float Lasts = Spell.Seconds[Degree], Reach = SpellReach(Unit, Spell, Degree);
	const FVector Ground(Unit.Place().X, Unit.Place().Y, GroundOf(Unit));
	if (Does == TEXT("shards"))
	{
		Freeze(Unit, Points, Reach);
		return;
	}
	static const FName OnlyTouch(TEXT("ring-of-fire-touch")), Fire(TEXT("ring-of-fire"));
	const FName Look = Spell.Look == OnlyTouch ? Fire : Spell.Look;
	if (Does == TEXT("summon"))
	{
		const FVector At = Ground + Unit.Facing().Vector() * FVector(War::Cell, War::Cell, 0.f);
		UWarUnit* Called = Match->SpawnUnit(Spell.More, Unit.GetSide(), At, Unit.Facing().Yaw);
		Called->bSummoned = true;
		GetWorld()->GetSubsystem<UWarExperience>()->Give(*Called, Points - Called->Experience);
		OnCast.Broadcast(Unit, Look, At, 0.f);
		return;
	}
	if (Spell.Look != OnlyTouch)
	{
		OnCast.Broadcast(Unit, Look, Ground, Reach);
	}
	if (Does == TEXT("ring"))
	{
		static const float Speed = FWarCatalog::Get().Number(TEXT("spellcaster"), TEXT("ring-speed"));
		FRing& New = Blazes.AddDefaulted_GetRef();
		New.By = &Unit;
		New.At = Ground;
		New.Side = Unit.GetSide();
		New.Damage = Points;
		New.DamageType = DamageOf(Spell.More);
		New.Reach = Reach;
		New.Speed = Speed * War::Cell;
		New.Born = Match->Seconds();
		return;
	}
	if (Does == TEXT("sky"))
	{
		if (Spell.More == TEXT("day-fine")) { Weather.Clear(); Unit.Heal(Points); }
		else if (Spell.More == TEXT("turn")) { Weather.Turn(); }
		else { Weather.Darken(Spell.More == TEXT("night-storm")); }
		return;
	}
	if (Does == TEXT("make-item")) { GetWorld()->GetSubsystem<UWarItems>()->Offer(Unit.GetSide(), Points, Spell.Mana); return; }
	if (Does == TEXT("gem")) { Rules.SetGem(Unit.GetSide(), Points); return; }
	if (Does == TEXT("dig")) { Rules.Dig(Unit.GetSide(), Points, Lasts); return; }
	if (Does == TEXT("freeze-magic")) { Rules.FreezeMagic(Points, Lasts); return; }
	if (Does == TEXT("learn"))
	{
		const bool bHigh = Match->Dice.RandRange(1, 100) <= Points;
		Rules.Teach(Unit.GetSide(), bHigh ? 3 : 1, bHigh ? 3 : 2);
		return;
	}
	if (Does == TEXT("home") || Does == TEXT("blink"))
	{
		const AWarSide* Side = Match->Side(Unit.GetSide());
		FVector To = Side ? Side->StartPoint : Unit.Place();
		if (Does == TEXT("blink"))
		{
			To = Unit.Place(); // stays when all the tries are shut in
			for (int32 Left = 12; Left > 0; --Left)
			{
				const float Turn = Match->Dice.FRandRange(0.f, 2.f * UE_PI), Far = Reach * FMath::Sqrt(Match->Dice.FRandRange(0.05f, 1.f)); // as likely everywhere
				const FVector At = Unit.Place() + FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * Far;
				if (WarLinks::Reaches(Unit, At)) { To = At; break; }
			}
		}
		Jump(Unit, Mine, To);
		OnTouch.Broadcast(&Unit, Look, Unit);
		return;
	}

	// The rest works on bodies. One change for all of them, when it is a morph.
	int32 Stat = 0, By = 0;
	if (Does == TEXT("morph"))
	{
		static const FName Stats[] = {TEXT("combat"), TEXT("speed"), TEXT("damage"), TEXT("hits")};
		const FWarTable* Towers = FWarCatalog::Get().Table(TEXT("hero-magic"), TEXT("morph-tower"));
		Stat = Spell.More == TEXT("tower") ? Match->Dice.RandRange(0, 3) : MakeArrayView(Stats).Find(Spell.More);
		const int32 Most = Spell.More == TEXT("tower") && Towers ? int32(Towers->At(Stats[Stat].ToString(), 1 + Degree)) : Points;
		By = Match->Dice.RandRange(1, 2 * Most) - Most;
		By = (By <= 0 ? By - 1 : By) * (Stat == 3 ? 10 : 1); // never none at all
	}
	const TArray<UWarBody*> Bodies = Struck(Unit, Spell, Degree);
	for (UWarBody* Body : Bodies)
	{
		if (!IsValid(Body) || !Body->IsAlive() || !Body->IsOnMap()) // the death of one may lead to anything
		{
			continue;
		}
		FState& Theirs = State(*Body);
		UWarUnit* Who = ::Cast<UWarUnit>(Body);
		if (!Look.IsNone()) { OnTouch.Broadcast(&Unit, Look, *Body); }
		if (Does == TEXT("strike"))
		{
			TGuardValue<bool> Spells(bSpellHurts, true);
			Body->Hurt(WarRules::Through(Points, Fighter(*Body).Armor[int32(DamageOf(Spell.More))]), &Unit);
		}
		else if (Does == TEXT("mend"))
		{
			Body->Heal(Points);
			if (!Spell.More.IsNone() && Degree >= FCString::Atoi(*Spell.More.ToString()))
			{
				Theirs.Ill = FName();
				Theirs.IllPoints = 0;
			}
		}
		else if (Does == TEXT("charm"))
		{
			if (Spell.More == TEXT("wild"))
			{
				if (Alight(*Body)) { continue; }
				const auto Own = [&](FName What) { const FWarSpell::FChange* Found = Spell.Changes.FindByPredicate([&](const FWarSpell::FChange& Each) { return Each.What == What; }); return Found ? Found->By[Degree] - Found->By[0] : 0; };
				Theirs.BerserkUntil = Now() + Lasts;
				Theirs.BerserkAt = Theirs.BerserkAt > 0.0 ? Theirs.BerserkAt : Now() + 1.0;
				Theirs.Wilder = FIntPoint(Own(CharmCombat), Own(CharmSpeed)); // without Mastery it is the spell of the Shaman
				continue;
			}
			Theirs.Charms.RemoveAll([&](const FCharm& Each) { return Each.Spell == &Spell || Now() >= Each.Until; });
			Theirs.Charms.Add({&Spell, Degree, Now() + Lasts});
		}
		else if (Does == TEXT("fireproof")) { Theirs.FireproofUntil = FMath::Max(Theirs.FireproofUntil, Now() + Lasts); }
		else if (Does == TEXT("ill") && Who) { Sicken(*Who, SpellPoison); }
		else if (Does == TEXT("plague") && Who)
		{
			Body->Hits = FMath::Max(FMath::FloorToFloat(Body->Hits * Points / 100.f), 1.f);
			Sicken(*Who, SpellDisease);
		}
		else if (Does == TEXT("teach") && Who && UWarExperience::Learns(*Who))
		{
			TArray<FString> Most;
			Spell.More.ToString().ParseIntoArray(Most, TEXT(" "));
			GetWorld()->GetSubsystem<UWarExperience>()->Give(*Who, FMath::Min(Points, FCString::Atoi(*Most[FMath::Min(Degree, Most.Num() - 1)]) - Who->Experience));
		}
		else if (Does == TEXT("repair")) { Body->Heal(Points); }
		else if (Does == TEXT("acquire")) { Body->SetSide(Unit.GetSide()); }
		else if (Does == TEXT("shake") && Who) { Shake(Unit, *Who, Spell.More); }
		else if (Does == TEXT("drain")) { Theirs.Mana = FMath::Max(Theirs.Mana - Points, 0.f); }
		else if (Does == TEXT("calm"))
		{
			Theirs.Charms.Reset();
			Theirs.DreadUntil = FMath::Min(Theirs.DreadUntil, Now());
			Theirs.BerserkUntil = FMath::Min(Theirs.BerserkUntil, Now());
			Theirs.FireproofUntil = 0.0;
		}
		else if (Does == TEXT("morph"))
		{
			if (Stat < 3) { Theirs.Morphed[Stat] += By; continue; }
			const float Had = Body->MaxHits;
			Body->MaxHits = FMath::Max(Had + By, 1.f);
			if (UWarBuilding* House = ::Cast<UWarBuilding>(Body)) { House->MorphedHits += Body->MaxHits - Had; }
			Body->Hits = FMath::Clamp(Body->Hits + FMath::Max(By, 0), 1.f, Body->MaxHits);
		}
	}
}

void UWarCombat::Jump(UWarUnit& Unit, FState& Mine, const FVector& To)
{
	Unit.Halt();
	FVector At = URTSUnitOrders::WalkableGoal(Unit.GetOwner(), To);
	FHitResult Hit;
	const FVector Up(0.f, 0.f, 20000.f);
	if (GetWorld()->LineTraceSingleByObjectType(Hit, At + Up, At - Up, FCollisionObjectQueryParams(ECC_WorldStatic))) { At.Z = Hit.ImpactPoint.Z; } // the land, not who stands on it
	Unit.Leave(At);
	Mine.Post = Mine.Walked = Unit.Place();
	Mine.bErrand = false;
	GatheredAt = -1.0;
}

// The heroes of computers, and that of a player who chose the Magic attitude

void UWarCombat::HeroesCast()
{
	static const int32 Crowd = Magic(TEXT("computer-enemies")), LeastChance = Magic(TEXT("computer-chance"));
	static const float Hurt = Magic(TEXT("computer-hurt")) / 100.f, Close = 8.f * War::Cell;
	const UWarMagic& Rules = *GetWorld()->GetSubsystem<UWarMagic>();
	for (const AWarSide* Side : Match->Sides())
	{
		UWarUnit* Hero = const_cast<UWarUnit*>(Match->Hero(Side->Number));
		if (!Hero || !Hero->IsAlive() || !Hero->IsOnMap() || !(Side->bComputer || Hero->Stance == EWarStance::Magic) || !Dread(*Hero).IsNone() || Hero->Doing(EWarOrder::Cast))
		{
			continue;
		}
		FState& Mine = State(*Hero);
		const TArray<const FWarSpell*> Known = Rules.Known(*Hero);
		for (int32 Index = Known.Num() - 1; Index >= 0; --Index) // the higher ones first
		{
			const FWarSpell& Spell = *Known[Index];
			if (Spell.Computer.IsNone() || Spell.Computer == TEXT("never") || Mine.Mana < Spell.Mana || Rules.Chance(*Hero, Spell) < LeastChance)
			{
				continue;
			}
			const int32 Degree = Rules.Degree(*Hero, Spell);
			const auto Enemies = [&]() -> int32 { return Around(*Hero, Close, [&](UWarBody& Body) -> bool { return Hero->IsEnemyOf(Body) && Body.IsA<UWarUnit>(); }).Num(); };
			const auto Of = [&](TFunctionRef<bool(const UWarBody&)> May)
			{
				int32 Count = 0;
				for (const UWarBody* Body : Struck(*Hero, Spell, Degree)) { Count += May(*Body); }
				return Count;
			};
			bool bCast = false;
			if (Spell.Computer == TEXT("fight"))
			{
				bCast = Enemies() > 0 && (Spell.Does == TEXT("summon") ? WhyNotCast(*Hero, Spell).IsEmpty() : Of([&](const UWarBody& Body) -> bool { return !IsCharmed(Body, Spell.Id); }) > 0);
			}
			else if (Spell.Computer == TEXT("hurt")) { bCast = Of([&](const UWarBody& Body) -> bool { return Body.Hits < Body.MaxHits * Hurt; }) >= (Spell.Whom == TEXT("self") ? 1 : 2); }
			else if (Spell.Computer == TEXT("ill")) { bCast = Of([&](const UWarBody& Body) -> bool { return !Illness(Body).IsNone(); }) > 0; }
			else if (Spell.Computer == TEXT("mana")) { bCast = Of([&](const UWarBody& Body) -> bool { return Mana(Body) >= Spell.Mana; }) > 0; }
			else if (Spell.Computer == TEXT("enemies")) { bCast = Of([&](const UWarBody& Body) -> bool { return Body.IsA<UWarUnit>() && !IsCharmed(Body, Spell.Id) && (Spell.Does != TEXT("shake") || Dread(Body).IsNone()); }) >= Crowd; }
			if (bCast && Cast(*Hero, Mine, Spell.Id))
			{
				break;
			}
		}
	}
}
