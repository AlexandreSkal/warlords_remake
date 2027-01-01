#include "Game/Start/WarSetup.h"

#include "Game/Battle/WarBench.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"
#include "Kismet/GameplayStatics.h"
#include "NavigationSystem.h"

namespace
{
	const FName File(TEXT("setup-points"));

	// Ours: WBC2 takes the free place nearest to one by chance, 4 or 5 of its cells around the start.
	constexpr int32 MostTries = 1500;
	constexpr float Nearest = 300.f, Apart = 90.f; // cm
	constexpr float Gap = 30.f;                    // cm between two bodies
	constexpr double Detour = 3.0;                 // a longer way round leads behind a cliff or a river

	int32 Value(const TCHAR* Parameter) { return FMath::RoundToInt32(FWarCatalog::Get().Number(File, Parameter)); }

	/** Rows of a table whose first cell is the race. */
	TArray<const TArray<FString>*> RowsOf(const TCHAR* Id, FName Race)
	{
		TArray<const TArray<FString>*> Found;
		if (const FWarTable* Table = FWarCatalog::Get().Table(File, Id))
		{
			for (const TArray<FString>& Row : Table->Rows)
			{
				if (FName(*Row[0]) == Race)
				{
					Found.Add(&Row);
				}
			}
		}
		return Found;
	}
}

int32 WarSetup::Most() { return Value(TEXT("most")); }

TArray<FName> WarSetup::Roster(FName Race)
{
	TArray<FName> Found;
	for (const TArray<FString>* Row : RowsOf(TEXT("basic-units"), Race))
	{
		for (int32 Index = 1; Index < Row->Num(); ++Index)
		{
			if (const FName Type(*(*Row)[Index]); Price(Type) > 0)
			{
				Found.Add(Type);
			}
		}
	}
	return Found;
}

int32 WarSetup::Price(FName Type)
{
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(Type);
	return Sheet ? Sheet->SetupPoints : 0;
}

int32 WarSetup::Spent(const FWarArmy& Army)
{
	int32 All = 0;
	for (const TPair<FName, int32>& Each : Army.Troops)
	{
		All += Price(Each.Key) * Each.Value;
	}
	return All;
}

void WarSetup::Fit(FWarArmy& Army, int32 Points)
{
	const TArray<FName> Sold = Roster(Army.Race);
	Army.Known.Reset();
	Army.Troops.RemoveAll([&](const TPair<FName, int32>& Each) { return !Sold.Contains(Each.Key); });
	while (!Army.Troops.IsEmpty() && Spent(Army) > Points)
	{
		if (--Army.Troops.Last().Value <= 0)
		{
			Army.Troops.Pop();
		}
	}
}

TArray<FName> WarSetup::Computer(FName Race, int32 Points, bool bHalf, FRandomStream& Dice)
{
	TArray<FName> Bought;
	const TArray<const TArray<FString>*> Rows = RowsOf(TEXT("computer-picks"), Race);
	const int32 Group = FMath::Min(Value(TEXT("computer-group")), Rows.Num());
	const int32 Limit = Value(TEXT("computer-most"));
	if (Points <= 0 || Group <= 0)
	{
		return Bought;
	}
	const auto Buy = [&](int32 For, int32 Which)
	{
		TArray<FString> Types;
		(*Rows[For - 1])[Which + 2].ParseIntoArray(Types, TEXT(" "));
		for (const FString& Each : Types)
		{
			if (Bought.Num() < Limit)
			{
				Bought.Add(FName(*Each));
			}
		}
	};
	Buy(1, 0); // its builder
	for (int32 Left = bHalf ? Points / 2 : Points - 1; Left > 0; Left -= Group)
	{
		Buy(FMath::Min(Left, Group), Dice.RandRange(0, 3));
	}
	return Bought;
}

