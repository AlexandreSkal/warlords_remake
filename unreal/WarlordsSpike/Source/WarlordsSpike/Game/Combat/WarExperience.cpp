#include "Game/Combat/WarExperience.h"

#include "Game/Buildings/WarBuildings.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"

namespace
{
	const FName ExperienceFile(TEXT("unit-experience"));

	int32 PointsFor(const TCHAR* What) { return FWarCatalog::Get().Number(ExperienceFile, What); }
	/** What a table of gains gives one with so much of it on reaching Level. */
	int32 Gain(const TCHAR* Of, double Has, int32 Level)
	{
		const FWarTable* Table = FWarCatalog::Get().Table(ExperienceFile, Of);
		return Table ? Table->At(Has, Level - 1) : 0.0;
	}
	/** Added to what it Has, but not past the most. */
	int32 Capped(int32 Has, int32 More)
	{
		return FMath::Clamp(PointsFor(TEXT("most")) - Has, 0, More);
	}
}

void UWarExperience::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (!Match)
	{
		return;
	}
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Killed, UWarBody* By)
	{
		UWarUnit* Killer = Cast<UWarUnit>(By);
		if (Killer && Killer->IsAlive() && Killer->GetSide() != Killed.GetSide())
		{
			Give(*Killer, Worth(Killed));
		}
	});
}

bool UWarExperience::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

bool UWarExperience::Learns(const UWarUnit& Unit)
{
	static const FName Hero(TEXT("hero")), Titan(TEXT("titan"));
	return !Unit.Has(Hero) && !Unit.Has(Titan);
}

int32 UWarExperience::Worth(const UWarBody& Killed)
{
	if (const UWarUnit* Unit = Cast<UWarUnit>(&Killed))
	{
		return Unit->Has(TEXT("hero")) ? FMath::Max(PointsFor(TEXT("hero")), Unit->Learned().Level + 1) : PointsFor(TEXT("kill"));
	}
	const FWarSheet* Sheet = Killed.Sheet(); // a mine has none
	return PointsFor(Sheet && Sheet->Range > 0 ? TEXT("shooting-building") : TEXT("building"));
}

int32 UWarExperience::Next(const UWarUnit& Unit)
{
	const FWarTable* Levels = FWarCatalog::Get().Table(ExperienceFile, TEXT("levels"));
	return Levels && Learns(Unit) && Unit.Level < Levels->Rows.Num() ? Levels->At(double(Unit.Level + 1)) : 0.0;
}

void UWarExperience::Give(UWarUnit& Unit, int32 Points) const
{
	if (Points <= 0 || !Learns(Unit))
	{
		return;
	}
	Unit.Experience += Points;
	const FWarUnitType& Type = Unit.UnitType();
	const int32 Before = Unit.Level;
	for (int32 At = Next(Unit); At > 0 && Unit.Experience >= At; At = Next(Unit))
	{
		const int32 Level = ++Unit.Level;
		const int32 Combat = Type.Combat + Unit.MoreCombat, Speed = Type.Speed + Unit.MoreSpeed;
		Unit.MoreCombat += Capped(Combat, Gain(TEXT("combat"), Combat, Level));
		Unit.MoreSpeed += Capped(Speed, Gain(TEXT("speed"), Speed, Level));
		Unit.MoreResistance += FWarCatalog::Get().Table(ExperienceFile, TEXT("levels"))->At(double(Level), 2);
		const int32 Hits = Gain(TEXT("hits"), Unit.MaxHits, Level);
		Unit.MaxHits += Hits;
		Unit.Heal(Hits);
	}
	Unit.AddSpeed(TEXT("levels"), Unit.MoreSpeed);
	if (Unit.Level > Before)
	{
		OnLevel.Broadcast(Unit);
	}
}

int32 UWarExperience::Start(int32 Side) const
{
	const UWarUnit* Hero = Match->Hero(Side);
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("training"), TEXT("training"));
	const int32 Learned = GetWorld()->GetSubsystem<UWarBuildings>()->Learned(Side, TEXT("experience"), nullptr, TEXT("all"));
	return Learned + (Hero && Table ? int32(Table->At(double(Hero->UnitType().Skill(EWarSkill::Training) + Hero->Learned().Items.Bonus(EWarSkill::Training)), 3)) : 0);
}
