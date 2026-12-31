#include "Game/Campaign/WarEtheria.h"

#include "Dom/JsonObject.h"
#include "Game/WarMatch.h"
#include "Math/RandomStream.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	TSharedPtr<FJsonObject> ReadJson(const FString& File)
	{
		FString Text;
		TSharedPtr<FJsonObject> Json;
		if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json)
		{
			UE_LOG(LogWar, Error, TEXT("The campaign cannot read %s"), *File);
			return nullptr;
		}
		return Json;
	}

	/** The number At stands on, and moves behind it. */
	float ReadNumber(const TCHAR*& At)
	{
		while (*At == ' ' || *At == ',') { ++At; }
		const float Value = FCString::Atof(At);
		while (FChar::IsDigit(*At) || *At == '.' || *At == '-') { ++At; }
		return Value;
	}

	/** The lines of an SVG path of M, L and Z. */
	TArray<TArray<FVector2f>> ReadLines(const FString& Path)
	{
		TArray<TArray<FVector2f>> Made;
		const TCHAR* At = *Path;
		while (*At)
		{
			if (*At == 'M')
			{
				Made.AddDefaulted();
			}
			if ((*At == 'M' || *At == 'L') && !Made.IsEmpty())
			{
				++At;
				const float X = ReadNumber(At);
				Made.Last().Add(FVector2f(X, ReadNumber(At)));
				continue;
			}
			if (*At == 'Z' && !Made.IsEmpty() && !Made.Last().IsEmpty())
			{
				Made.Last().Add(FVector2f(Made.Last()[0]));
			}
			++At;
		}
		return Made;
	}

	bool Inside(const TArray<TArray<FVector2f>>& Shape, const FVector2D& Point)
	{
		bool bIn = false;
		for (const TArray<FVector2f>& Line : Shape)
		{
			for (int32 Index = 1; Index < Line.Num(); ++Index)
			{
				const FVector2f A = Line[Index - 1], B = Line[Index];
				if ((A.Y > Point.Y) != (B.Y > Point.Y) && Point.X < A.X + (Point.Y - A.Y) * (B.X - A.X) / (B.Y - A.Y))
				{
					bIn = !bIn;
				}
			}
		}
		return bIn;
	}

	/** All over a province, not quite in rows. */
	TArray<FVector2D> Glitter(const FWarProvince& Of, int32 Number)
	{
		TArray<FVector2D> Made;
		const FVector2D Wide = Of.Box.GetSize();
		const double Gap = FMath::Max(20.0, FMath::Sqrt(Wide.X * Wide.Y) / 4.5);
		for (int32 Row = 0; Row * Gap <= Wide.Y; ++Row)
		{
			for (int32 Column = 0; Column * Gap <= Wide.X; ++Column)
			{
				const double Shift = FMath::Sin((Row * 7 + Column * 13 + Number) * 12.9898) * 0.3;
				const FVector2D Spot = Of.Box.Min + FVector2D(Column + 0.5 * (Row % 2) + 0.25 + Shift, Row + 0.5 - Shift) * Gap;
				if (Inside(Of.Shape, Spot))
				{
					Made.Add(Spot);
				}
			}
		}
		return Made.IsEmpty() ? TArray<FVector2D>{Of.At} : Made;
	}
}

