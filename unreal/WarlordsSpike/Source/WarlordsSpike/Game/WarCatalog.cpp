#include "Game/WarCatalog.h"

#include "Dom/JsonObject.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

double FWarTable::At(double Key, int32 Column) const
{
	double Value = 0.0;
	for (int32 Row = 0; Row < Rows.Num(); ++Row)
	{
		if (Rows[Row].IsValidIndex(Column) && (Row == 0 || FCString::Atod(*Rows[Row][0]) <= Key))
		{
			Value = FCString::Atod(*Rows[Row][Column]);
		}
	}
	return Value;
}

double FWarTable::At(const FString& Key, int32 Column) const
{
	for (const TArray<FString>& Row : Rows)
	{
		if (Row.IsValidIndex(Column) && Row[0] == Key)
		{
			return FCString::Atod(*Row[Column]);
		}
	}
	return 0.0;
}

float WarPace(float Points)
{
	static const TArray<float> Steps = []
	{
		TArray<float> Made;
		if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("move-speed"), TEXT("step")))
		{
			for (int32 Row = 0; Row < Table->Rows.Num(); ++Row)
			{
				Made.Add(FMath::Max(float(Table->At(double(Row))), 1.f));
			}
		}
		return Made;
	}();
	if (Steps.IsEmpty())
	{
		return 0.f;
	}
	const float Held = FMath::Clamp(Points, 0.f, float(Steps.Num() - 1));
	const int32 Under = FMath::FloorToInt32(Held);
	return War::Cell * 1000.f / FMath::Lerp(Steps[Under], Steps[FMath::Min(Under + 1, Steps.Num() - 1)], Held - Under);
}

FString FWarCatalog::ContentFolder()
{
	return FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../content"));
}

const FWarCatalog& FWarCatalog::Get()
{
	static const FWarCatalog Catalog = []
	{
		FWarCatalog Made;
		Made.Load(ContentFolder());
		for (const FString& Error : Made.Errors)
		{
			UE_LOG(LogWar, Error, TEXT("%s"), *Error);
		}
		return Made;
	}();
	return Catalog;
}

void FWarCatalog::Load(const FString& Folder)
{
	const auto Each = [&](const TCHAR* Sub, TFunctionRef<void(const FString&)> Do)
	{
		TArray<FString> Files;
		IFileManager::Get().FindFiles(Files, *(Folder / Sub / TEXT("*.json")), true, false);
		if (Files.IsEmpty())
		{
			Errors.Add(FString::Printf(TEXT("%s/%s has no files"), *Folder, Sub));
		}
		Files.Sort();
		for (const FString& File : Files)
		{
			Do(Folder / Sub / File);
		}
	};
	Each(TEXT("balance/units"), [&](const FString& File) { ReadUnit(File); });
	Each(TEXT("balance/buildings"), [&](const FString& File) { ReadBuildings(File); });
	Each(TEXT("mechanics"), [&](const FString& File) { ReadMechanic(File, TEXT("warlords-mechanic")); });
	for (TPair<FName, FWarUnitType>& Known : Units)
	{
		if (Known.Value.Tags.Contains(TEXT("hero")))
		{
			WorkOutHero(Known.Value);
		}
	}
}

TSharedPtr<FJsonObject> FWarCatalog::Read(const FString& File, const TCHAR* Format)
{
	FString Text;
	TSharedPtr<FJsonObject> Json;
	if (!FFileHelper::LoadFileToString(Text, *File))
	{
		Errors.Add(File + TEXT(": cannot be read"));
		return nullptr;
	}
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json)
	{
		Errors.Add(File + TEXT(": is not valid JSON"));
		return nullptr;
	}
	FString Found;
	int32 Version = 0;
	if (!Json->TryGetStringField(TEXT("format"), Found) || Found != Format || !Json->TryGetNumberField(TEXT("version"), Version) || Version != 1)
	{
		Errors.Add(FString::Printf(TEXT("%s: expected format %s version 1"), *File, Format));
		return nullptr;
	}
	return Json;
}

