#include "Game/Buildings/WarBuildingPlan.h"

#include "Dom/JsonObject.h"
#include "Game/WarCatalog.h"

namespace
{
	using FList = TArray<TSharedPtr<FJsonValue>>;

	FWarCost ReadCost(const FJsonObject& From)
	{
		FWarCost Cost;
		const TSharedPtr<FJsonObject>* Part = nullptr;
		if (From.TryGetObjectField(TEXT("cost"), Part))
		{
			for (int32 Index = 0; Index < War::Resources; ++Index)
			{
				(*Part)->TryGetNumberField(War::Name(EWarResource(Index)), Cost[EWarResource(Index)]);
			}
		}
		return Cost;
	}

	FWarBuildingLevel ReadLevel(const FJsonObject& From, const TCHAR* Seconds)
	{
		FWarBuildingLevel Level;
		From.TryGetNumberField(TEXT("baseLevel"), Level.BaseLevel);
		From.TryGetNumberField(Seconds, Level.Seconds);
		From.TryGetNumberField(TEXT("armyLimit"), Level.Army);
		Level.Cost = ReadCost(From);
		const TSharedPtr<FJsonObject>* Stats = nullptr;
		if (From.TryGetObjectField(TEXT("stats"), Stats))
		{
			(*Stats)->TryGetNumberField(TEXT("hits"), Level.Hits);
			(*Stats)->TryGetNumberField(TEXT("view"), Level.View);
		}
		return Level;
	}

	FWarOffer ReadOffer(const FJsonObject& From, const TCHAR* Id)
	{
		FWarOffer Offer;
		Offer.Id = FName(*From.GetStringField(Id));
		From.TryGetStringField(TEXT("name"), Offer.Name);
		From.TryGetStringField(TEXT("effect"), Offer.Effect);
		From.TryGetNumberField(TEXT("seconds"), Offer.Seconds);
		From.TryGetNumberField(TEXT("baseLevel"), Offer.BaseLevel);
		From.TryGetNumberField(TEXT("level"), Offer.Level);
		From.TryGetNumberField(TEXT("limit"), Offer.Most);
		Offer.Cost = ReadCost(From);
		TArray<FString> Requires;
		From.TryGetStringArrayField(TEXT("requires"), Requires);
		for (const FString& Each : Requires)
		{
			Offer.Requires.Add(FName(*Each));
		}
		return Offer;
	}

	void ReadShape(const FWarBuildingType& Type, FWarBuildingPlan& Plan)
	{
		// The rows go from the back of the building to its front, which looks to +X.
		TArray<FString> Shape;
		const TSharedPtr<FJsonObject>* Footprint = nullptr;
		if (Type.Raw->TryGetObjectField(TEXT("footprint"), Footprint))
		{
			(*Footprint)->TryGetStringArrayField(TEXT("shape"), Shape);
			const TSharedPtr<FJsonObject>* Over = nullptr;
			if ((*Footprint)->TryGetObjectField(TEXT("over"), Over))
			{
				(*Over)->TryGetNumberField(TEXT("front"), Plan.OverFront);
				(*Over)->TryGetNumberField(TEXT("back"), Plan.OverBack);
				(*Over)->TryGetNumberField(TEXT("sides"), Plan.OverSides);
			}
		}
		const int32 Deep = Type.Footprint.Y;
		const int32 Wide = Type.Footprint.X;
		Plan.Size = FIntPoint(Deep, Wide);
		Plan.Cells.Reset();
		Plan.Blocks.Reset();
		const auto Corner = [&](int32 Row, int32 Column) { return FVector2D(Row - Deep * 0.5, Column - Wide * 0.5) * War::BuildCell(); };
		for (int32 Row = 0; Row < Deep; ++Row)
		{
			for (int32 Column = 0; Column < Wide; ++Column)
			{
				const auto Solid = [&](int32 At) { return !Shape.IsValidIndex(Row) || !Shape[Row].IsValidIndex(At) || Shape[Row][At] == TEXT('#'); };
				if (!Solid(Column))
				{
					continue;
				}
				const int32 First = Column;
				for (; Column < Wide && Solid(Column); ++Column)
				{
					Plan.Cells.Add(Corner(Row, Column) + FVector2D(War::BuildCell() * 0.5));
				}
				const FBox2D Run(Corner(Row, First), Corner(Row + 1, Column));
				// A run as wide as one that ends at this row makes that one deeper.
				FBox2D* Above = Plan.Blocks.FindByPredicate([&](const FBox2D& Each)
				{
					return Each.Max.X == Run.Min.X && Each.Min.Y == Run.Min.Y && Each.Max.Y == Run.Max.Y;
				});
				if (Above)
				{
					Above->Max.X = Run.Max.X;
				}
				else
				{
					Plan.Blocks.Add(Run);
				}
			}
		}
	}