bool FWarEtheria::Read(const FString& Folder, const FString& Look)
{
	const TSharedPtr<FJsonObject> World = ReadJson(Folder / TEXT("etheria.json")), Map = ReadJson(Folder / Look / TEXT("borders.json")), Rules = ReadJson(Folder / TEXT("etheria/campaign.json"));
	const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
	const TArray<TSharedPtr<FJsonValue>>* Edges = nullptr;
	const TSharedPtr<FJsonObject>* Shapes = nullptr;
	const TSharedPtr<FJsonObject>* Chances = nullptr;
	const TSharedPtr<FJsonObject>* Paints = nullptr;
	const TSharedPtr<FJsonObject>* Places = nullptr;
	if (!World || !Map || !Rules || !World->TryGetArrayField(TEXT("provinces"), Rows) || !Map->TryGetArrayField(TEXT("borders"), Edges) || !Map->TryGetObjectField(TEXT("shapes"), Shapes)
		|| !Rules->TryGetObjectField(TEXT("chances"), Chances) || !Rules->TryGetObjectField(TEXT("colours"), Paints))
	{
		return false;
	}
	*this = FWarEtheria();
	Wide = FVector2D(Map->GetNumberField(TEXT("width")), Map->GetNumberField(TEXT("height")));
	FirstRace = Rules->GetStringField(TEXT("first"));
	Field = Rules->GetStringField(TEXT("battlefield"));
	Shared = (*Chances)->GetNumberField(TEXT("shared"));
	Every = (*Chances)->GetNumberField(TEXT("each"));
	Largest = (*Chances)->GetNumberField(TEXT("largest"));
	for (const auto& Paint : (*Paints)->Values)
	{
		Colours.Add(FString(*Paint.Key), FLinearColor(FColor::FromHex(Paint.Value->AsString())));
	}

	Map->TryGetObjectField(TEXT("places"), Places);
	TMap<int32, int32> ByNumber;
	TMap<FString, int32> ById;
	for (const TSharedPtr<FJsonValue>& Row : *Rows)
	{
		const FJsonObject& From = *Row->AsObject();
		const int32 Number = From.GetIntegerField(TEXT("number"));
		const int32 Index = All.AddDefaulted();
		FWarProvince& Made = All[Index];
		Made.Number = Number;
		Made.Id = From.GetStringField(TEXT("id"));
		Made.Name = From.GetStringField(TEXT("name"));
		From.TryGetStringField(TEXT("description"), Made.Text);
		Made.Race = From.GetStringField(TEXT("race"));
		Made.bCapital = From.GetBoolField(TEXT("capital"));
		Made.Crowns = From.GetIntegerField(TEXT("tribute"));
		From.TryGetStringField(TEXT("battlefield"), Made.Battlefield);
		const TArray<TSharedPtr<FJsonValue>>& At = From.GetArrayField(TEXT("at"));
		Made.At = FVector2D(At[0]->AsNumber(), At[1]->AsNumber()) * Wide;
		if (const TSharedPtr<FJsonObject>* Place = nullptr; Places && (*Places)->TryGetObjectField(Made.Id, Place))
		{
			const TArray<TSharedPtr<FJsonValue>>& Foot = (*Place)->GetArrayField(TEXT("at"));
			Made.At = FVector2D(Foot[0]->AsNumber(), Foot[1]->AsNumber());
			Made.Figure = (*Place)->GetStringField(TEXT("figure"));
		}
		FString Path;
		(*Shapes)->TryGetStringField(FString::FromInt(Number), Path);
		Made.Shape = ReadLines(Path);
		for (const TArray<FVector2f>& Line : Made.Shape)
		{
			for (const FVector2f& Point : Line)
			{
				Made.Box += FVector2D(Point);
			}
		}
		if (!Made.Box.bIsValid)
		{
			UE_LOG(LogWar, Error, TEXT("The province %s has no shape on the map"), *Made.Id);
			return false;
		}
		Made.Spots = Glitter(Made, Number);
		ByNumber.Add(Number, Index);
		ById.Add(Made.Id, Index);
		if (Made.bCapital)
		{
			Races.Add({From.GetStringField(TEXT("owner")), Index, {Index}});
		}
	}
	for (int32 Index = 0; Index < All.Num(); ++Index)
	{
		for (const TCHAR* How : {TEXT("land"), TEXT("sea")})
		{
			for (const TSharedPtr<FJsonValue>& Id : (*Rows)[Index]->AsObject()->GetArrayField(How))
			{
				if (const int32* Found = ById.Find(Id->AsString()))
				{
					All[Index].Near.AddUnique(*Found);
				}
			}
		}
	}
	for (const TSharedPtr<FJsonValue>& Edge : *Edges)
	{
		const TArray<TSharedPtr<FJsonValue>>& Parts = Edge->AsArray();
		const int32 *A = ByNumber.Find(int32(Parts[0]->AsNumber())), *B = ByNumber.Find(int32(Parts[1]->AsNumber()));
		for (TArray<FVector2f>& Line : ReadLines(Parts[2]->AsString()))
		{
			FWarBorder& Made = Rims.AddDefaulted_GetRef();
			Made.Kind = !A || !B ? FWarBorder::EKind::Coast : All[*A].Race == All[*B].Race ? FWarBorder::EKind::Province : FWarBorder::EKind::Realm;
			for (const FVector2f& Point : Line)
			{
				Made.Box += FVector2D(Point);
			}
			Made.Line = MoveTemp(Line);
		}
	}
	if (const TArray<TSharedPtr<FJsonValue>>* Houses = nullptr; Map->TryGetArrayField(TEXT("villages"), Houses))
	{
		for (const TSharedPtr<FJsonValue>& Each : *Houses)
		{
			const TArray<TSharedPtr<FJsonValue>>& At = Each->AsObject()->GetArrayField(TEXT("at"));
			Hamlets.Add({FVector2D(At[0]->AsNumber(), At[1]->AsNumber()), Each->AsObject()->GetStringField(TEXT("figure"))});
		}
		Hamlets.Sort([](const FWarVillage& A, const FWarVillage& B) { return A.At.Y < B.At.Y; });
	}
	return !Races.IsEmpty();
}

