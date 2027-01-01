#include "Game/Computer/WarVictory.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "GameFramework/Actor.h"

bool UWarVictory::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarVictory::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	if (const FWarTable* List = FWarCatalog::Get().Table(TEXT("standard-victory"), TEXT("significant-buildings")))
	{
		for (const TArray<FString>& Row : List->Rows)
		{
			Buildings.Add(FName(*Row[0]));
		}
	}
	Match->On(EWarPhase::Outcome).AddWeakLambda(this, [this](float) { Judge(); });
	Match->TeachCommand(TEXT("resign"), [this](AWarSide& Side, const FWarCommand&)
	{
		Defeat(Side);
		return FString();
	});
}

bool UWarVictory::IsSignificant(const UWarBody& Body) const
{
	if (!Body.IsAlive())
	{
		return false;
	}
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	return Building ? Building->IsFinished() && Buildings.Contains(Body.Type) : Body.IsA<UWarUnit>();
}

void UWarVictory::Defeat(AWarSide& Side)
{
	if (Side.bLost)
	{
		return;
	}
	Side.bLost = true;
	UE_LOG(LogWar, Display, TEXT("Side %d has been defeated after %.0f s"), Side.Number, Match->Seconds());
	OnLosing.Broadcast(Side);
	const TArray<TObjectPtr<UWarBody>> Now = Match->Bodies(); // the units leave the list as they vanish
	for (UWarBody* Body : Now)
	{
		if (!IsValid(Body) || Body->GetSide() != Side.Number)
		{
			continue;
		}
		if (Body->IsA<UWarUnit>())
		{
			Body->GetOwner()->Destroy();
		}
		else
		{
			Body->SetSide(War::Neutral);
		}
	}
	OnLost.Broadcast(Side);
}

void UWarVictory::Judge()
{
	if (!bWatching)
	{
		return;
	}
	TSet<int32> Alive;
	for (const UWarBody* Body : Match->Bodies())
	{
		if (IsValid(Body) && IsSignificant(*Body))
		{
			Alive.Add(Body->GetSide());
		}
	}
	AWarSide* Last = nullptr;
	int32 Left = 0;
	for (AWarSide* Side : Match->Sides())
	{
		if (!Side->bLost && !Alive.Contains(Side->Number))
		{
			Defeat(*Side);
		}
		if (!Side->bLost)
		{
			Last = Side;
			++Left;
		}
	}
	if (Left < 2)
	{
		bWatching = false;
		Match->End();
		UE_LOG(LogWar, Display, TEXT("The match is over: %s"), Last ? *FString::Printf(TEXT("side %d has won"), Last->Number) : TEXT("nobody is left"));
		OnWon.Broadcast(Last);
	}
}
