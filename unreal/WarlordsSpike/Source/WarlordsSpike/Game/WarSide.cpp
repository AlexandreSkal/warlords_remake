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

void AWarSide::Dress()
{
	// Bright on the map and the flags, washed on the clothes. The blue cloth is the owner's (T230); the others are about as light.
	struct FDress { FLinearColor Colour, Cloth; };
	static const FDress Dresses[] = {
		{FLinearColor(0.05f, 0.15f, 0.8f), FLinearColor(0.056f, 0.079f, 0.108f)},
		{FLinearColor(0.7f, 0.04f, 0.03f), FLinearColor(0.160f, 0.040f, 0.034f)},
		{FLinearColor(0.05f, 0.5f, 0.1f), FLinearColor(0.046f, 0.098f, 0.050f)},
		{FLinearColor(0.8f, 0.6f, 0.05f), FLinearColor(0.150f, 0.105f, 0.030f)},
		{FLinearColor(0.35f, 0.08f, 0.7f), FLinearColor(0.090f, 0.050f, 0.130f)},
		{FLinearColor(0.85f, 0.25f, 0.02f), FLinearColor(0.170f, 0.070f, 0.025f)},
		{FLinearColor(0.02f, 0.55f, 0.6f), FLinearColor(0.035f, 0.100f, 0.105f)},
		{FLinearColor(0.75f, 0.15f, 0.4f), FLinearColor(0.150f, 0.055f, 0.085f)}};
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
