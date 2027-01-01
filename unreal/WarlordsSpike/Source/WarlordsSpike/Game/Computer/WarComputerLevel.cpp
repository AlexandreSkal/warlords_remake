#include "Game/Computer/WarComputerLevel.h"

#include "Game/WarCatalog.h"
#include "Game/WarSide.h"
#include "Misc/ConfigCacheIni.h"

namespace
{
	const TCHAR* Section = TEXT("Warlords");
	const TCHAR* Setting = TEXT("ComputerLevel");
}

const TArray<FWarComputerLevel>& FWarComputerLevel::All()
{
	static const TArray<FWarComputerLevel> Levels = []
	{
		constexpr int32 Columns = 10;
		TArray<FWarComputerLevel> Read;
		if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("computer-levels"), TEXT("levels")))
		{
			for (const TArray<FString>& Row : Table->Rows)
			{
				if (Row.Num() < Columns)
				{
					continue;
				}
				const auto Number = [&](int32 Column) { return FCString::Atof(*Row[Column]); };
				FWarComputerLevel& Each = Read.AddDefaulted_GetRef();
				Each.Id = FName(*Row[0]);
				Each.Merchant = Number(1);
				Each.Army = Number(2);
				Each.Research = Number(3) * 0.01f;
				Each.BuildingCombat = Number(4);
				Each.ManaSeconds = Number(5);
				Each.Hero = Number(6) * 0.01f;
				Each.Attack = Number(7) * 0.01f;
				Each.Repairs = Number(8) * 0.01f;
				Each.Experience = Number(9);
			}
		}
		return Read;
	}();
	return Levels;
}

const FWarComputerLevel& FWarComputerLevel::Of(const AWarSide* Side)
{
	static const FWarComputerLevel Player;
	const FWarComputerLevel* Found = Side && Side->bComputer && !Side->Level.IsNone()
		? All().FindByPredicate([&](const FWarComputerLevel& Each) { return Each.Id == Side->Level; }) : nullptr;
	return Found ? *Found : Player;
}

FString FWarComputerLevel::Name() const
{
	FString Text = Id.IsNone() ? FString() : Id.ToString();
	if (!Text.IsEmpty())
	{
		Text[0] = FChar::ToUpper(Text[0]);
	}
	return Text;
}

void UWarLevelChoice::Ask(bool bRemember, TFunction<void(FName)> Then)
{
	Go = MoveTemp(Then);
	bKeep = bRemember;
	FString Saved;
	if (bKeep && GConfig->GetString(Section, Setting, Saved, GGameUserSettingsIni)
		&& FWarComputerLevel::All().ContainsByPredicate([&](const FWarComputerLevel& Each) { return Each.Id == FName(*Saved); }))
	{
		Offered = FName(*Saved);
	}
}

void UWarLevelChoice::Answer(FName Level)
{
	if (!IsAsking() || !FWarComputerLevel::All().ContainsByPredicate([&](const FWarComputerLevel& Each) { return Each.Id == Level; }))
	{
		return;
	}
	Offered = Level;
	if (bKeep)
	{
		GConfig->SetString(Section, Setting, *Level.ToString(), GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
	const TFunction<void(FName)> Then = MoveTemp(Go);
	Go = nullptr;
	Then(Level);
}
