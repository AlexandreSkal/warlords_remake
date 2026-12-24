#include "Game/Computer/WarComputerLinks.h"

#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Economy/WarMine.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

#if WAR_HAS_ECONOMY
#include "Game/Economy/WarEconomy.h"
#endif
#if WAR_HAS_BUILDINGS
#include "Game/Buildings/WarBuildings.h"
#endif
#if WAR_HAS_COMBAT
#include "Game/Combat/WarCombat.h"
#endif

void WarLinks::PlaceMine(UWorld& World, EWarResource Kind, int32 Level, const FVector& At)
{
#if WAR_HAS_ECONOMY
	World.GetSubsystem<UWarEconomy>()->SpawnMine(Kind, Level, At);
#else
	AStaticMeshActor* Actor = World.SpawnActor<AStaticMeshActor>(At, FRotator::ZeroRotator);
	UWarMine* Mine = NewObject<UWarMine>(Actor);
	Mine->SetupMine(Kind, Level);
	Mine->Stock = 1000;
	Mine->RegisterComponent();
#endif
}

bool WarLinks::Converts(const UWarUnit& Unit)
{
#if WAR_HAS_ECONOMY
	return Unit.GetWorld()->GetSubsystem<UWarEconomy>()->CanConvert(Unit);
#else
	return Unit.Has(TEXT("hero")) || Unit.Has(TEXT("general"));
#endif
}

int32 WarLinks::PlacesFor(const UWarUnit& Unit, const UWarMine& Mine)
{
#if WAR_HAS_ECONOMY
	const UWarEconomy* Economy = Unit.GetWorld()->GetSubsystem<UWarEconomy>();
	return Economy->CanWork(Unit, Mine) ? Economy->PlacesOf(Unit) : 0;
#else
	return Unit.Has(TEXT("builder")) && Mine.IsAlive() && Mine.GetSide() == Unit.GetSide() && Mine.Workers + 2 <= 8 ? 2 : 0;
#endif
}

int32 WarLinks::PlacesOfMine(const UWorld& World)
{
#if WAR_HAS_ECONOMY
	return World.GetSubsystem<UWarEconomy>()->Places();
#else
	return 8;
#endif
}

FVector WarLinks::Snap(const UWorld& World, FName Type, const FVector& At)
{
#if WAR_HAS_BUILDINGS
	return World.GetSubsystem<UWarBuildings>()->Snap(Type, At, 0);
#else
	return FVector(FMath::GridSnap(At.X, double(War::Cell)), FMath::GridSnap(At.Y, double(War::Cell)), At.Z);
#endif
}

FString WarLinks::WhyNotPlace(const UWorld& World, const AWarSide& Side, FName Type, const FVector& At)
{
#if WAR_HAS_BUILDINGS
	return World.GetSubsystem<UWarBuildings>()->WhyNotPlace(Side.Number, Type, At, 0);
#else
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	if (!Sheet || BaseLevel(World, Side.Number) < Sheet->BaseLevel || !Side.Affords(Sheet->Cost))
	{
		return TEXT("Not yet");
	}
	const float Half = Sheet->Footprint.GetMax() * War::Cell * 0.5f;
	for (const UWarBody* Body : World.GetSubsystem<UWarMatch>()->Bodies())
	{
		if (!Body->IsA<UWarUnit>() && Body->IsAlive() && Body->DistanceTo(At) < Half)
		{
			return TEXT("Something is in the way");
		}
	}
	return FString();
#endif
}

int32 WarLinks::BaseLevel(const UWorld& World, int32 Side)
{
#if WAR_HAS_BUILDINGS
	return World.GetSubsystem<UWarBuildings>()->BaseLevel(Side);
#else
	int32 Best = 0;
	for (const UWarBody* Body : World.GetSubsystem<UWarMatch>()->Bodies())
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		if (Building && Building->Type == TEXT("citadel") && Building->GetSide() == Side && Building->IsAlive() && Building->IsFinished())
		{
			Best = FMath::Max(Best, Building->Level);
		}
	}
	return Best;
#endif
}

bool WarLinks::IsOnMap(const UWarBody& Body)
{
#if WAR_HAS_BUILDINGS
	return Body.IsOnMap();
#else
	return true;
#endif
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
#if WAR_HAS_COMBAT
		const float Gives = UWarCombat::DamagePerSecond(Type, Usual);
		const float Takes = FMath::Max(UWarCombat::DamagePerSecond(Usual, Type), 0.01f);
#else
		const float Gives = Mine->Damage;
		const float Takes = Other->Damage;
#endif
		Result = FMath::Sqrt(Gives * Mine->Hits / (Takes * Other->Hits));
	}
	return Known.Add(Type, Result);
}
