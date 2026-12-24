#include "Game/Arena/WarArena.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

namespace
{
	constexpr float Gap = 170.f;         // cm between units of a rank
	constexpr float MachineGap = 380.f;
	constexpr float BuildingGap = 900.f;

	int32 PriceOf(const UWarBody& Body)
	{
		const FWarSheet* Sheet = Body.Sheet();
		return Sheet ? Sheet->Cost.Gold + Sheet->Cost.Metal + Sheet->Cost.Crystal + Sheet->Cost.Stone : 0;
	}
}

const TArray<FWarBattle>& UWarArena::Battles()
{
	static const TArray<FWarBattle> All = []
	{
		TArray<FWarBattle> Made;
		const FName File = TEXT("test-battles");
		const auto Rows = [&](const TCHAR* Name) { const FWarTable* Table = FWarCatalog::Get().Table(File, Name); return Table ? Table->Rows : TArray<TArray<FString>>(); };
		for (const TArray<FString>& Row : Rows(TEXT("battles")))
		{
			Made.Add({FName(*Row[0]), Row[1], FCString::Atof(*Row[2])});
		}
		const auto Of = [&](const FString& Id)
		{
			FWarBattle* Found = Made.FindByPredicate([&](const FWarBattle& Each) { return Each.Id == FName(*Id); });
			UE_CLOG(!Found, LogWar, Error, TEXT("content/mechanics/test-battles.json has no battle %s"), *Id);
			return Found;
		};
		for (const TArray<FString>& Row : Rows(TEXT("lines")))
		{
			const int32 Side = FCString::Atoi(*Row[1]);
			UE_CLOG(Side != 1 && Side != 2, LogWar, Error, TEXT("test-battles.json: side %d of %s is not 1 or 2"), Side, *Row[0]);
			FWarBattle* Battle = Of(Row[0]);
			if (Battle && (Side == 1 || Side == 2))
			{
				Battle->Lines.Add({Side, FName(*Row[2]), FCString::Atoi(*Row[3]), FCString::Atof(*Row[4]) * 100.f, FCString::Atoi(*Row[5]) != 0});
			}
		}
		for (const TArray<FString>& Row : Rows(TEXT("known")))
		{
			if (FWarBattle* Battle = Of(Row[0]))
			{
				Battle->Known.Emplace(FCString::Atoi(*Row[1]), FName(*Row[2]));
			}
		}
		return Made;
	}();
	return All;
}

int32 UWarArena::Find(FName Id)
{
	return Battles().IndexOfByPredicate([&](const FWarBattle& Each) { return Each.Id == Id; });
}

FVector UWarArena::Right()
{
	return FRotator(0.f, 225.f, 0.f).Vector(); // the eye looks along 135 degrees
}

bool UWarArena::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarArena::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Match->On(EWarPhase::Outcome).AddWeakLambda(this, [this](float) { Judge(); });
}