void FWarCatalog::ReadSheet(const FJsonObject& From, FWarSheet& To, const FString& File)
{
	FString Text;
	if (!From.TryGetStringField(TEXT("id"), Text))
	{
		Errors.Add(File + TEXT(": has no id"));
		return;
	}
	To.Id = FName(*Text);
	From.TryGetStringField(TEXT("name"), To.Name);
	const auto Kinds = [](auto Do)
	{
		for (int32 Index = 0; Index < War::DamageTypes; ++Index) { Do(Index, War::Name(EWarDamage(Index))); }
	};
	const TSharedPtr<FJsonObject>* Part = nullptr;
	const FJsonObject* Stats = From.TryGetObjectField(TEXT("stats"), Part) ? Part->Get() : nullptr;
	if (!Stats || !Stats->TryGetNumberField(TEXT("hits"), To.Hits))
	{
		Errors.Add(FString::Printf(TEXT("%s: %s has no hits"), *File, *Text));
	}
	if (Stats)
	{
		Stats->TryGetNumberField(TEXT("combat"), To.Combat);
		Stats->TryGetNumberField(TEXT("damage"), To.Damage);
		Stats->TryGetNumberField(TEXT("range"), To.Range);
	}
	FString Damage;
	if (From.TryGetStringField(TEXT("damageType"), Damage) || (Stats && Stats->TryGetStringField(TEXT("damageType"), Damage)))
	{
		Kinds([&](int32 Index, const TCHAR* Name) { if (Damage == Name) { To.DamageType = EWarDamage(Index); } });
	}
	if (From.TryGetObjectField(TEXT("armor"), Part) || (Stats && Stats->TryGetObjectField(TEXT("armor"), Part)))
	{
		Kinds([&](int32 Index, const TCHAR* Name) { (*Part)->TryGetNumberField(Name, To.Armor[Index]); });
	}
	if (From.TryGetObjectField(TEXT("cost"), Part))
	{
		for (int32 Index = 0; Index < War::Resources; ++Index)
		{
			(*Part)->TryGetNumberField(War::Name(EWarResource(Index)), To.Cost[EWarResource(Index)]);
		}
	}
}

void FWarCatalog::ReadUnit(const FString& File)
{
	const TSharedPtr<FJsonObject> Json = Read(File, TEXT("warlords-balance-unit"));
	if (!Json)
	{
		return;
	}
	FWarUnitType Type;
	Type.Raw = Json;
	ReadSheet(*Json, Type, File);
	Type.Race = FName(*Json->GetStringField(TEXT("race")));
	TArray<FString> Tags;
	Json->TryGetStringArrayField(TEXT("tags"), Tags);
	for (const FString& Tag : Tags)
	{
		Type.Tags.Add(FName(*Tag));
	}
	const TSharedPtr<FJsonObject>* Stats = nullptr;
	if (Json->TryGetObjectField(TEXT("stats"), Stats))
	{
		(*Stats)->TryGetNumberField(TEXT("speed"), Type.Speed);
		(*Stats)->TryGetNumberField(TEXT("armyPoints"), Type.ArmyPoints);
		(*Stats)->TryGetNumberField(TEXT("setupPoints"), Type.SetupPoints);
		(*Stats)->TryGetNumberField(TEXT("buildTime"), Type.BuildSeconds);
		FString View;
		(*Stats)->TryGetStringField(TEXT("view"), View);
		Type.View = FName(*View);
	}
	if (Type.Tags.Contains(TEXT("hero")))
	{
		const TSharedPtr<FJsonObject>* Made = nullptr;
		Json->TryGetObjectField(TEXT("attributes"), Made);
		for (int32 Index = 0; Index < War::Attributes; ++Index)
		{
			const TCHAR* Name = War::Name(EWarAttribute(Index));
			if (!Made || !(*Made)->TryGetNumberField(Name, Type.Attributes[Index]))
			{
				Errors.Add(FString::Printf(TEXT("%s: a hero without the attribute %s"), *File, Name));
			}
		}
	}
	Units.Add(Type.Id, MoveTemp(Type));
}

void FWarCatalog::ReadBuildings(const FString& File)
{
	const TSharedPtr<FJsonObject> Json = Read(File, TEXT("warlords-buildings"));
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (!Json || !Json->TryGetArrayField(TEXT("buildings"), List))
	{
		return;
	}
	for (const TSharedPtr<FJsonValue>& Value : *List)
	{
		const TSharedPtr<FJsonObject> Each = Value->AsObject();
		FWarBuildingType Type;
		Type.Raw = Each;
		ReadSheet(*Each, Type, File);
		Type.Race = FName(*Json->GetStringField(TEXT("race")));
		Each->TryGetNumberField(TEXT("baseLevel"), Type.BaseLevel);
		Each->TryGetNumberField(TEXT("buildSeconds"), Type.BuildSeconds);
		TArray<FString> Requires;
		Each->TryGetStringArrayField(TEXT("requires"), Requires);
		for (const FString& Id : Requires)
		{
			Type.Requires.Add(FName(*Id));
		}
		const TSharedPtr<FJsonObject>* Size = nullptr;
		if (!Each->TryGetObjectField(TEXT("footprint"), Size) || !(*Size)->TryGetNumberField(TEXT("width"), Type.Footprint.X) || !(*Size)->TryGetNumberField(TEXT("depth"), Type.Footprint.Y))
		{
			Errors.Add(FString::Printf(TEXT("%s: %s has no footprint"), *File, *Type.Id.ToString()));
		}
		Buildings.Add(Type.Id, MoveTemp(Type));
	}
}

