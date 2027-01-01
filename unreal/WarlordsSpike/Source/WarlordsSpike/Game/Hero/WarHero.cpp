#include "Game/Hero/WarHero.h"

#include "Game/WarCatalog.h"

static_assert(War::Attributes == 4 && War::Skills == 10, "FWarHero::Bought and Extra have one place for each");

namespace
{
	const FName LevelsFile(TEXT("hero-levels"));

	const FWarTable& LevelTable(const TCHAR* Id)
	{
		static const FWarTable None;
		const FWarTable* Found = FWarCatalog::Get().Table(LevelsFile, Id);
		return Found ? *Found : None;
	}

	const TArray<FString>* RowOf(const FWarTable& Table, FName Key)
	{
		return Key.IsNone() ? nullptr : Table.Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Key; });
	}

	int32 LevelFor(const TCHAR* What) { return FWarCatalog::Get().Number(LevelsFile, What); }

	/** Adds the columns from First on to the attributes. */
	void AddTo(FWarUnitType& Sheet, const TArray<FString>* Row, int32 First)
	{
		for (int32 Index = 0; Row && Index < War::Attributes; ++Index)
		{
			Sheet.Attributes[Index] += FCString::Atoi(*(*Row)[First + Index]);
		}
	}

	/** A cell may name more than one race. */
	bool Names(const FString& Cell, FName What)
	{
		TArray<FString> Each;
		Cell.ParseIntoArrayWS(Each);
		return Each.ContainsByPredicate([&](const FString& One) { return FName(*One) == What; });
	}

	// Columns of the table of classes.
	constexpr int32 OfProfession = 1, OfRace = 2, ClassAttributes = 3, ClassArmor = ClassAttributes + War::Attributes;
}

int32 FWarHero::Next() const
{
	const FWarTable& Levels = LevelTable(TEXT("levels"));
	return Level < Levels.Rows.Num() ? Levels.At(double(Level + 1)) : 0.0;
}

void FWarHero::Learn(const FWarUnitType& Base, int32 More)
{
	Experience += FMath::Max(More, 0);
	const FWarTable* Training = FWarCatalog::Get().Table(TEXT("training"), TEXT("training"));
	for (int32 At = Next(); At > 0 && Experience >= At; At = Next())
	{
		++Level;
		const int32 Gained = LevelTable(TEXT("levels")).At(double(Level), 2);
		if (Gained > 0)
		{
			Points += Gained + (Training ? int32(Training->At(double(Grown(Base).Skill(EWarSkill::Training)), 2)) : 0);
		}
	}
}

TArray<FName> FWarHero::Choices(FName Race) const
{
	TArray<FName> Open;
	if (!Class.IsNone() || Level < LevelFor(Profession.IsNone() ? TEXT("profession-level") : TEXT("class-level")))
	{
		return Open;
	}
	for (const TArray<FString>& Row : LevelTable(TEXT("classes")).Rows)
	{
		const FName Of(*Row[OfProfession]);
		if (Names(Row[OfRace], Race) && (Profession.IsNone() || Of == Profession))
		{
			Open.AddUnique(Profession.IsNone() ? Of : FName(*Row[0]));
		}
	}
	return Open;
}

bool FWarHero::Choose(FName Race, FName What)
{
	if (!Choices(Race).Contains(What))
	{
		return false;
	}
	(Profession.IsNone() ? Profession : Class) = What;
	return true;
}

int32 FWarHero::Price(const FWarUnitType& Base, EWarAttribute What) const
{
	const int32 Index = int32(What);
	const TArray<FString>* Limits = RowOf(LevelTable(TEXT("limits")), Class);
	const TArray<FString>* Kinds = RowOf(LevelTable(TEXT("prices")), Class);
	if (!Limits || !Kinds || Grown(Base).Attributes[Index] >= FCString::Atoi(*(*Limits)[Index + 1]))
	{
		return 0;
	}
	const FWarTable& Prices = LevelTable(TEXT("price"));
	const FString& Kind = (*Kinds)[Index + 1];
	return Prices.At(Kind, 1) + Bought[Index] * Prices.At(Kind, 2);
}

bool FWarHero::Buy(const FWarUnitType& Base, EWarAttribute What)
{
	const int32 Cost = Price(Base, What);
	if (Cost <= 0 || Cost > Points)
	{
		return false;
	}
	Points -= Cost;
	++Bought[int32(What)];
	return true;
}

FWarUnitType FWarHero::Grown(const FWarUnitType& Base) const
{
	FWarUnitType Made = Base;
	const TArray<FString>* Calling = RowOf(LevelTable(TEXT("classes")), Class);
	AddTo(Made, RowOf(LevelTable(TEXT("professions")), Profession), 1);
	AddTo(Made, Calling, ClassAttributes);
	for (int32 Index = 0; Index < War::Attributes; ++Index)
	{
		Made.Attributes[Index] += Bought[Index];
	}
	for (int32 Index = 0; Calling && Index < War::DamageTypes; ++Index)
	{
		Made.Armor[Index] = FCString::Atoi(*(*Calling)[ClassArmor + Index]);
	}
	FWarCatalog::Get().WorkOutHero(Made, Extra);
	return Made;
}
