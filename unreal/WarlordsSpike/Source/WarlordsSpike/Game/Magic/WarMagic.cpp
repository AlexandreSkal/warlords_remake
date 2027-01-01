#include "Game/Magic/WarMagic.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Hero/WarHero.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

namespace
{
	constexpr int32 IceSphere = 9;
}

bool UWarMagic::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarMagic::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (Match)
	{
		Match->On(EWarPhase::World).AddWeakLambda(this, [this](float)
		{
			if (Match->Seconds() >= LookAt)
			{
				LookAt = Match->Seconds() + 1.0;
				LookAtResearches();
			}
		});
	}
}

bool UWarMagic::IsHero(const UWarUnit& Unit)
{
	static const FName Hero(TEXT("hero"));
	return Unit.Has(Hero);
}

bool UWarMagic::Knows(const UWarUnit& Hero, const FWarSpell& Spell) const
{
	return IsHero(Hero) && Spell.Works() && (WarMagic::Knows(Hero.Learned(), Spell) || Better.FindRef({Hero.GetSide(), Spell.Id}) > 0);
}

TArray<const FWarSpell*> UWarMagic::Known(const UWarUnit& Hero) const
{
	TArray<const FWarSpell*> Found;
	if (IsHero(Hero))
	{
		for (const FWarSpell& Each : WarMagic::Spells())
		{
			if (Knows(Hero, Each)) { Found.Add(&Each); }
		}
	}
	return Found;
}

int32 UWarMagic::Skill(const UWarUnit& Hero, const FWarSpell& Spell) const
{
	const int32 Own = WarMagic::Skill(Hero.Learned(), Spell.Sphere);
	// Magery and items help only who has the sphere (0x513200).
	return Spell.Modifier + (Own > 0 ? Own + WarMagic::Mana(Hero.UnitType().Skill(EWarSkill::Magery) + Hero.Learned().Items.Bonus(EWarSkill::Magery)).Bonus + Hero.Learned().Items.Bonus(FName(TEXT("spells"))) : 0) + Better.FindRef({Hero.GetSide(), Spell.Id})
		+ (Spell.Sphere == IceSphere && IsFrozen() ? Ice : 0);
}

int32 UWarMagic::Chance(const UWarUnit& Hero, const FWarSpell& Spell) const
{
	return FMath::Min(WarMagic::Chance(Skill(Hero, Spell)) + Gems.FindRef(Hero.GetSide()), 100);
}

int32 UWarMagic::Degree(const UWarUnit& Hero, const FWarSpell& Spell) const
{
	const AWarSide* Side = Match->Side(Hero.GetSide());
	return WarMagic::Degree(Hero.Learned(), Spell.Sphere, Side && Side->bComputer);
}

bool UWarMagic::Succeeds(const UWarUnit& Hero, const FWarSpell& Spell)
{
	const int32 Of = Chance(Hero, Spell);
	Gems.Remove(Hero.GetSide());
	return Match->Dice.RandRange(1, 100) <= Of;
}

const FWarSpell* UWarMagic::Teach(int32 Side, int32 FromLevel, int32 ToLevel)
{
	const UWarUnit* Hero = Match->Hero(Side);
	TArray<const FWarSpell*> Among;
	for (const FWarSpell& Each : WarMagic::Spells())
	{
		if (Each.Works() && Each.Level() >= FromLevel && Each.Level() <= ToLevel) { Among.Add(&Each); }
	}
	if (!Hero || Among.IsEmpty())
	{
		return nullptr;
	}
	const FWarSpell* Chosen = Among[Match->Dice.RandRange(0, Among.Num() - 1)];
	const bool bKnew = Knows(*Hero, *Chosen);
	Better.FindOrAdd({Side, Chosen->Id}) += int32(WarMagic::Number(TEXT("research-skill")));
	Tell(Side, bKnew ? FString::Printf(TEXT("Your hero casts %s better in this battle"), *Chosen->Name) : FString::Printf(TEXT("Your hero has learned %s for this battle"), *Chosen->Name));
	return Chosen;
}

void UWarMagic::LookAtResearches()
{
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("hero-magic"), TEXT("research"));
	if (!Table)
	{
		return;
	}
	for (const AWarSide* Side : Match->Sides())
	{
		for (const TArray<FString>& Row : Table->Rows)
		{
			const FName Research(*Row[0]);
			const bool bKnown = Side->Known.Contains(Research);
			const int32 At = Given.IndexOfByPredicate([&](const FGiven& Each) { return Each.Side == Side->Number && Each.Research == Research; });
			if (!bKnown && At != INDEX_NONE)
			{
				if (int32* Was = Better.Find({Side->Number, Given[At].Spell})) { *Was -= int32(WarMagic::Number(TEXT("research-skill"))); }
				Given.RemoveAt(At);
			}
			if (!bKnown || At != INDEX_NONE || (Side->bTest && !Match->Hero(Side->Number))) // on the bench the hero may come later
			{
				continue;
			}
			const FWarSpell* Learned = Teach(Side->Number, FCString::Atoi(*Row[1]), FCString::Atoi(*Row[2]));
			Given.Add({Side->Number, Research, Learned ? Learned->Id : FName()});
			if (!Learned)
			{
				Tell(Side->Number, TEXT("You have no hero who could learn the spell")); // it is lost, as in WBC2 (0x432c50)
			}
		}
	}
}

void UWarMagic::Dig(int32 Side, int32 Percent, float Seconds)
{
	Dug.Add(Side, {Percent, Match->Seconds() + Seconds});
}

float UWarMagic::BuildTimes(int32 Side) const
{
	const FDug* Mine = Dug.Find(Side);
	return Mine && Match->Seconds() < Mine->Until ? 1.f - Mine->Percent / 100.f : 1.f;
}

void UWarMagic::FreezeMagic(int32 InMore, float Seconds)
{
	Ice = InMore;
	FrozenUntil = Match->Seconds() + Seconds;
}

bool UWarMagic::IsFrozen() const { return Match->Seconds() < FrozenUntil; }

void UWarMagic::Tell(int32 Side, const FString& Text) const
{
	GetWorld()->GetSubsystem<UWarBuildings>()->OnTold.Broadcast(Side, Text);
}
