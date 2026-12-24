#include "Game/Hud/WarHudRules.h"

#include "Dom/JsonObject.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

// STAND-IN until T254 and T258 are merged; see the header.

namespace
{
	bool Stands(const UWarMatch& Match, int32 Side, FName Type)
	{
		return Match.Bodies().ContainsByPredicate([&](const UWarBody* Body)
		{
			const UWarBuilding* Building = Cast<UWarBuilding>(Body);
			return Building && Building->IsAlive() && Building->IsFinished() && Building->GetSide() == Side && Building->Type == Type;
		});
	}

	/** What the side lacks: a base level, buildings or researches, resources. */
	FString Lacks(const UWarMatch& Match, int32 Side, int32 Base, const TArray<FString>& Needs, const FWarCost& Price)
	{
		const AWarSide* Owner = Match.Side(Side);
		if (!Owner)
		{
			return TEXT("This side takes no part");
		}
		if (WarHudRules::BaseLevel(Match, Side) < Base)
		{
			return FString::Printf(TEXT("Needs a Citadel of level %d"), Base);
		}
		for (const FString& Need : Needs)
		{
			const FWarBuildingType* Building = FWarCatalog::Get().Building(FName(*Need));
			if (Building ? !Stands(Match, Side, Building->Id) : !Owner->Known.Contains(FName(*Need)))
			{
				return TEXT("Needs ") + (Building ? Building->Name : Need);
			}
		}
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			const EWarResource Kind = EWarResource(Index);
			if (Owner->Stock[Kind] < Price[Kind])
			{
				return FString::Printf(TEXT("Needs %d more %s"), Price[Kind] - Owner->Stock[Kind], War::Name(Kind));
			}
		}
		return FString();
	}

	/** The row of a list on a building's sheet whose Key is Id. */
	const FJsonObject* Row(const FWarBuildingType& Type, const TCHAR* List, const TCHAR* Key, FName Id)
	{
		const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
		if (Type.Raw && Type.Raw->TryGetArrayField(List, Rows))
		{
			for (const TSharedPtr<FJsonValue>& Each : *Rows)
			{
				if (FName(*Each->AsObject()->GetStringField(Key)) == Id)
				{
					return Each->AsObject().Get();
				}
			}
		}
		return nullptr;
	}

	FString LacksRow(const UWarMatch& Match, const UWarBuilding& At, const FJsonObject* Found, const FWarCost& Price)
	{
		if (!Found)
		{
			return TEXT("This building does not make it");
		}
		int32 Base = 0, Level = 0;
		Found->TryGetNumberField(TEXT("baseLevel"), Base);
		if (Found->TryGetNumberField(TEXT("level"), Level) && At.Level < Level)
		{
			return FString::Printf(TEXT("Needs level %d here"), Level);
		}
		TArray<FString> Needs;
		Found->TryGetStringArrayField(TEXT("requires"), Needs);
		return Lacks(Match, At.GetSide(), Base, Needs, Price);
	}

	FWarCost PriceOf(const FJsonObject* From)
	{
		FWarCost Price;
		const TSharedPtr<FJsonObject>* Cost = nullptr;
		if (From && From->TryGetObjectField(TEXT("cost"), Cost))
		{
			for (int32 Index = 0; Index < War::Resources; ++Index)
			{
				(*Cost)->TryGetNumberField(War::Name(EWarResource(Index)), Price[EWarResource(Index)]);
			}
		}
		return Price;
	}
}

// -> UWarBuildings::BaseLevel(Side)
int32 WarHudRules::BaseLevel(const UWarMatch& Match, int32 Side)
{
	int32 Best = 0;
	for (const UWarBody* Body : Match.Bodies())
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Body);
		if (Building && Building->IsAlive() && Building->IsFinished() && Building->GetSide() == Side && Building->Type == TEXT("citadel"))
		{
			Best = FMath::Max(Best, Building->Level);
		}
	}
	return Best;
}

FString WarHudRules::WhyNotBuild(const UWarMatch& Match, int32 Side, FName Type)
{
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	if (!Sheet)
	{
		return TEXT("Nobody knows this building");
	}
	TArray<FString> Needs;
	for (const FName Need : Sheet->Requires)
	{
		Needs.Add(Need.ToString());
	}
	return Lacks(Match, Side, Sheet->BaseLevel, Needs, Sheet->Cost);
}

