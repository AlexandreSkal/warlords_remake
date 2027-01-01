#include "Game/Computer/WarComputerLinks.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Economy/WarMine.h"
#include "Game/Economy/WarTrade.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "NavigationSystem.h"

void WarLinks::PlaceMine(UWorld& World, EWarResource Kind, int32 Level, const FVector& At)
{
	World.GetSubsystem<UWarEconomy>()->SpawnMine(Kind, Level, At);
}

bool WarLinks::Converts(const UWarUnit& Unit)
{
	return Unit.GetWorld()->GetSubsystem<UWarEconomy>()->CanConvert(Unit);
}

int32 WarLinks::PlacesFor(const UWarUnit& Unit, const UWarMine& Mine)
{
	const UWarEconomy* Economy = Unit.GetWorld()->GetSubsystem<UWarEconomy>();
	return Economy->CanWork(Unit, Mine) ? Economy->PlacesOf(Unit) : 0;
}

int32 WarLinks::PlacesOfMine(const UWorld& World)
{
	return World.GetSubsystem<UWarEconomy>()->Places();
}

FName WarLinks::PostOf(FName Race)
{
	return UWarTrade::PostOf(Race);
}

bool WarLinks::Trades(const UWarBuilding& Building)
{
	return Building.GetWorld()->GetSubsystem<UWarTrade>()->WhyNot(Building).IsEmpty();
}

int32 WarLinks::TradeRate(const UWorld& World, int32 Side)
{
	return World.GetSubsystem<UWarTrade>()->Rate(Side);
}

FVector WarLinks::Snap(const UWorld& World, FName Type, const FVector& At)
{
	return World.GetSubsystem<UWarBuildings>()->Snap(Type, At, 0);
}

FString WarLinks::WhyNotPlace(const UWorld& World, const AWarSide& Side, FName Type, const FVector& At)
{
	return World.GetSubsystem<UWarBuildings>()->WhyNotPlace(Side.Number, Type, At, 0);
}

int32 WarLinks::BaseLevel(const UWorld& World, int32 Side)
{
	return World.GetSubsystem<UWarBuildings>()->BaseLevel(Side);
}

FWarCost WarLinks::Price(const UWorld& World, const AWarSide& Side, const FWarCost& Sheet, FName What)
{
	return World.GetSubsystem<UWarBuildings>()->Price(Side.Number, Sheet, What);
}

FString WarLinks::WhyNotResearch(const UWarBuilding& Building, FName What)
{
	return Building.GetWorld()->GetSubsystem<UWarBuildings>()->WhyNotResearch(Building, What);
}

bool WarLinks::Reaches(const UWarUnit& Unit, const FVector& At)
{
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Unit.GetWorld());
	const ANavigationData* Mesh = Nav ? Nav->GetDefaultNavDataInstance() : nullptr;
	FNavLocation From, To;
	const FVector Extent(200.f, 200.f, 1000.f);
	if (!Mesh || !Nav->ProjectPointToNavigation(Unit.Place(), From, Extent, Mesh))
	{
		return true;
	}
	return Nav->ProjectPointToNavigation(At, To, Extent, Mesh)
		&& Nav->TestPathSync(FPathFindingQuery(&Unit, *Mesh, From.Location, To.Location));
}

bool WarLinks::IsOnMap(const UWarBody& Body)
{
	return Body.IsOnMap();
}

float WarLinks::Strength(FName Type)
{
	// Two that would bring each other down in the same time are worth the same.
	static const FName Usual = TEXT("dwarf-infantry");
	static TMap<FName, float> Known;
	if (const float* Found = Known.Find(Type))
	{
		return *Found;
	}
	const FWarCatalog& Catalog = FWarCatalog::Get();
	const FWarSheet* Mine = Catalog.Unit(Type);
	const FWarSheet* Other = Catalog.Unit(Usual);
	Mine = Mine ? Mine : Catalog.Building(Type);
	float Result = 0.f;
	if (Mine && Other)
	{
		const float Gives = UWarCombat::DamagePerSecond(Type, Usual);
		const float Takes = FMath::Max(UWarCombat::DamagePerSecond(Usual, Type), 0.01f);
		Result = FMath::Sqrt(Gives * Mine->Hits / (Takes * Other->Hits));
	}
	return Known.Add(Type, Result);
}

float WarLinks::Shoots(const UWarBuilding& Building)
{
	const FWarSheet* Sheet = Building.Sheet();
	return Sheet && Sheet->Damage > 0 && Building.IsFinished() ? Building.GetWorld()->GetSubsystem<UWarCombat>()->Fighter(Building).Range * War::ShotCell() : 0.f; // those inside count
}
