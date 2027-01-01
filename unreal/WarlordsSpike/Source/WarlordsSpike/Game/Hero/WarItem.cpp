#include "Game/Hero/WarItem.h"

#include "Game/WarCatalog.h"

namespace
{
	const FName ItemsFile(TEXT("hero-items"));

	const FWarTable& ItemTable(const TCHAR* Id)
	{
		static const FWarTable None;
		const FWarTable* Found = FWarCatalog::Get().Table(ItemsFile, Id);
		UE_CLOG(!Found, LogWar, Error, TEXT("content/mechanics/hero-items.json has no table %s"), Id);
		return Found ? *Found : None;
	}

	FName NameIn(const FString& Cell) { return Cell.IsEmpty() ? FName() : FName(*Cell); }

	/** A kind of item: the skills it favours, and the most of each. */
	struct FKind
	{
		FName Id;
		FString Name;
		FName Likes[3];
		int32 Most[3];

		static const TArray<FKind>& All()
		{
			static const TArray<FKind> Known = []
			{
				TArray<FKind> Made;
				for (const TArray<FString>& Row : ItemTable(TEXT("kinds")).Rows)
				{
					Made.Add({NameIn(Row[0]), Row[1], {NameIn(Row[2]), NameIn(Row[3]), NameIn(Row[4])}, {FCString::Atoi(*Row[5]), FCString::Atoi(*Row[6]), FCString::Atoi(*Row[7])}});
				}
				return Made;
			}();
			return Known;
		}
	};

	struct FPlace
	{
		FString Name;
		TArray<FString> Kinds;
	};

	const TArray<FPlace>& WornPlaces()
	{
		static const TArray<FPlace> Known = []
		{
			TArray<FPlace> Made;
			for (const TArray<FString>& Row : ItemTable(TEXT("places")).Rows)
			{
				FPlace& Each = Made.AddDefaulted_GetRef();
				Each.Name = Row[1];
				Row[2].ParseIntoArrayWS(Each.Kinds);
			}
			return Made;
		}();
		return Known;
	}

	/** Artifact, Name, Kind, Skill, Bonus, Set. */
	const TArray<FString>* ArtifactRow(FName Id)
	{
		return Id.IsNone() ? nullptr : ItemTable(TEXT("artifacts")).Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Id; });
	}

	constexpr int32 SetOfArtifact = 5;

	int32 Roll(FRandomStream& Dice, int32 Sides) { return Dice.RandRange(1, FMath::Max(Sides, 1)); }

	/** A bonus of a skill the kind likes first, second or third (1 to 3), or of another (4), as 0x43a2c0 throws it. */
	int32 Value(FRandomStream& Dice, const FKind& Kind, int32 Rank, const WarItems::FWish& Wish, bool bMayBeBad)
	{
		const int32 At = Roll(Dice, 100), Most = Rank < 4 ? Kind.Most[Rank - 1] : 0;
		if (Wish.bBetter)
		{
			return Roll(Dice, 3) + 2;
		}
		if (Wish.bBad && bMayBeBad && Rank < 4 && At > 90)
		{
			static const FName Banner(TEXT("banner"));
			return At <= 95 || (Kind.Id == Banner && Rank == 3) ? -1 : Roll(Dice, Most) - (Most + 1);
		}
		if (At > 70)
		{
			// A die with its sides below 0 always falls on them: the second and third skill lose here, which WBC2 cannot have meant.
			return Rank == 4 ? (At > 85 ? 2 : Roll(Dice, 2)) : Rank > 1 ? -Most : At > 85 ? Roll(Dice, Most - 1) + 1 : Roll(Dice, Most);
		}
		return At > 50 ? 2 : 1;
	}

	FWarItem Ordinary(FRandomStream& Dice, const WarItems::FWish& Wish)
	{
		FWarItem Made;
		const TArray<FKind>& Kinds = FKind::All();
		const TArray<TArray<FString>>& Powers = ItemTable(TEXT("powers")).Rows;
		if (Kinds.IsEmpty() || Powers.Num() <= 6)
		{
			return Made;
		}
		const FKind& Kind = Kinds[Roll(Dice, Kinds.Num()) - 1];
		Made.Kind = Kind.Id;
		const int32 Many = Wish.bBetter ? 0 : Roll(Dice, 100);
		const int32 Count = Wish.bBetter ? Roll(Dice, 2) + 1 : Many <= 70 ? 1 : Many <= 95 ? 2 : 3;
		for (int32 Index = 0; Index < Count; ++Index)
		{
			const auto Free = [&](int32 Rank) { return !Kind.Likes[Rank - 1].IsNone() && !MakeArrayView(Made.Powers).Contains(Kind.Likes[Rank - 1]); };
			const int32 At = Roll(Dice, 100);
			const int32 Rank = Wish.bBetter || At > 90 ? 4 : At > 70 && Free(3) ? 3 : At > 50 && Free(2) ? 2 : Free(1) ? 1 : 4;
			FName Power = Rank < 4 ? Kind.Likes[Rank - 1] : FName();
			while (Power.IsNone())
			{
				const FName Other(*Powers[Roll(Dice, Powers.Num()) - 1][0]);
				Power = MakeArrayView(Kind.Likes).Contains(Other) || MakeArrayView(Made.Powers).Contains(Other) ? FName() : Other;
			}
			Made.Powers[Index] = Power;
			Made.Values[Index] = Value(Dice, Kind, Rank, Wish, Count > 1 && Made.Values[0] > -1 && Made.Values[1] > -1);
		}
		int32* V = Made.Values;
		if (Made.Total() < 1)
		{
			V[2] = V[2] < 0 ? 1 : V[2];
			V[1] = V[1] < 0 ? 1 : V[1];
			V[0] = FMath::Max(V[0], 1);
		}
		static const int32 Most = WarItems::Number(TEXT("most-in-all"));
		for (const int32 Index : {2, 1})
		{
			while (Made.Total() > Most && V[Index] > 1) { --V[Index]; }
		}
		return Made;
	}
}