	FWarBuildingPlan Read(const FWarBuildingType& Type)
	{
		FWarBuildingPlan Plan;
		const FJsonObject& Raw = *Type.Raw;
		const FList* List = nullptr;
		if (Raw.TryGetArrayField(TEXT("levels"), List))
		{
			for (const TSharedPtr<FJsonValue>& Each : *List)
			{
				Plan.Levels.Add(ReadLevel(*Each->AsObject(), TEXT("seconds")));
			}
		}
		if (Plan.Levels.IsEmpty())
		{
			Plan.Levels.Add(ReadLevel(Raw, TEXT("buildSeconds")));
		}
		if (Raw.TryGetArrayField(TEXT("trains"), List))
		{
			for (const TSharedPtr<FJsonValue>& Each : *List)
			{
				FWarOffer Offer = ReadOffer(*Each->AsObject(), TEXT("unit"));
				if (const FWarUnitType* Unit = FWarCatalog::Get().Unit(Offer.Id))
				{
					Offer.Name = Unit->Name;
					Offer.Cost = Unit->Cost;
					Offer.Seconds = Unit->BuildSeconds;
					Plan.Trains.Add(Offer);
				}
				else
				{
					UE_LOG(LogWar, Error, TEXT("%s trains %s, which has no sheet"), *Type.Id.ToString(), *Offer.Id.ToString());
				}
			}
		}
		if (Raw.TryGetArrayField(TEXT("researches"), List))
		{
			for (const TSharedPtr<FJsonValue>& Each : *List)
			{
				bool bWaits = false; // the match has no effect for it yet, so nobody shall pay for it
				if (!Each->AsObject()->TryGetBoolField(TEXT("waits"), bWaits) || !bWaits)
				{
					Plan.Researches.Add(ReadOffer(*Each->AsObject(), TEXT("id")));
				}
			}
		}
		Plan.bBase = Raw.TryGetNumberField(TEXT("armyLimitOther"), Plan.ArmyOther);
		Raw.TryGetBoolField(TEXT("heroBuilds"), Plan.bHeroBuilds);
		Raw.TryGetNumberField(TEXT("garrison"), Plan.Garrison);
		const TSharedPtr<FJsonObject>* Wall = nullptr;
		if (Raw.TryGetObjectField(TEXT("wall"), Wall))
		{
			Plan.Wall = FName(*(*Wall)->GetStringField(TEXT("of")));
			(*Wall)->TryGetBoolField(TEXT("gate"), Plan.bGate);
			(*Wall)->TryGetNumberField(TEXT("walkway"), Plan.Walkway);
		}
		ReadShape(Type, Plan);
		return Plan;
	}
}

FVector2D War::Turned(const FVector2D& Local, int32 Turns)
{
	FVector2D Now = Local;
	for (int32 Left = (Turns & 7) / 2; Left > 0; --Left)
	{
		Now = FVector2D(-Now.Y, Now.X); // to the last digit: cells of straight buildings lie on the grid
	}
	return Turns & 1 ? FVector2D(Now.X - Now.Y, Now.X + Now.Y) * UE_DOUBLE_INV_SQRT_2 : Now;
}

bool FWarPlot::Overlaps(const FWarPlot& Other) const
{
	constexpr double Touch = 1.0; // cm
	const FVector2D Way = Other.Middle - Middle;
	const auto Apart = [&](const FVector2D& Axis)
	{
		const auto Reach = [&](const FWarPlot& Of)
		{
			return FMath::Abs(War::Turned(FVector2D(Of.Half.X, 0.0), Of.Turns) | Axis) + FMath::Abs(War::Turned(FVector2D(0.0, Of.Half.Y), Of.Turns) | Axis);
		};
		return FMath::Abs(Way | Axis) > Reach(*this) + Reach(Other) - Touch;
	};
	for (const int32 Each : {Turns, Other.Turns})
	{
		if (Apart(War::Turned(FVector2D(1.0, 0.0), Each)) || Apart(War::Turned(FVector2D(0.0, 1.0), Each)))
		{
			return false;
		}
	}
	return true;
}

void FWarPlot::Limit(const FWarPlot& Other, FVector4f& Free) const
{
	FBox2D Box(ForceInit); // of the other, as this one looks
	for (const FVector2D& Corner : {FVector2D(1.0, 1.0), FVector2D(1.0, -1.0), FVector2D(-1.0, 1.0), FVector2D(-1.0, -1.0)})
	{
		Box += War::Turned(Other.Middle + War::Turned(Corner * Other.Half, Other.Turns) - Middle, -Turns);
	}
	const double Begins[] = {Box.Min.X, -Box.Max.X, Box.Min.Y, -Box.Max.Y};
	int32 Side = 0;
	for (int32 Index = 1; Index < 4; ++Index)
	{
		Side = Begins[Index] - Half[Index / 2] > Begins[Side] - Half[Side / 2] ? Index : Side;
	}
	Free[Side] = FMath::Min(Free[Side], float(FMath::Max(Begins[Side], Half[Side / 2])));
}

FWarPlot FWarBuildingPlan::Plot(const FVector& Place, int32 Turns) const
{
	FWarPlot Made;
	Made.Half = (FVector2D(Size) + FVector2D(OverFront + OverBack, 2.0 * OverSides)) * War::BuildCell() * 0.5;
	Made.Middle = FVector2D(Place) + War::Turned(FVector2D(OverFront - OverBack, 0.0) * War::BuildCell() * 0.5, Turns);
	Made.Turns = Turns;
	return Made;
}

const FWarBuildingPlan& FWarBuildingPlan::Of(FName Type)
{
	static float MadeFor = War::BuildCell();
	static TMap<FName, FWarBuildingPlan> Plans = []
	{
		TMap<FName, FWarBuildingPlan> Made;
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			Made.Add(Each.Key, Read(Each.Value));
		}
		return Made;
	}();
	static const FWarBuildingPlan None = [] { FWarBuildingPlan Made; Made.Levels.AddDefaulted(); return Made; }();
	if (MadeFor != War::BuildCell())
	{
		MadeFor = War::BuildCell(); // the player tries another size (T530)
		for (TPair<FName, FWarBuildingPlan>& Each : Plans)
		{
			ReadShape(FWarCatalog::Get().Buildings.FindChecked(Each.Key), Each.Value);
		}
	}
	const FWarBuildingPlan* Found = Plans.Find(Type);
	return Found ? *Found : None;
}