void FWarCatalog::ReadMechanic(const FString& File, const TCHAR* Format)
{
	const TSharedPtr<FJsonObject> Json = Read(File, Format);
	if (!Json)
	{
		return;
	}
	const FName Id(*Json->GetStringField(TEXT("id")));
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (Json->TryGetArrayField(TEXT("parameters"), List))
	{
		for (const TSharedPtr<FJsonValue>& Value : *List)
		{
			const TSharedPtr<FJsonObject> Each = Value->AsObject();
			const TSharedPtr<FJsonValue> Default = Each->TryGetField(TEXT("default"));
			if (Default && (Default->Type == EJson::Number || Default->Type == EJson::Boolean))
			{
				Numbers.FindOrAdd(Id).Add(Each->GetStringField(TEXT("id")), Default->Type == EJson::Number ? Default->AsNumber() : double(Default->AsBool()));
			}
		}
	}
	if (Json->TryGetArrayField(TEXT("tables"), List))
	{
		for (const TSharedPtr<FJsonValue>& Value : *List)
		{
			const TSharedPtr<FJsonObject> Each = Value->AsObject();
			FWarTable& Table = Tables.FindOrAdd(Id).Add(Each->GetStringField(TEXT("id")));
			Each->TryGetStringArrayField(TEXT("columns"), Table.Columns);
			for (const TSharedPtr<FJsonValue>& Row : Each->GetArrayField(TEXT("rows")))
			{
				TArray<FString>& Cells = Table.Rows.AddDefaulted_GetRef();
				for (const TSharedPtr<FJsonValue>& Cell : Row->AsArray())
				{
					Cells.Add(Cell->Type == EJson::Number ? FString::SanitizeFloat(Cell->AsNumber(), 0) : Cell->AsString());
				}
			}
		}
	}
}

double FWarCatalog::Number(FName Mechanic, const FString& Parameter) const
{
	const TMap<FString, double>* Found = Numbers.Find(Mechanic);
	const double* Value = Found ? Found->Find(Parameter) : nullptr;
	if (!Value)
	{
		UE_LOG(LogWar, Error, TEXT("content/mechanics/%s.json has no number %s"), *Mechanic.ToString(), *Parameter);
		return 0.0;
	}
	return *Value;
}

void FWarCatalog::WorkOutHero(FWarUnitType& Hero, TConstArrayView<int32> Extra) const
{
	const FName File(TEXT("hero-skills"));
	const FWarTable* Parts = Table(File, TEXT("skills"));
	const FWarTable* PerPoint = Table(File, TEXT("hits"));
	if (!Parts || !PerPoint)
	{
		UE_LOG(LogWar, Error, TEXT("content/mechanics/hero-skills.json has no table skills or hits"));
		return;
	}
	const int32 Most = Number(File, TEXT("most"));
	for (int32 Skill = 0; Skill < War::Skills; ++Skill)
	{
		double Points = Extra.IsValidIndex(Skill) ? Extra[Skill] : 0.0;
		for (int32 Index = 0; Index < War::Attributes; ++Index)
		{
			Points += Hero.Attributes[Index] * Parts->At(FString(War::Name(EWarSkill(Skill))), Index + 1);
		}
		Hero.Skills[Skill] = FMath::Min(FMath::FloorToInt32(Points), Most);
	}
	Hero.Hits = Number(File, TEXT("base-hits"));
	for (int32 Point = 0; Point < Hero.Skill(EWarSkill::Health); ++Point)
	{
		Hero.Hits += PerPoint->At(double(Point));
	}
	Hero.Combat = Hero.Skill(EWarSkill::Combat);
	Hero.Damage = Number(File, TEXT("base-damage")) + Hero.Attributes[int32(EWarAttribute::Str)] + Hero.Combat;
	Hero.Speed = Hero.Skill(EWarSkill::Speed);
}

const FWarTable* FWarCatalog::Table(FName Mechanic, const FString& Id) const
{
	const TMap<FString, FWarTable>* Found = Tables.Find(Mechanic);
	return Found ? Found->Find(Id) : nullptr;
}