// An item

int32 FWarItem::Bonus(FName Power) const
{
	int32 Sum = 0;
	for (int32 Index = 0; Index < 3; ++Index) { Sum += !Power.IsNone() && Powers[Index] == Power ? Values[Index] : 0; }
	return Sum;
}

int32 FWarItem::Total() const { return Values[0] + Values[1] + Values[2]; }

FString FWarItem::Says() const
{
	TArray<FString> Parts;
	for (int32 Index = 0; Index < 3; ++Index)
	{
		if (!Powers[Index].IsNone()) { Parts.Add(FString::Printf(TEXT("%s %+d"), *FName::NameToDisplayString(Powers[Index].ToString(), false), Values[Index])); }
	}
	return FString::Join(Parts, TEXT(", "));
}

// Those of a hero

const FWarItem& FWarHeroItems::At(int32 Place) const
{
	static const FWarItem None;
	return Places.IsValidIndex(Place) ? Places[Place] : None;
}

bool FWarHeroItems::IsEmpty() const
{
	return !Places.ContainsByPredicate([](const FWarItem& Each) { return Each.IsThere(); });
}

int32 FWarHeroItems::Bonus(FName Power) const
{
	int32 Sum = 0;
	for (int32 Place = 0; Place < FMath::Min(Worn, Places.Num()); ++Place) { Sum += Places[Place].Bonus(Power); }
	return Sum;
}

double FWarHeroItems::Gift(FName What) const
{
	if (Places.IsEmpty())
	{
		return 0.0; // asked for every unit in every blow
	}
	static const TMap<FName, FName> SetOf = []
	{
		TMap<FName, FName> Made;
		for (const TArray<FString>& Row : ItemTable(TEXT("artifacts")).Rows) { Made.Add(FName(*Row[0]), FName(*Row[SetOfArtifact])); }
		return Made;
	}();
	double Sum = 0.0;
	TMap<FName, int32> Sets;
	for (int32 Place = 0; Place < FMath::Min(Worn, Places.Num()); ++Place)
	{
		if (const FName* Set = SetOf.Find(Places[Place].Artifact)) { ++Sets.FindOrAdd(*Set); }
	}
	if (!Sets.IsEmpty())
	{
		static const int32 Whole = WarItems::Number(TEXT("set"));
		for (const TArray<FString>& Row : ItemTable(TEXT("sets")).Rows) // Set, Name, Gives, Amount, Says
		{
			Sum += FName(*Row[2]) == What && Sets.FindRef(FName(*Row[0])) >= Whole ? FCString::Atod(*Row[3]) : 0.0;
		}
	}
	return Sum;
}

