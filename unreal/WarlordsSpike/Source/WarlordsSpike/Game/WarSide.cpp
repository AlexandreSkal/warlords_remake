#include "Game/WarSide.h"

#include "Engine/World.h"
#include "Game/WarMatch.h"
#include "Net/UnrealNetwork.h"

AWarSide::AWarSide()
{
	bReplicates = true;
	bAlwaysRelevant = true;
}

void AWarSide::BeginPlay()
{
	Super::BeginPlay();
	if (UWarMatch* Match = GetWorld()->GetSubsystem<UWarMatch>())
	{
		Match->Join(*this);
	}
}

void AWarSide::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AWarSide, Number);
	DOREPLIFETIME(AWarSide, Race);
	DOREPLIFETIME(AWarSide, Colour);
	DOREPLIFETIME(AWarSide, Cloth);
	DOREPLIFETIME(AWarSide, bComputer);
	DOREPLIFETIME(AWarSide, Level);
	DOREPLIFETIME(AWarSide, bLost);
	DOREPLIFETIME(AWarSide, Stock);
	DOREPLIFETIME(AWarSide, StockLimit);
	DOREPLIFETIME(AWarSide, Known);
	DOREPLIFETIME(AWarSide, ArmyUsed);
	DOREPLIFETIME(AWarSide, ArmyLimit);
}

bool AWarSide::Affords(const FWarCost& Price) const
{
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		if (Stock[EWarResource(Index)] < Price[EWarResource(Index)])
		{
			return false;
		}
	}
	return true;
}

bool AWarSide::Pay(const FWarCost& Price)
{
	if (!Affords(Price))
	{
		return false;
	}
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		Stock[EWarResource(Index)] -= Price[EWarResource(Index)];
	}
	return true;
}

int32 AWarSide::Receive(EWarResource Kind, int32 Amount)
{
	const int32 Fits = FMath::Clamp(StockLimit - Stock[Kind], 0, FMath::Max(Amount, 0));
	Stock[Kind] += Fits;
	Earned[Kind] += Fits;
	Wasted[Kind] += FMath::Max(Amount, 0) - Fits;
	return Fits;
}

void AWarSide::Refund(const FWarCost& Price)
{
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		Stock[EWarResource(Index)] += Price[EWarResource(Index)];
	}
}
