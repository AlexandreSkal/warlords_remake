#include "Game/Economy/WarMine.h"

#include "Net/UnrealNetwork.h"

void UWarMine::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UWarMine, Kind);
	DOREPLIFETIME(UWarMine, Level);
	DOREPLIFETIME(UWarMine, Stock);
	DOREPLIFETIME(UWarMine, Workers);
	DOREPLIFETIME(UWarMine, Ruined);
}

void UWarMine::SetupMine(EWarResource InKind, int32 InLevel, int32 InSide)
{
	Kind = InKind;
	Level = InLevel;
	SetSide(InSide);
}