const FString& FWarEtheria::Battlefield(int32 Province) const
{
	return All.IsValidIndex(Province) && !All[Province].Battlefield.IsEmpty() ? All[Province].Battlefield : Field;
}

int32 FWarEtheria::Find(const FString& Id) const
{
	return All.IndexOfByPredicate([&](const FWarProvince& Each) { return Each.Id == Id; });
}

int32 FWarEtheria::Under(const FVector2D& Point) const
{
	return All.IndexOfByPredicate([&](const FWarProvince& Each) { return Each.Box.IsInside(Point) && Inside(Each.Shape, Point); });
}

const FWarRealm* FWarEtheria::Realm(const FString& Race) const
{
	return Races.FindByPredicate([&](const FWarRealm& Each) { return Each.Race == Race; });
}

const FWarRealm* FWarEtheria::Holder(int32 Province) const
{
	return Races.FindByPredicate([&](const FWarRealm& Each) { return Each.Lands.Contains(Province); });
}

int32 FWarEtheria::Crowns(const FWarRealm& Realm) const
{
	int32 Sum = 0;
	for (const int32 Land : Realm.Lands)
	{
		Sum += All[Land].Crowns;
	}
	return Sum;
}

TArray<int32> FWarEtheria::Targets(const FString& Race) const
{
	TArray<int32> Found;
	if (const FWarRealm* Own = Realm(Race))
	{
		for (int32 Index = 0; Index < All.Num(); ++Index)
		{
			if (!Own->Lands.Contains(Index) && Own->Lands.ContainsByPredicate([&](int32 Land) { return All[Land].Near.Contains(Index); }))
			{
				Found.Add(Index);
			}
		}
	}
	return Found;
}

TOptional<FWarTaken> FWarEtheria::Take(const FString& Race, int32 Province)
{
	if (!Targets(Race).Contains(Province))
	{
		return {};
	}
	FWarTaken Made{Race, Province, FString()};
	for (FWarRealm& Each : Races)
	{
		if (Each.Lands.Remove(Province))
		{
			Made.From = Each.Race;
		}
	}
	Races.FindByPredicate([&](const FWarRealm& Each) { return Each.Race == Race; })->Lands.Add(Province);
	return Made;
}

