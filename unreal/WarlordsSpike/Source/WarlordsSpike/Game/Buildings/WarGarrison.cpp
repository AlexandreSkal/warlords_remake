#include "Game/Buildings/WarGarrison.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "GameFramework/Actor.h"

namespace
{
	const FName Garrison(TEXT("garrison"));
	constexpr float Door = 100.f; // cm from a tower at which a unit goes in

	/** What one of a kind adds. */
	struct FGives
	{
		int32 Speed = 0, Combat = 0, Damage = 0, Range = 0, ComputerCombat = 0;
	};

	/** The tables of the mechanic, read once. */
	struct FKinds
	{
		TMap<FName, FName> Who;
		TMap<FName, FGives> Gives;

		static const FKinds& Get()
		{
			static const FKinds Kinds;
			return Kinds;
		}

		FKinds()
		{
			if (const FWarTable* Table = FWarCatalog::Get().Table(Garrison, TEXT("who")))
			{
				for (const TArray<FString>& Row : Table->Rows) { Who.Add(FName(*Row[0]), FName(*Row[1])); }
			}
			if (const FWarTable* Table = FWarCatalog::Get().Table(Garrison, TEXT("bonuses")))
			{
				for (const TArray<FString>& Row : Table->Rows)
				{
					Gives.Add(FName(*Row[0]), {FCString::Atoi(*Row[1]), FCString::Atoi(*Row[2]), FCString::Atoi(*Row[3]), FCString::Atoi(*Row[4]), FCString::Atoi(*Row[5])});
				}
			}
		}
	};
}

FName UWarGarrison::KindOf(const UWarUnit& Unit)
{
	return FKinds::Get().Who.FindRef(Unit.Type);
}

bool UWarGarrison::MayEnter(const UWarUnit& Unit, const UWarBuilding& Building)
{
	return Building.IsAlive() && Building.IsFinished() && Building.GetSide() == Unit.GetSide()
		&& Building.Crew.Num() < Building.Plan().Garrison && !KindOf(Unit).IsNone();
}

void UWarGarrison::Strengthen(const UWarBuilding& Building, FWarFighter& Values)
{
	const AWarSide* Side = Building.GetWorld()->GetSubsystem<UWarMatch>()->Side(Building.GetSide());
	const bool bComputer = Side && Side->bComputer;
	int32 Best = MIN_int32, BestShooter = MIN_int32;
	for (const UWarUnit* Unit : Building.Crew)
	{
		if (!IsValid(Unit))
		{
			continue;
		}
		FGives Gives = FKinds::Get().Gives.FindRef(KindOf(*Unit));
		if (const int32 Times = Unit->Learned().Items.Gift(TEXT("garrison")); Times > 0) // the whole Dwarven Treasure
		{
			for (int32* Each : {&Gives.Speed, &Gives.Combat, &Gives.Damage, &Gives.Range}) { *Each *= Times; }
		}
		Values.Speed += Gives.Speed;
		Values.Combat += Gives.Combat + (bComputer ? Gives.ComputerCombat : 0);
		Values.Damage += Gives.Damage;
		Values.Range += Gives.Range;
		// The best of them says how it hurts, the best shooter how it looks; on a tie who came first.
		const FWarUnitType& Type = Unit->UnitType();
		const int32 Combat = Type.Combat + Unit->MoreCombat;
		if (Combat > Best)
		{
			Best = Combat;
			Values.DamageType = Type.DamageType;
		}
		if (const FWarMissileKind* Missile = FWarArms::Of(Type).Missile; Missile && Combat > BestShooter)
		{
			BestShooter = Combat;
			Values.Missile = Missile;
		}
	}
}

void UWarGarrison::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (!Match)
	{
		return;
	}
	Match->Teach(EWarOrder::Garrison, [this](UWarUnit& Unit, FWarOrder& Order, float)
	{
		UWarBuilding* Tower = Cast<UWarBuilding>(Order.Target.Get());
		if (!Tower || !MayEnter(Unit, *Tower))
		{
			Unit.Halt(); // full by now: the rest stays where it is
			return EWarStep::Done;
		}
		const EWarWalk Walked = Unit.WalkTo(*Tower, Door);
		if (Walked == EWarWalk::Arrived)
		{
			Unit.Stop(); // what waited after it is forgotten: inside it hears nothing
			Unit.Enter(*Tower);
			Tower->Crew.Add(&Unit);
		}
		return Walked == EWarWalk::Walking ? EWarStep::Going : EWarStep::Done;
	});
	Match->TeachClick(75, [](const UWarUnit& Unit, UWarBody* Target, const FVector&, FWarOrder& Out)
	{
		Out.Kind = EWarOrder::Garrison;
		Out.Target = Target;
		const UWarBuilding* Tower = Cast<UWarBuilding>(Target);
		return Tower && MayEnter(Unit, *Tower);
	});
	Match->TeachCommand(TEXT("unload"), [this](AWarSide& Side, const FWarCommand& Command)
	{
		UWarBuilding* Tower = Cast<UWarBuilding>(Command.Subject.Get());
		if (!Tower || !Tower->IsAlive() || Tower->GetSide() != Side.Number)
		{
			return FString(TEXT("Not your building"));
		}
		UWarUnit* Only = Command.Units.IsEmpty() ? nullptr : Cast<UWarUnit>(Command.Units[0].Get());
		if (Tower->Crew.IsEmpty() || (!Command.Units.IsEmpty() && !Tower->Crew.Contains(Only)))
		{
			return FString(TEXT("Nobody is inside"));
		}
		LetOut(*Tower, Only);
		return FString();
	});
	Match->OnDeath.AddWeakLambda(this, [this](UWarBody& Body, UWarBody*)
	{
		if (UWarBuilding* Tower = Cast<UWarBuilding>(&Body))
		{
			LetOut(*Tower, nullptr, FWarCatalog::Get().Number(Garrison, TEXT("fall-damage")));
		}
	});
	Match->OnSideChanged.AddWeakLambda(this, [this](UWarBody& Body, int32)
	{
		if (UWarBuilding* Tower = Cast<UWarBuilding>(&Body))
		{
			LetOut(*Tower);
		}
	});
}

bool UWarGarrison::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarGarrison::LetOut(UWarBuilding& Building, UWarUnit* Only, float Loses) const
{
	const UWarBuildings& Rules = *GetWorld()->GetSubsystem<UWarBuildings>();
	UWarCombat& Combat = *GetWorld()->GetSubsystem<UWarCombat>();
	const TArray<TObjectPtr<UWarUnit>> Inside = Building.Crew;
	for (UWarUnit* Unit : Inside)
	{
		if (Only && Unit != Only)
		{
			continue;
		}
		Building.Crew.Remove(Unit);
		if (!IsValid(Unit))
		{
			continue;
		}
		Unit->Leave(Rules.Exit(Building, Building.Place() + Building.GetOwner()->GetActorForwardVector() * 10000.f));
		Combat.SetStance(*Unit, Unit->Stance); // its post is here now, not where it went in
		Unit->Hurt(Loses, nullptr);
	}
}
