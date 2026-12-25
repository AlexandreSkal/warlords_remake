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
	DOREPLIFETIME(AWarSide, Cheats);
	DOREPLIFETIME(AWarSide, bTest);
}

void AWarSide::Dress()
{
	// Bright on the map and the flags, dark and washed on the clothes. The blue cloth is the owner's (T269); the others are about as light.
	struct FDress { FLinearColor Colour, Cloth; };
	static const FDress Dresses[] = {
		{FLinearColor(0.05f, 0.15f, 0.8f), FLinearColor(0.017f, 0.030f, 0.054f)},
		{FLinearColor(0.7f, 0.04f, 0.03f), FLinearColor(0.066f, 0.014f, 0.012f)},
		{FLinearColor(0.05f, 0.5f, 0.1f), FLinearColor(0.017f, 0.040f, 0.019f)},
		{FLinearColor(0.8f, 0.6f, 0.05f), FLinearColor(0.062f, 0.042f, 0.011f)},
		{FLinearColor(0.35f, 0.08f, 0.7f), FLinearColor(0.036f, 0.018f, 0.054f)},
		{FLinearColor(0.85f, 0.25f, 0.02f), FLinearColor(0.070f, 0.027f, 0.009f)},
		{FLinearColor(0.02f, 0.55f, 0.6f), FLinearColor(0.012f, 0.041f, 0.043f)},
		{FLinearColor(0.75f, 0.15f, 0.4f), FLinearColor(0.062f, 0.021f, 0.034f)}};
	const FDress& Worn = Dresses[FMath::Max(Number - 1, 0) % UE_ARRAY_COUNT(Dresses)];
	Colour = Worn.Colour;
	Cloth = Worn.Cloth;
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