int32 FWarHeroItems::Room() const
{
	for (int32 Place = Worn; Place < All; ++Place)
	{
		if (!At(Place).IsThere()) { return Place; }
	}
	return INDEX_NONE;
}

int32 FWarHeroItems::PlaceFor(const FWarItem& Item) const
{
	int32 First = INDEX_NONE;
	for (int32 Place = 0; Place < Worn; ++Place)
	{
		if (Item.IsThere() && WarItems::Fits(Item, Place))
		{
			if (!At(Place).IsThere()) { return Place; }
			First = First == INDEX_NONE ? Place : First;
		}
	}
	return First;
}

void FWarHeroItems::Put(int32 Place, const FWarItem& Item)
{
	if (Place >= 0 && Place < All)
	{
		Places.SetNum(All);
		Places[Place] = Item;
	}
}

FWarItem FWarHeroItems::TakeOut(int32 Place)
{
	const FWarItem Was = At(Place);
	if (Places.IsValidIndex(Place)) { Places[Place] = FWarItem(); }
	return Was;
}

bool FWarHeroItems::Wear(int32 From)
{
	const int32 To = From >= Worn ? PlaceFor(At(From)) : INDEX_NONE;
	if (To == INDEX_NONE)
	{
		return false;
	}
	Places.SwapMemory(From, To);
	return true;
}

bool FWarHeroItems::TakeOff(int32 From)
{
	const int32 To = Room();
	if (From < 0 || From >= Worn || !At(From).IsThere() || To == INDEX_NONE)
	{
		return false;
	}
	Put(To, TakeOut(From));
	return true;
}

// The rules

double WarItems::Number(const TCHAR* Parameter) { return FWarCatalog::Get().Number(ItemsFile, Parameter); }

FString WarItems::PlaceName(int32 Place) { return WornPlaces().IsValidIndex(Place) ? WornPlaces()[Place].Name : FString(TEXT("Backpack")); }

bool WarItems::Fits(const FWarItem& Item, int32 Place)
{
	return Place >= FWarHeroItems::Worn || (WornPlaces().IsValidIndex(Place) && WornPlaces()[Place].Kinds.Contains(Item.Kind.ToString()));
}

FString WarItems::SetText(const FWarItem& Item)
{
	const TArray<FString>* Row = ArtifactRow(Item.Artifact);
	const TArray<FString>* Set = Row ? ItemTable(TEXT("sets")).Rows.FindByPredicate([&](const TArray<FString>& Each) { return Each[0] == (*Row)[SetOfArtifact]; }) : nullptr;
	return Set ? FString::Printf(TEXT("%s, all three: %s"), *(*Set)[1], *(*Set)[4]) : FString();
}

FWarItem WarItems::Artifact(FName Id)
{
	FWarItem Made;
	if (const TArray<FString>* Row = ArtifactRow(Id))
	{
		Made.Artifact = Id;
		Made.Name = (*Row)[1];
		Made.Kind = FName(*(*Row)[2]);
		Made.Powers[0] = FName(*(*Row)[3]);
		Made.Values[0] = FCString::Atoi(*(*Row)[4]);
	}
	return Made;
}