TArray<FWarTaken> FWarEtheria::OthersMove(const FString& Race, FRandomStream& Dice)
{
	TArray<FWarTaken> Made;
	TArray<FString> Alive, Big;
	int32 Most = 0;
	for (const FWarRealm& Each : Races)
	{
		if (Each.Race != Race && !Each.Lands.IsEmpty())
		{
			Alive.Add(Each.Race);
			Most = FMath::Max(Most, Each.Lands.Num());
		}
	}
	for (const FString& Each : Alive)
	{
		if (Realm(Each)->Lands.Num() == Most)
		{
			Big.Add(Each);
		}
	}
	const FString Leader = Big.IsEmpty() ? FString() : Big[Dice.RandHelper(Big.Num())];
	for (const FString& Mover : Alive)
	{
		if (Dice.FRand() * 100.f > Shared / Alive.Num() + Every + (Mover == Leader ? Largest : 0.f))
		{
			continue;
		}
		const TArray<int32> Possible = Targets(Mover).FilterByPredicate([&](int32 Index) { const FWarRealm* Whose = Holder(Index); return !All[Index].bCapital && !(Whose && Whose->Race == Race); });
		if (Possible.IsEmpty())
		{
			continue;
		}
		// What nobody holds goes first: it draws again up to twice.
		int32 Which = Possible[Dice.RandHelper(Possible.Num())];
		for (int32 Again = 0; Again < 2 && Holder(Which); ++Again)
		{
			Which = Possible[Dice.RandHelper(Possible.Num())];
		}
		if (const TOptional<FWarTaken> Taken = Take(Mover, Which))
		{
			Made.Add(*Taken);
		}
	}
	return Made;
}

void FWarEtheria::Home()
{
	for (FWarRealm& Each : Races)
	{
		Each.Lands = {Each.Capital};
	}
}

TSharedRef<FJsonObject> FWarEtheria::Write() const
{
	const TSharedRef<FJsonObject> Made = MakeShared<FJsonObject>();
	for (const FWarRealm& Realm : Races)
	{
		TArray<TSharedPtr<FJsonValue>> Ids;
		for (const int32 Land : Realm.Lands)
		{
			Ids.Add(MakeShared<FJsonValueString>(All[Land].Id));
		}
		Made->SetArrayField(Realm.Race, Ids);
	}
	return Made;
}

bool FWarEtheria::Restore(const FJsonObject& Saved)
{
	TArray<FWarRealm> Was = Races;
	TSet<int32> Seen;
	for (FWarRealm& Realm : Was)
	{
		const TArray<TSharedPtr<FJsonValue>>* Ids = nullptr;
		if (!Saved.TryGetArrayField(Realm.Race, Ids))
		{
			return false;
		}
		Realm.Lands.Reset();
		for (const TSharedPtr<FJsonValue>& Id : *Ids)
		{
			const int32 Land = Find(Id->AsString());
			if (Land == INDEX_NONE || Seen.Contains(Land))
			{
				return false;
			}
			Seen.Add(Land);
			Realm.Lands.Add(Land);
		}
	}
	Races = MoveTemp(Was);
	return true;
}

// ---------------------------------------------------------------- What is seen

void FWarMapEye::Zoom(double Times, const FVector2D& Place)
{
	const FVector2D Under = ToMap(Place);
	Near = FMath::Clamp(Near * Times, 1.0, Most);
	Middle = Under - (Place - Room * 0.5) / Scale();
	Hold();
}

void FWarMapEye::Move(const FVector2D& By)
{
	Middle += By / Scale();
	Hold();
}

void FWarMapEye::Reveal(const FVector2D& Point)
{
	const FVector2D At = ToRoom(Point) / Room;
	if (At.GetMin() < 0.1 || At.GetMax() > 0.9)
	{
		Middle = Point;
		Hold();
	}
}

void FWarMapEye::Look(const FVector2D& Point, double InNear)
{
	Near = FMath::Clamp(InNear, 1.0, Most);
	Middle = Point;
	Hold();
}

FWarMapEye FWarMapEye::Toward(const FWarMapEye& Goal, double Part) const
{
	FWarMapEye Made = Goal;
	// Even steps of what a unit of the screen covers: only so a place that is the same in both does not wander.
	Made.Near = 1.0 / FMath::Lerp(1.0 / Near, 1.0 / Goal.Near, Part);
	Made.Middle = FMath::Lerp(Middle, Goal.Middle, Part);
	return Made;
}

void FWarMapEye::Whole()
{
	Near = 1.0;
	Hold();
}

void FWarMapEye::Hold()
{
	const FVector2D Half = Room * 0.5 / Scale();
	// A side with room to spare keeps the map in its middle.
	const auto Keep = [](double At, double Seen, double All) { return Seen * 2.0 >= All ? All * 0.5 : FMath::Clamp(At, Seen, All - Seen); };
	Middle = FVector2D(Keep(Middle.X, Half.X, Size.X), Keep(Middle.Y, Half.Y, Size.Y));
}
