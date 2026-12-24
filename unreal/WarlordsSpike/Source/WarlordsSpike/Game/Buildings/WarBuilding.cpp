#include "Game/Buildings/WarBuilding.h"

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
