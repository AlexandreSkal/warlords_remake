#include "Game/Buildings/WarBuilding.h"

#include "Dom/JsonObject.h"
#include "Game/WarCatalog.h"
#include "Net/UnrealNetwork.h"

void UWarBuilding::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UWarBuilding, Built);
	DOREPLIFETIME(UWarBuilding, Level);
	DOREPLIFETIME(UWarBuilding, Queue);
	DOREPLIFETIME(UWarBuilding, bHasRally);
	DOREPLIFETIME(UWarBuilding, Rally);
}

const FWarSheet* UWarBuilding::Sheet() const
{
	return FWarCatalog::Get().Building(Type);
}

const FWarBuildingType& UWarBuilding::BuildingType() const
{
	const FWarBuildingType* Found = FWarCatalog::Get().Building(Type);
	static const FWarBuildingType Unknown;
	return Found ? *Found : Unknown;
}

bool UWarBuilding::CanBeConverted() const
{
	const TSharedPtr<FJsonObject>& Raw = BuildingType().Raw;
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	const bool bWorks = Raw && ((Raw->TryGetArrayField(TEXT("trains"), List) && !List->IsEmpty()) || (Raw->TryGetArrayField(TEXT("researches"), List) && !List->IsEmpty()));
	return bWorks && IsAlive() && IsFinished();
}