void UWarArena::SetUp(int32 Index)
{
	if (!Battles().IsValidIndex(Index))
	{
		return;
	}
	const TArray<TObjectPtr<UWarBody>> There = Match->Bodies();
	for (UWarBody* Body : There)
	{
		if (IsValid(Body))
		{
			Body->GetOwner()->Destroy();
		}
	}
	Battle = Index;
	Won = 0;
	bFighting = bOver = false;
	Goers.Reset();
	const FWarBattle& Plan = Battles()[Index];
	for (const int32 Number : {1, 2})
	{
		AWarSide* Side = Match->AddSide(Number);
		Side->Known.Reset();
		for (const TPair<int32, FName>& Each : Plan.Known)
		{
			if (Each.Key == Number) { Side->Known.Add(Each.Value); }
		}
		Fighters[Number - 1].Reset();
		Costs[Number - 1] = 0.f;
	}
	GetWorld()->GetSubsystem<UWarCombat>()->ForgetLearned();

	for (const FWarBattleLine& Line : Plan.Lines)
	{
		const FVector Out = Right() * (Line.Side == 1 ? -1.f : 1.f);
		const FWarUnitType* Unit = FWarCatalog::Get().Unit(Line.Type);
		TArray<FVector> Places;
		if (Unit)
		{
			Places = WarFormation::Spread(Line.Count, Out * (Line.Out + 1000.f), Out * Line.Out, Unit->Tags.Contains(TEXT("siege")) ? MachineGap : Gap);
		}
		else
		{
			for (int32 Each = 0; Each < Line.Count; ++Each)
			{
				Places.Add(Out * Line.Out + FVector(-Out.Y, Out.X, 0.0) * ((Each - (Line.Count - 1) * 0.5f) * BuildingGap));
			}
		}
		for (const FVector& Place : Places)
		{
			UWarBody* Made = nullptr;
			if (Unit)
			{
				FHitResult Ground;
				const FVector High(0.f, 0.f, 5000.f);
				const bool bGround = GetWorld()->LineTraceSingleByObjectType(Ground, Place + High, Place - High, FCollisionObjectQueryParams(ECC_WorldStatic));
				Made = Match->SpawnUnit(Line.Type, Line.Side, FVector(Place.X, Place.Y, bGround ? Ground.ImpactPoint.Z : 0.0), (-Out).Rotation().Yaw);
			}
			else
			{
				Made = GetWorld()->GetSubsystem<UWarBuildings>()->SpawnBuilding(Line.Type, Line.Side, Place, 0, true);
			}
			if (!Made)
			{
				continue;
			}
			Fighters[Line.Side - 1].Add(Made);
			Costs[Line.Side - 1] += PriceOf(*Made);
			if (Unit && Line.bGoes) { Goers.Add(Made); }
		}
	}
	Match->Begin();
}

void UWarArena::Fight(int32 Only)
{
	if (Battle == INDEX_NONE || bOver)
	{
		return;
	}
	if (!bFighting)
	{
		bFighting = true;
		Began = Match->Seconds();
	}
	for (const int32 Side : {1, 2})
	{
		if (Only != 0 && Only != Side)
		{
			continue;
		}
		FVector Sum = FVector::ZeroVector;
		int32 Foes = 0;
		for (const TWeakObjectPtr<UWarBody>& Each : Fighters[2 - Side])
		{
			if (Each.IsValid() && Each->IsAlive()) { Sum += Each->Place(); ++Foes; }
		}
		TArray<UWarUnit*> Group;
		for (const TWeakObjectPtr<UWarBody>& Each : Goers)
		{
			UWarUnit* Unit = Cast<UWarUnit>(Each.Get());
			if (Unit && Unit->IsAlive() && Unit->GetSide() == Side) { Group.Add(Unit); }
		}
		if (Foes > 0 && !Group.IsEmpty())
		{
			FWarOrder Go;
			Go.Kind = EWarOrder::AttackMove;
			Go.Place = Sum / Foes;
			Match->Order(Side, Group, Go, false);
		}
	}
}

float UWarArena::Took() const
{
	return bFighting ? (bOver ? Ended : Match->Seconds()) - Began : 0.f;
}

FWarStanding UWarArena::Standing(int32 Side) const
{
	FWarStanding Now;
	if (Side != 1 && Side != 2)
	{
		return Now;
	}
	Now.Had = Fighters[Side - 1].Num();
	Now.Cost = Costs[Side - 1];
	for (const TWeakObjectPtr<UWarBody>& Each : Fighters[Side - 1])
	{
		if (Each.IsValid() && Each->IsAlive())
		{
			++Now.Left;
			Now.Worth += PriceOf(*Each) * Each->Hits / Each->MaxHits;
		}
	}
	return Now;
}

int32 UWarArena::Count(int32 Index, int32 Winner) const
{
	return Counts.FindRef({Index, Winner});
}

void UWarArena::Judge()
{
	if (!bFighting || bOver)
	{
		return;
	}
	const bool bOne = Standing(1).Left > 0, bTwo = Standing(2).Left > 0;
	if ((bOne && bTwo) && Took() < Battles()[Battle].Seconds)
	{
		return;
	}
	bOver = true;
	Ended = Match->Seconds();
	Won = bOne == bTwo ? 0 : bOne ? 1 : 2;
	++Counts.FindOrAdd({Battle, Won});
}