TArray<UWarUnit*> WarSetup::PutAround(UWarMatch& Match, int32 Side, TConstArrayView<FName> Types, const FVector& Around)
{
	UWorld* World = Match.GetWorld();
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(World);
	if (Nav && !Nav->GetDefaultNavDataInstance())
	{
		Nav = nullptr; // an open field of a test
	}
	const FVector Reach(100.f, 100.f, 2000.f);
	FNavLocation Centre(Around);
	if (Nav)
	{
		Nav->ProjectPointToNavigation(Around, Centre, Reach);
	}
	const auto Free = [&](FVector& At, float Radius)
	{
		if (Nav)
		{
			FNavLocation Near;
			double Long = 0.0;
			if (!Nav->ProjectPointToNavigation(At, Near, Reach))
			{
				return false;
			}
			At = Near.Location;
			if (UNavigationSystemV1::GetPathLength(World, Centre.Location, At, Long) != ENavigationQueryResult::Success || Long > FVector::Dist2D(Centre.Location, At) * Detour)
			{
				return false;
			}
		}
		return !Match.Bodies().ContainsByPredicate([&](const UWarBody* Body) { return IsValid(Body) && Body->IsOnMap() && Body->DistanceTo(At) < Radius + Gap; });
	};
	TArray<UWarUnit*> Made;
	TMap<FName, int32> Tried; // places refused to a type stay refused
	for (const FName Type : Types)
	{
		const float Radius = WarStandIn::UnitClass(Type)->GetDefaultObject<AActor>()->GetSimpleCollisionRadius();
		UWarUnit* Unit = nullptr;
		for (int32& Try = Tried.FindOrAdd(Type); Try < MostTries && !Unit; ++Try)
		{
			FVector At = Around + FVector(Nearest + Apart * FMath::Sqrt(float(Try)), 0.f, 0.f).RotateAngleAxis(Try * 137.507764f, FVector::UpVector);
			Unit = Free(At, Radius) ? Match.SpawnUnit(Type, Side, At, (-Around).Rotation().Yaw) : nullptr; // toward the middle of the map, as the hero
		}
		Made.Add(Unit);
	}
	return Made;
}

void WarSetup::Give(UWarMatch& Match, int32 Number, const FString& Options)
{
	AWarSide* Side = Match.Side(Number);
	const int32 Points = FMath::Clamp(UGameplayStatics::GetIntOption(Options, TEXT("Setup"), 0), 0, Most());
	if (!Side || Points <= 0)
	{
		return;
	}
	int32 Left = Points;
	TArray<FName> Types;
	TArray<FWarVeteran> Veterans; // come first
	TArray<int32> Who;
	if (Side->bComputer)
	{
		// The Squire is the weakest level.
		Types = Computer(Side->Race, Points, !Side->Level.IsNone() && Side->Level == FWarComputerLevel::All()[0].Id, Match.Dice);
	}
	else
	{
		const UWarHeroes& Heroes = *Match.GetWorld()->GetSubsystem<UWarHeroes>();
		if (Heroes.Own() && Heroes.Side() == Number)
		{
			const FWarRetinue& Retinue = Heroes.Own()->Retinue;
			Who = WarRetinue::Called(Retinue, UGameplayStatics::ParseOption(Options, TEXT("SetupRetinue")), Points);
			for (const int32 Each : Who)
			{
				Veterans.Add(Retinue.Members[Each]);
				Types.Add(Retinue.Members[Each].Type);
			}
			Left -= WarRetinue::Spent(Retinue, Who);
		}
	}
	if (const FString Text = UGameplayStatics::ParseOption(Options, TEXT("SetupArmy")); !Side->bComputer && !Text.IsEmpty())
	{
		FWarArmy Army;
		if (!FWarArmy::Read(Text, Army) || Army.Race != Side->Race)
		{
			UE_LOG(LogWar, Error, TEXT("Side %d, %s, cannot buy ?SetupArmy=%s"), Number, *Side->Race.ToString(), *Text);
			Army = FWarArmy();
		}
		Fit(Army, Left);
		for (const TPair<FName, int32>& Each : Army.Troops)
		{
			for (int32 Index = 0; Index < Each.Value; ++Index)
			{
				Types.Add(Each.Key);
			}
		}
	}
	Side->SetupPoints = Points;
	// As any new unit: with what the Training of the hero gives (WBC2, 0x49abc0), but who has learned already gets nothing of it.
	const UWarExperience& School = *Match.GetWorld()->GetSubsystem<UWarExperience>();
	int32 Missing = 0;
	const TArray<UWarUnit*> Made = PutAround(Match, Number, Types, Side->StartPoint);
	for (int32 Index = 0; Index < Made.Num(); ++Index)
	{
		if (UWarUnit* Unit = Made[Index])
		{
			const FWarVeteran* Veteran = Veterans.IsValidIndex(Index) ? &Veterans[Index] : nullptr;
			Unit->bStarter = true;
			if (Veteran)
			{
				Unit->Veteran = Who[Index];
				Unit->OwnName = Veteran->Name;
			}
			School.Give(*Unit, Veteran && Veteran->Experience > 0 ? Veteran->Experience : School.Start(Number));
		}
		else
		{
			++Missing;
		}
	}
	UE_LOG(LogWar, Display, TEXT("Side %d begins with %d units for %d set-up points"), Number, Types.Num() - Missing, Points);
	UE_CLOG(Missing > 0, LogWar, Warning, TEXT("No room for %d of them"), Missing);
}
