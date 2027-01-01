#include "Game/Hero/WarAbility.h"

#include "Game/WarCatalog.h"

namespace
{
	template <class FRow>
	TArray<FRow> Read(const TCHAR* Table, TFunctionRef<FRow(const TArray<FString>&)> Make)
	{
		TArray<FRow> Made;
		const FWarTable* Found = FWarCatalog::Get().Table(TEXT("hero-abilities"), Table);
		if (!Found)
		{
			UE_LOG(LogWar, Error, TEXT("content/mechanics/hero-abilities.json has no table %s"), Table);
			return Made;
		}
		for (const TArray<FString>& Row : Found->Rows)
		{
			Made.Add(Make(Row));
		}
		return Made;
	}

	FName NameOf(const FString& Cell) { return Cell.IsEmpty() ? FName() : FName(*Cell); }
}

const TArray<FWarAbility>& FWarAbility::All()
{
	static const TArray<FWarAbility> Known = Read<FWarAbility>(TEXT("abilities"), [](const TArray<FString>& Row)
	{
		return FWarAbility{NameOf(Row[0]), Row[1], NameOf(Row[2]), FCString::Atoi(*Row[3]), NameOf(Row[4]), Row[5], Row[6]};
	});
	return Known;
}

const FWarAbility* FWarAbility::Find(FName Id)
{
	return All().FindByPredicate([&](const FWarAbility& Each) { return Each.Id == Id; });
}

const TArray<FWarGift>& FWarGift::All()
{
	static const TArray<FWarGift> Known = Read<FWarGift>(TEXT("effects"), [](const TArray<FString>& Row)
	{
		FWarGift Made{NameOf(Row[0]), NameOf(Row[1]), {}, FCString::Atod(*Row[3])};
		TArray<FString> Each;
		Row[2].ParseIntoArrayWS(Each);
		for (const FString& One : Each) { Made.For.Add(FName(*One)); }
		return Made;
	});
	return Known;
}