FString WarItems::NameOf(const FWarItem& Item, FRandomStream& Dice)
{
	const FKind* Kind = FKind::All().FindByPredicate([&](const FKind& Each) { return Each.Id == Item.Kind; });
	const FString Type = Kind ? Kind->Name : Item.Kind.ToString();
	if (!Item.Powers[2].IsNone())
	{
		const TArray<TArray<FString>>& People = ItemTable(TEXT("people")).Rows;
		return Type + TEXT(" of ") + (People.IsEmpty() ? FString(TEXT("Sirian")) : People[Roll(Dice, People.Num()) - 1][0]);
	}
	// Skill, then six words before it and six after: one for below 0, and those of 1 to 5.
	const auto Word = [&](int32 Index, int32 From)
	{
		const TArray<FString>* Row = ItemTable(TEXT("powers")).Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Item.Powers[Index]; });
		return Row ? (*Row)[From + FMath::Clamp(Item.Values[Index], 0, 5)] : FString();
	};
	return TEXT("The ") + Word(0, 1) + TEXT(" ") + Type + (Item.Powers[1].IsNone() ? FString() : TEXT(" of ") + Word(1, 7));
}

FWarItem WarItems::Random(FRandomStream& Dice, const FWish& Wish, const TSet<FName>& Taken)
{
	static const int32 Sides = Number(TEXT("artifact-dice"));
	if (Wish.bArtifact && (Roll(Dice, Sides) == 1 || (Wish.bBetter && Roll(Dice, Sides) == 1)))
	{
		TArray<FName> Free;
		for (const TArray<FString>& Row : ItemTable(TEXT("artifacts")).Rows)
		{
			if (!Taken.Contains(FName(*Row[0]))) { Free.Add(FName(*Row[0])); }
		}
		if (!Free.IsEmpty())
		{
			return Artifact(Free[Roll(Dice, Free.Num()) - 1]);
		}
	}
	FWarItem Made = Ordinary(Dice, Wish);
	Made.Name = NameOf(Made, Dice);
	return Made;
}

TArray<FWarItem> WarItems::Choices(FRandomStream& Dice, int32 Total)
{
	static const int32 Many = Number(TEXT("choices")), Tries = Number(TEXT("tries")), BetterFrom = Number(TEXT("better-from"));
	TArray<FName> Kinds;
	for (const FKind& Each : FKind::All()) { Kinds.Add(Each.Id); }
	TArray<FWarItem> Made;
	while (Made.Num() < Many && !Kinds.IsEmpty())
	{
		const int32 Which = Roll(Dice, Kinds.Num()) - 1;
		const FName Kind = Kinds[Which];
		Kinds.RemoveAt(Which);
		FWarItem Found;
		for (int32 Try = 0; Try < Tries; ++Try)
		{
			const FWarItem One = Ordinary(Dice, {Total >= BetterFrom, false, false});
			if (One.Kind == Kind && One.Total() == Total) { Found = One; break; }
		}
		if (!Found.IsThere())
		{
			TArray<FName> Powers;
			for (const TArray<FString>& Row : ItemTable(TEXT("powers")).Rows) { Powers.Add(FName(*Row[0])); }
			Found.Kind = Kind;
			int32 Left = Total;
			for (int32 Index = 0; Index < 3 && Left > 0; ++Index)
			{
				const int32 Of = Roll(Dice, Powers.Num()) - 1;
				Found.Powers[Index] = Powers[Of];
				Powers.RemoveAt(Of);
				Found.Values[Index] = Index < 2 ? FMath::Min(5, Left) : Left;
				Left -= Found.Values[Index];
			}
		}
		Found.Name = NameOf(Found, Dice);
		Made.Add(Found);
	}
	return Made;
}

double WarItems::Faster(double Share, int32 Levels)
{
	const TArray<TArray<FString>>& Rows = ItemTable(TEXT("times")).Rows; // from 0 on: what part is left
	const auto Left = [&](int32 Level) { return Rows.IsValidIndex(Level) ? 1.0 / FCString::Atod(*Rows[Level][1]) : 1.0; };
	if (Levels <= 0 || Rows.IsEmpty())
	{
		return Share;
	}
	int32 Has = 0;
	while (Has + 1 < Rows.Num() && Left(Has + 1) >= Share - 0.001) { ++Has; }
	return Left(FMath::Min(Has + Levels, Rows.Num() - 1));
}