// -> UWarBuildings::WhyNotPlace(Side, Type, At, Turns)
FString WarHudRules::WhyNotPlace(const UWarMatch& Match, int32 Side, FName Type, const FVector& At, int32 Turns)
{
	const FString Why = WhyNotBuild(Match, Side, Type);
	if (!Why.IsEmpty())
	{
		return Why;
	}
	const FVector2D Half = FVector2D(Size(Type, Turns)) * War::Cell * 0.5;
	const FBox2D Room(FVector2D(At) - Half, FVector2D(At) + Half);
	for (const UWarBody* Body : Match.Bodies())
	{
		if (Body->IsAlive() && !Body->GetOwner()->IsA<APawn>() && Room.ComputeSquaredDistanceToPoint(FVector2D(Body->Place())) < FMath::Square(Body->Radius()))
		{
			return TEXT("Something stands here");
		}
	}
	return FString();
}

// -> FWarBuildingPlan::Of(Type).Size, turned
FIntPoint WarHudRules::Size(FName Type, int32 Turns)
{
	const FWarBuildingType* Sheet = FWarCatalog::Get().Building(Type);
	const FIntPoint Wide = Sheet ? Sheet->Footprint : FIntPoint(1, 1);
	return Turns % 2 ? Wide : FIntPoint(Wide.Y, Wide.X); // the front looks to +X
}

// -> UWarBuildings::Snap(Type, At, Turns)
FVector WarHudRules::Snap(const UWarMatch& Match, FName Type, const FVector& At, int32 Turns)
{
	const FIntPoint Cells = Size(Type, Turns);
	// An odd number of cells has its middle in a cell, an even one on a line.
	const auto Near = [](double Value, int32 Cells)
	{
		const double Middle = Cells % 2 ? War::Cell * 0.5 : 0.0;
		return FMath::RoundToDouble((Value - Middle) / War::Cell) * War::Cell + Middle;
	};
	return FVector(Near(At.X, Cells.X), Near(At.Y, Cells.Y), At.Z);
}

// -> UWarBuildings::WhyNotTrain(At, Unit)
FString WarHudRules::WhyNotTrain(const UWarMatch& Match, const UWarBuilding& At, FName Unit)
{
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(Unit);
	const FString Why = LacksRow(Match, At, Row(At.BuildingType(), TEXT("trains"), TEXT("unit"), Unit), Sheet ? Sheet->Cost : FWarCost());
	const AWarSide* Side = Match.Side(At.GetSide());
	if (Why.IsEmpty() && Sheet && Side && Side->ArmyUsed + Sheet->ArmyPoints > Side->ArmyLimit)
	{
		return TEXT("The army is at its limit");
	}
	return Why;
}

// -> UWarBuildings::WhyNotResearch(At, Research)
FString WarHudRules::WhyNotResearch(const UWarMatch& Match, const UWarBuilding& At, FName Research)
{
	const FJsonObject* Found = Row(At.BuildingType(), TEXT("researches"), TEXT("id"), Research);
	return LacksRow(Match, At, Found, PriceOf(Found));
}

// -> UWarBuildings::WhyNotUpgrade(At, At.Type)
FString WarHudRules::WhyNotUpgrade(const UWarMatch& Match, const UWarBuilding& At)
{
	const TArray<TSharedPtr<FJsonValue>>* Levels = nullptr;
	if (!At.BuildingType().Raw || !At.BuildingType().Raw->TryGetArrayField(TEXT("levels"), Levels) || !Levels->IsValidIndex(At.Level))
	{
		return TEXT("It has no higher level");
	}
	const FJsonObject* Next = (*Levels)[At.Level]->AsObject().Get();
	int32 Base = 0;
	Next->TryGetNumberField(TEXT("baseLevel"), Base);
	return Lacks(Match, At.GetSide(), Base, {}, PriceOf(Next));
}

// -> UWarEconomy::CanConvert(Body)
bool WarHudRules::CanConvert(const UWarMatch&, const UWarBody& Body)
{
	const UWarBuilding* Building = Cast<UWarBuilding>(&Body);
	const UWarUnit* Unit = Cast<UWarUnit>(&Body);
	return Building ? Building->IsFinished() && Building->Type == TEXT("citadel") : Unit && (Unit->Has(TEXT("hero")) || Unit->Has(TEXT("general")));
}

// -> Body.Converting
float WarHudRules::Converting(const UWarMatch&, const UWarBody&)
{
	return -1.f;
}

// -> UWarEconomy::Places()
int32 WarHudRules::MinePlaces(const UWarMatch&)
{
	return 8; // T248, 5
}
