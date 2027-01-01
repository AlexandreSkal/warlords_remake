#include "Game/Economy/WarTrade.h"

#include "Game/Buildings/WarBuilding.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

namespace
{
	const FName TradeFile = TEXT("trade");

	struct FPost
	{
		FName Building, Race, Research;
		bool bLearns; // its own race needs the research too
	};

	const TArray<FPost>& Posts()
	{
		static const TArray<FPost> All = []
		{
			TArray<FPost> Made;
			if (const FWarTable* Table = FWarCatalog::Get().Table(TradeFile, TEXT("posts")))
			{
				for (const TArray<FString>& Row : Table->Rows)
				{
					Made.Add({FName(*Row[0]), FName(*Row[1]), FName(*Row[2]), Row[3] == TEXT("yes")});
				}
			}
			return Made;
		}();
		return All;
	}

	const FPost* PostFor(FName Building)
	{
		return Posts().FindByPredicate([&](const FPost& Each) { return Each.Building == Building; });
	}

	TOptional<EWarResource> ResourceOf(FName Name)
	{
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			if (Name == War::Name(EWarResource(Index)))
			{
				return EWarResource(Index);
			}
		}
		return {};
	}
}

FString FWarDeal::Text() const
{
	return FString::Printf(TEXT("%d %s for %d %s"), Gives, War::Name(From), Gets, War::Name(For));
}

bool UWarTrade::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarTrade::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Match = Collection.InitializeDependency<UWarMatch>();
	Match->TeachCommand(TEXT("trade"), [this](AWarSide& Side, const FWarCommand& Command) -> FString
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Command.Subject);
		if (!IsValid(Building) || Building->GetSide() != Side.Number)
		{
			return TEXT("Not your building");
		}
		const FString Why = WhyNot(*Building);
		if (!Why.IsEmpty())
		{
			return Why;
		}
		const TOptional<EWarResource> From = ResourceOf(Command.What), For = ResourceOf(Command.For);
		if (!From || !For)
		{
			return TEXT("There is no such resource");
		}
		const FWarDeal Done = Deal(Side, *From, *For, Command.Number);
		if (Done.Why.IsEmpty())
		{
			// Not AWarSide::Receive: what is only changed was not earned.
			Side.Stock[Done.From] -= Done.Gives;
			Side.Stock[Done.For] += Done.Gets;
			OnTraded.Broadcast(Side.Number, Done);
		}
		return Done.Why;
	});
}

bool UWarTrade::IsPost(FName Building)
{
	return PostFor(Building) != nullptr;
}

FName UWarTrade::PostOf(FName Race)
{
	const FPost* Found = Posts().FindByPredicate([&](const FPost& Each) { return Each.Race == Race; });
	return Found ? Found->Building : FName();
}

FString UWarTrade::WhyNot(const UWarBuilding& Building) const
{
	const FPost* Post = PostFor(Building.Type);
	const AWarSide* Side = Match->Side(Building.GetSide());
	if (!Post || !Side)
	{
		return TEXT("Nothing is traded here");
	}
	if (!Building.IsAlive() || !Building.IsFinished())
	{
		return TEXT("It is not finished");
	}
	return (Side->Race == Post->Race && !Post->bLearns) || Side->Known.Contains(Post->Research) ? FString() : FString(TEXT("Needs the Trade research"));
}

bool UWarTrade::IsNeedless(FName Building, FName Race, FName Research)
{
	const FPost* Post = PostFor(Building);
	return Post && Post->Research == Research && Post->Race == Race && !Post->bLearns;
}

int32 UWarTrade::Rate(int32 Side) const
{
	const UWarUnit* Hero = Match->Hero(Side);
	return FMath::RoundToInt32(FWarCatalog::Get().Number(TradeFile, Hero && Hero->Learned().Gift(TEXT("trade"), TEXT("side")) > 0.0 ? TEXT("rate-with-ability") : TEXT("rate")));
}

FWarDeal UWarTrade::Deal(const AWarSide& Side, EWarResource From, EWarResource For, int32 Amount) const
{
	FWarDeal Made;
	Made.From = From;
	Made.For = For;
	const int64 Percent = Rate(Side.Number);
	const int64 Offered = FMath::Clamp(Amount, 0, FMath::Max(Side.Stock[From], 0));
	const int32 Room = FMath::Max(Side.StockLimit - Side.Stock[For], 0);
	if (From == For)
	{
		Made.Why = TEXT("Choose two different resources");
	}
	else if (Amount <= 0 || Percent <= 0)
	{
		Made.Why = TEXT("Choose an amount");
	}
	else if (Room <= 0)
	{
		Made.Why = FString::Printf(TEXT("No room for more %s"), War::Name(For));
	}
	else if (Offered * Percent < 100)
	{
		Made.Why = FString::Printf(TEXT("Too little %s to trade"), War::Name(From));
	}
	else
	{
		Made.Gets = int32(FMath::Min<int64>(Offered * Percent / 100, Room));
		// The least that brings it: a unit that would only be rounded away stays.
		Made.Gives = int32((Made.Gets * 100 + Percent - 1) / Percent);
	}
	return Made;
}
