#include "Game/Battle/WarBench.h"

#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "Game/Battle/WarBigBattle.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarExperience.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarFormation.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarStandIn.h"
#include "Game/WarUnit.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "NavigationSystem.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace
{
	const TCHAR* Section = TEXT("Warlords");
	const TCHAR* ArmyKeys[] = {TEXT("BenchArmy1"), TEXT("BenchArmy2")};
	const TCHAR* ApartKey = TEXT("BenchApart");
	const TCHAR* ArmiesFormat = TEXT("warlords-bench-armies");
	constexpr int32 NameMost = 40;
	const TCHAR* KnownKey = TEXT("known"); // where a unit has its name: what follows is a research
	const FName FirstRaces[] = {TEXT("dwarves"), TEXT("orcs")};
	constexpr int32 Distances[] = {20, 40, 60, 80};
	constexpr int32 FirstCount = 10;
	constexpr float Spacing = 130.f;       // cm, as UWarMatch::Order spreads a group
	constexpr double ChangeWaits = 0.4;    // seconds of play from the last change of an army to its place on the map
	constexpr double LookEvery = 2.0;      // seconds between two looks at who of an attack stands about
	constexpr int32 MostProbes = 60;       // places looked at to judge whether an army has room
	constexpr int32 MostTries = 160;       // places tried for the middle
	constexpr float TryStep = 800.f;       // cm between them
	constexpr float Detour = 1.2f;         // a way may be so much longer than the straight one

	/** To the right of the screen, as the camera first looks: side 1 stands at the left and faces this way. */
	const FVector Right = FVector(-1.f, -1.f, 0.f).GetSafeNormal();

	/** What else a side must know first. */
	TArray<FName> Before(FName Race, FName Research)
	{
		TArray<FName> Found;
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			const FWarOffer* Offer = Each.Value.Race == Race ? FWarBuildingPlan::Of(Each.Key).Research(Research) : nullptr;
			if (Offer)
			{
				Found = Offer->Requires.FilterByPredicate([](FName Need) { return !FWarCatalog::Get().Building(Need); });
			}
		}
		return Found;
	}
}

// ---------------------------------------------------------------- Races and armies

TArray<FName> WarBench::Races()
{
	TArray<FName> Found;
	if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("starting-towers"), TEXT("first-units")))
	{
		for (const TArray<FString>& Row : Table->Rows)
		{
			Found.Add(FName(*Row[0]));
		}
	}
	return Found;
}

FString WarBench::RaceName(FName Race)
{
	FString Name = Race.ToString().Replace(TEXT("-"), TEXT(" "));
	for (int32 Index = 0; Index < Name.Len(); ++Index)
	{
		if (Index == 0 || Name[Index - 1] == ' ')
		{
			Name[Index] = FChar::ToUpper(Name[Index]);
		}
	}
	return Name;
}

TArray<FName> WarBench::Units(FName Race)
{
	TArray<FName> Found;
	if (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("starting-towers"), TEXT("first-units")))
	{
		for (const TArray<FString>& Row : Table->Rows)
		{
			if (FName(*Row[0]) == Race)
			{
				Found.Append({FName(*Row[1]), FName(*Row[2])});
			}
		}
	}
	for (const TPair<FName, FWarUnitType>& Each : FWarCatalog::Get().Units)
	{
		TArray<FString> Shared;
		Each.Value.Raw->TryGetStringArrayField(TEXT("races"), Shared);
		if (Each.Value.Race == Race || Shared.Contains(Race.ToString()))
		{
			Found.AddUnique(Each.Key);
		}
	}
	Found.Sort(FNameLexicalLess());
	return Found;
}

TArray<FName> WarBench::Researches(FName Race)
{
	TArray<FName> Found;
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		if (Each.Value.Race == Race)
		{
			for (const FWarOffer& Offer : FWarBuildingPlan::Of(Each.Key).Researches)
			{
				Found.AddUnique(Offer.Id);
			}
		}
	}
	return Found;
}

int32 FWarArmy::Count(FName Type) const
{
	const TPair<FName, int32>* Found = Troops.FindByPredicate([&](const TPair<FName, int32>& Each) { return Each.Key == Type; });
	return Found ? Found->Value : 0;
}

int32 FWarArmy::Size() const
{
	int32 All = 0;
	for (const TPair<FName, int32>& Each : Troops)
	{
		All += Each.Value;
	}
	return All;
}

FString FWarArmy::Text() const
{
	FString Made = Race.ToString();
	for (const TPair<FName, int32>& Each : Troops)
	{
		Made += FString::Printf(TEXT("_%s.%d"), *Each.Key.ToString(), Each.Value);
	}
	for (const FName Each : Known)
	{
		Made += FString::Printf(TEXT("_%s.%s"), KnownKey, *Each.ToString());
	}
	return Made;
}

bool FWarArmy::Read(const FString& Text, FWarArmy& Out)
{
	TArray<FString> Parts;
	Text.ParseIntoArray(Parts, TEXT("_"));
	if (Parts.IsEmpty() || !WarBench::Races().Contains(FName(*Parts[0])))
	{
		return false;
	}
	Out = FWarArmy();
	Out.Race = FName(*Parts[0]);
	const TArray<FName> Lore = WarBench::Researches(Out.Race);
	for (int32 Index = 1; Index < Parts.Num(); ++Index)
	{
		FString Type, Number;
		const bool bSplit = Parts[Index].Split(TEXT("."), &Type, &Number);
		if (Type == KnownKey && Lore.Contains(FName(*Number)))
		{
			Out.Known.AddUnique(FName(*Number));
			continue;
		}
		const int32 Count = bSplit ? FMath::Min(FCString::Atoi(*Number), UWarBench::MostUnits - Out.Size()) : 0;
		if (Count > 0 && FWarCatalog::Get().Unit(FName(*Type)) && !Out.Count(FName(*Type)))
		{
			Out.Troops.Emplace(FName(*Type), Count);
		}
		else
		{
			UE_LOG(LogWar, Warning, TEXT("The bench leaves out '%s'"), *Parts[Index]);
		}
	}
	// In one order, so that the same army is always the same text.
	Out.Known = Lore.FilterByPredicate([&](FName Each) { return Out.Known.Contains(Each); });
	return true;
}

// ---------------------------------------------------------------- The bench

bool UWarBench::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarBench::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	SavedFile = FPaths::ProjectSavedDir() / TEXT("BenchArmies.json");
	Match = Collection.InitializeDependency<UWarMatch>();
	Match->On(EWarPhase::Orders).AddWeakLambda(this, [this](float) { Step(); });
	Match->OnGiven.AddWeakLambda(this, [this](int32, const TArray<UWarUnit*>&, const FWarOrder&) { bSent = true; });
	Match->OnHurt.AddWeakLambda(this, [this](UWarBody&, float, UWarBody*) { bSent = true; });
}

bool UWarBench::Wanted(const FString& Options)
{
	return UGameplayStatics::GetIntOption(Options, TEXT("Bench"), 0) > 0;
}

void UWarBench::Open(const FString& Options, bool bRemember)
{
	bOn = true;
	bKeeps = bRemember;
	bSavedBroken = FPaths::FileExists(SavedFile) && !ReadSaved();
	if (bKeeps)
	{
		int32 Last = 0;
		if (GConfig->GetInt(Section, ApartKey, Last, GGameUserSettingsIni) && MakeArrayView(Distances).Contains(Last))
		{
			Metres = Last;
		}
	}
	for (int32 Number = 1; Number <= 2; ++Number)
	{
		AWarSide* Side = Match->AddSide(Number);
		Side->bTest = true;
		Side->Cheats = (1 << int32(EWarCheat::Count)) - 1;
		FWarArmy Wanted;
		FString Last;
		const FString Named = UGameplayStatics::ParseOption(Options, FString::Printf(TEXT("Army%d"), Number));
		const bool bNamed = FWarArmy::Read(Named, Wanted);
		UE_CLOG(!Named.IsEmpty() && !bNamed, LogWar, Error, TEXT("The bench cannot read ?Army%d=%s"), Number, *Named);
		const bool bKept = !bNamed && bKeeps && GConfig->GetString(Section, ArmyKeys[Number - 1], Last, GGameUserSettingsIni) && FWarArmy::Read(Last, Wanted);
		if (const int64 Shape = StaticEnum<EWarFormation>()->GetValueByNameString(UGameplayStatics::ParseOption(Options, FString::Printf(TEXT("Shape%d"), Number))); Shape != INDEX_NONE)
		{
			Shapes[Number - 1] = EWarFormation(Shape);
		}
		SetRace(Number, bNamed || bKept ? Wanted.Race : FirstRaces[Number - 1]);
		if (bNamed || bKept)
		{
			Armies[Number - 1] = Wanted;
		}
	}
	Place();
}

void UWarBench::SetRace(int32 Side, FName Race)
{
	FWarArmy& Army = Armies[Side - 1];
	Army = FWarArmy();
	Army.Race = Race;
	Names[Side - 1].Reset();
	Match->Side(Side)->Race = Race;
	Lores[Side - 1] = WarBench::Researches(Race);
	Teach(Side);
	TArray<FName>& Roster = Rosters[Side - 1];
	Roster = WarBench::Units(Race);
	for (const FName Each : Roster)
	{
		if (WarStandIn::HasModel(Each))
		{
			Modelled.Add(Each);
		}
	}
	Roster.StableSort([this](const FName& A, const FName& B) { return HasModel(A) && !HasModel(B); });
	// The cheapest who fights by hand; one with a model before one without.
	const FWarUnitType* Soldier = nullptr;
	for (const FName Id : Roster)
	{
		const FWarUnitType& Type = *FWarCatalog::Get().Unit(Id);
		if (WarFormation::RankOf(Type) == WarFormation::ERank::Front && !Type.Tags.Contains(TEXT("hero"))
			&& (!Soldier || (HasModel(Id) == HasModel(Soldier->Id) && Type.ArmyPoints < Soldier->ArmyPoints)))
		{
			Soldier = &Type;
		}
	}
	if (Soldier)
	{
		Army.Troops.Emplace(Soldier->Id, FirstCount);
	}
	Touch();
}

void UWarBench::Change(int32 Side, FName Type, int32 By)
{
	if (!FWarCatalog::Get().Unit(Type))
	{
		return;
	}
	FWarArmy& Army = Armies[Side - 1];
	const int32 Had = Army.Count(Type);
	const int32 Now = FMath::Clamp(Had + By, 0, Had + MostUnits - Army.Size());
	if (Now == Had)
	{
		Told = By > 0 ? FString::Printf(TEXT("An army has %d units at most"), MostUnits) : FString();
		return;
	}
	const int32 At = Army.Troops.IndexOfByPredicate([&](const TPair<FName, int32>& Each) { return Each.Key == Type; });
	if (At == INDEX_NONE)
	{
		Army.Troops.Emplace(Type, Now);
	}
	else if (Now == 0)
	{
		Army.Troops.RemoveAt(At);
	}
	else
	{
		Army.Troops[At].Value = Now;
	}
	Touch();
}

void UWarBench::Empty(int32 Side)
{
	Armies[Side - 1].Troops.Reset();
	Names[Side - 1].Reset();
	Touch();
}

void UWarBench::Learn(int32 Side, FName Research, bool bKnown)
{
	if (!Lore(Side).Contains(Research))
	{
		return;
	}
	FWarArmy& Army = Armies[Side - 1];
	TSet<FName> Has(Army.Known);
	bKnown ? (void)Has.Add(Research) : (void)Has.Remove(Research);
	for (bool bMore = true; bMore;)
	{
		bMore = false;
		for (const FName Each : Lore(Side))
		{
			for (const FName Need : Has.Contains(Each) ? Before(Army.Race, Each) : TArray<FName>())
			{
				if (!Has.Contains(Need))
				{
					bKnown ? (void)Has.Add(Need) : (void)Has.Remove(Each);
					bMore = true;
				}
			}
		}
	}
	Army.Known = Lore(Side).FilterByPredicate([&](FName Each) { return Has.Contains(Each); });
	Taught(Side);
}

void UWarBench::LearnAll(int32 Side, bool bKnown)
{
	Armies[Side - 1].Known = bKnown ? Lore(Side) : TArray<FName>();
	Taught(Side);
}

void UWarBench::Teach(int32 Side)
{
	GetWorld()->GetSubsystem<UWarBuildings>()->SetKnown(*Match->Side(Side), Army(Side).Known);
}

void UWarBench::Taught(int32 Side)
{
	Teach(Side);
	if (!bSent)
	{
		Touch(); // some researches count for new units only
		return;
	}
	Told.Reset();
	Keep();
}

void UWarBench::Clear()
{
	Empty(1);
	Empty(2);
	Place();
}

// ---------------------------------------------------------------- Saved armies

bool UWarBench::ReadSaved()
{
	Kept.Reset();
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
	FString Format;
	if (!FFileHelper::LoadFileToString(Text, *SavedFile) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json
		|| !Json->TryGetStringField(TEXT("format"), Format) || Format != ArmiesFormat || !Json->TryGetArrayField(TEXT("armies"), Rows))
	{
		UE_LOG(LogWar, Error, TEXT("The saved armies in %s cannot be read"), *SavedFile);
		return false;
	}
	for (const TSharedPtr<FJsonValue>& Row : *Rows)
	{
		const TSharedPtr<FJsonObject>* From = nullptr;
		FWarSavedArmy Each;
		if (Row->TryGetObject(From) && (*From)->TryGetStringField(TEXT("name"), Each.Name) && (*From)->TryGetStringField(TEXT("army"), Each.Text))
		{
			Kept.Add(Each);
		}
	}
	return true;
}

bool UWarBench::WriteSaved() const
{
	TArray<TSharedPtr<FJsonValue>> Rows;
	for (const FWarSavedArmy& Each : Kept)
	{
		const TSharedRef<FJsonObject> Row = MakeShared<FJsonObject>();
		Row->SetStringField(TEXT("name"), Each.Name);
		Row->SetStringField(TEXT("army"), Each.Text);
		Rows.Add(MakeShared<FJsonValueObject>(Row));
	}
	const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
	Out->SetStringField(TEXT("format"), ArmiesFormat);
	Out->SetNumberField(TEXT("version"), 1);
	Out->SetArrayField(TEXT("armies"), Rows);
	FString Text;
	return FJsonSerializer::Serialize(Out, TJsonWriterFactory<>::Create(&Text)) && FFileHelper::SaveStringToFile(Text, *SavedFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}

int32 UWarBench::FindSaved(const FString& Name) const
{
	return Name.IsEmpty() ? INDEX_NONE : Kept.IndexOfByPredicate([&](const FWarSavedArmy& Each) { return Each.Name == Name; });
}

FString UWarBench::NameFor(const FWarArmy& Army) const
{
	constexpr int32 Named = 3;
	TArray<FString> Parts;
	for (int32 Index = 0; Index < FMath::Min(Army.Troops.Num(), Named); ++Index)
	{
		Parts.Add(FString::Printf(TEXT("%d %s"), Army.Troops[Index].Value, *FWarCatalog::Get().Unit(Army.Troops[Index].Key)->Name));
	}
	FString Made = WarBench::RaceName(Army.Race) + TEXT(": ") + FString::Join(Parts, TEXT(", "));
	if (Army.Troops.Num() > Named)
	{
		Made += FString::Printf(TEXT(" and %d more"), Army.Troops.Num() - Named);
	}
	if (!Army.Known.IsEmpty())
	{
		Made += FString::Printf(TEXT(", %d researches"), Army.Known.Num());
	}
	// Another army may have this name already; only a name written by hand takes the place of one.
	FString Free = Made;
	for (int32 Number = 2, At = FindSaved(Free); At != INDEX_NONE && Kept[At].Text != Army.Text(); At = FindSaved(Free))
	{
		Free = FString::Printf(TEXT("%s (%d)"), *Made, Number++);
	}
	return Free;
}

bool UWarBench::DiffersFromSaved(int32 Side) const
{
	const int32 At = FindSaved(SavedAs(Side));
	return At != INDEX_NONE && Kept[At].Text != Army(Side).Text();
}

bool UWarBench::Save(int32 Side, const FString& Wanted)
{
	if (!Army(Side).Size())
	{
		Told = TEXT("There is no unit to save");
		return false;
	}
	if (bSavedBroken)
	{
		Told = TEXT("Your saved armies cannot be read, so nothing was written over them");
		return false;
	}
	FString Name = Wanted.TrimStartAndEnd().Left(NameMost);
	Name = Name.IsEmpty() ? NameFor(Army(Side)) : Name;
	const TArray<FWarSavedArmy> Before = Kept;
	const int32 At = FindSaved(Name);
	(At == INDEX_NONE ? Kept.AddDefaulted_GetRef() : Kept[At]) = {Name, Army(Side).Text()};
	if (!WriteSaved())
	{
		Kept = Before;
		Told = TEXT("It could not be saved");
		return false;
	}
	Names[Side - 1] = Name;
	Told = TEXT("Saved: ") + Name;
	return true;
}

bool UWarBench::Take(int32 Side, const FString& Name)
{
	const int32 At = FindSaved(Name);
	FWarArmy Wanted;
	if (At == INDEX_NONE || !FWarArmy::Read(Kept[At].Text, Wanted))
	{
		Told = At == INDEX_NONE ? TEXT("There is no such saved army") : TEXT("This army cannot be read");
		return false;
	}
	SetRace(Side, Wanted.Race);
	Armies[Side - 1] = Wanted;
	Names[Side - 1] = Kept[At].Name;
	Place();
	return true;
}

bool UWarBench::TakeNext(int32 Side)
{
	if (Kept.IsEmpty())
	{
		Told = TEXT("No army is saved yet");
		return false;
	}
	return Take(Side, FString(Kept[(FindSaved(SavedAs(Side)) + 1) % Kept.Num()].Name));
}

bool UWarBench::Forget(int32 Side)
{
	const int32 At = FindSaved(SavedAs(Side));
	if (At == INDEX_NONE || bSavedBroken)
	{
		return false;
	}
	const FWarSavedArmy Was = Kept[At];
	Kept.RemoveAt(At);
	if (!WriteSaved())
	{
		Kept.Insert(Was, At);
		Told = TEXT("It could not be deleted");
		return false;
	}
	for (FString& Each : Names)
	{
		if (Each == Was.Name)
		{
			Each.Reset();
		}
	}
	Told = TEXT("Deleted: ") + Was.Name;
	return true;
}

void UWarBench::NextApart()
{
	Metres = Distances[(MakeArrayView(Distances).IndexOfByKey(Metres) + 1) % UE_ARRAY_COUNT(Distances)];
	Touch();
}

void UWarBench::Touch()
{
	bChanged = true;
	PlaceAfter = Match->Seconds() + ChangeWaits;
	Told.Reset();
}

void UWarBench::Keep() const
{
	if (bKeeps)
	{
		for (int32 Index = 0; Index < 2; ++Index)
		{
			GConfig->SetString(Section, ArmyKeys[Index], *Armies[Index].Text(), GGameUserSettingsIni);
		}
		GConfig->SetInt(Section, ApartKey, Metres, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
}

void UWarBench::Step()
{
	if (!bOn)
	{
		return;
	}
	if (bChanged && !bSent && Match->Seconds() >= PlaceAfter)
	{
		Place();
	}
	if (Match->Seconds() >= LookAfter)
	{
		LookAfter = Match->Seconds() + LookEvery;
		for (int32 Side = 1; Side <= 2; ++Side)
		{
			if (IsAttacking(Side))
			{
				WarBigBattle::SendIdle(*Match, Side);
			}
		}
	}
}

// ---------------------------------------------------------------- Where they stand

TArray<UWarBench::FStand> UWarBench::Stands(const FVector& Around) const
{
	TArray<FStand> All;
	for (int32 Side = 1; Side <= 2; ++Side)
	{
		TArray<FName> Types;
		TArray<WarFormation::FMember> Members;
		for (const TPair<FName, int32>& Troop : Army(Side).Troops)
		{
			const FWarUnitType& Type = *FWarCatalog::Get().Unit(Troop.Key);
			const float Radius = WarStandIn::UnitClass(Troop.Key)->GetDefaultObject<AActor>()->GetSimpleCollisionRadius();
			for (int32 Index = 0; Index < Troop.Value; ++Index)
			{
				Types.Add(Troop.Key);
				Members.Add({FVector::ZeroVector, WarFormation::RankOf(Type), Type.Combat, Radius});
			}
		}
		const FVector Ahead = Side == 1 ? Right : -Right;
		const TArray<FVector> Places = WarFormation::Shape(Shapes[Side - 1], Members, Ahead, FVector::ZeroVector, Spacing);
		double Front = 0.0; // how far the first row stands before the middle of the block
		for (int32 Index = 0; Index < Places.Num(); ++Index)
		{
			Front = FMath::Max(Front, (Places[Index] | Ahead) + Members[Index].Radius);
		}
		for (int32 Index = 0; Index < Places.Num(); ++Index)
		{
			All.Add({Types[Index], Side, Around - Ahead * (Metres * 50.0 + Front) + Places[Index]});
		}
	}
	return All;
}

bool UWarBench::ToGround(FVector& At) const
{
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	if (!Nav || !Nav->GetDefaultNavDataInstance())
	{
		return true; // an open field of a test
	}
	FNavLocation Free;
	if (!Nav->ProjectPointToNavigation(At, Free, FVector(100.f, 100.f, 20000.f)))
	{
		return false;
	}
	At = Free.Location;
	return true;
}

float UWarBench::Room(const FVector& Around) const
{
	const TArray<FStand> All = Stands(Around);
	if (All.IsEmpty())
	{
		return 1.f;
	}
	const int32 Every = FMath::DivideAndRoundUp(All.Num(), MostProbes);
	const float Bounds = GetDefault<AWarCameraPawn>()->Bounds;
	int32 Asked = 0, Free = 0;
	FVector Ends[2] = {Around, Around};
	for (int32 Index = 0; Index < All.Num(); Index += Every)
	{
		FVector At = All[Index].At;
		++Asked;
		if (FMath::Max(FMath::Abs(At.X), FMath::Abs(At.Y)) < Bounds && ToGround(At))
		{
			++Free;
			Ends[All[Index].Side - 1] = At;
		}
	}
	const float Share = float(Free) / Asked;
	double Long = 0.0;
	const double Straight = FVector::Dist2D(Ends[0], Ends[1]);
	const bool bWay = Straight < 1.0 || UNavigationSystemV1::GetPathLength(GetWorld(), Ends[0], Ends[1], Long) != ENavigationQueryResult::Success || Long <= Straight * Detour;
	return bWay ? Share : Share * 0.5f;
}

FVector UWarBench::FindRoom() const
{
	FVector Best = FVector::ZeroVector;
	float Most = -1.f;
	for (int32 Try = 0; Try < MostTries && Most < 1.f; ++Try)
	{
		const float Turn = Try * 2.399963f; // the golden angle: an even spiral
		const FVector At = FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * TryStep * FMath::Sqrt(float(Try));
		if (const float Share = Room(At); Share > Most)
		{
			Most = Share;
			Best = At;
		}
	}
	return Best;
}

int32 UWarBench::PlaceAt(const FVector& NewMiddle)
{
	Centre = NewMiddle;
	bChosen = true;
	return Place();
}

int32 UWarBench::Place()
{
	for (int32 Side = 1; Side <= 2; ++Side)
	{
		if (const TArray<UWarUnit*> Units = Alive(Side); !Units.IsEmpty())
		{
			Shapes[Side - 1] = UWarMatch::FormationOf(Units);
		}
	}
	const TArray<TObjectPtr<UWarBody>> Before = Match->Bodies(); // the units leave the list as they vanish
	for (UWarBody* Body : Before)
	{
		if (IsValid(Body) && Body->IsA<UWarUnit>() && (Body->GetSide() == 1 || Body->GetSide() == 2))
		{
			Body->GetOwner()->Destroy();
		}
	}
	if (!bChosen && Room(Centre) < 1.f)
	{
		Centre = FindRoom();
	}
	const UWarExperience& School = *GetWorld()->GetSubsystem<UWarExperience>();
	int32 Begins[2] = {0, 0}; // experience
	for (int32 Side = 1; Side <= 2; ++Side)
	{
		Teach(Side);
		Begins[Side - 1] = School.Start(Side);
	}
	int32 Stand[2] = {0, 0};
	int32 Missing = 0;
	FVector Sum[2] = {FVector::ZeroVector, FVector::ZeroVector};
	for (const FStand& Each : Stands(Centre))
	{
		FVector At = Each.At;
		const FVector Ahead = Each.Side == 1 ? Right : -Right;
		if (UWarUnit* Made = ToGround(At) ? Match->SpawnUnit(Each.Type, Each.Side, At, Ahead.Rotation().Yaw) : nullptr)
		{
			Made->Formation = Shapes[Each.Side - 1];
			School.Give(*Made, Begins[Each.Side - 1]);
			++Stand[Each.Side - 1];
			Sum[Each.Side - 1] += At;
		}
		else
		{
			++Missing;
		}
	}
	for (int32 Index = 0; Index < 2; ++Index)
	{
		Homes[Index] = Stand[Index] ? Sum[Index] / Stand[Index] : Centre + Right * (Index == 0 ? -50.0 : 50.0) * Metres;
		Match->Side(Index + 1)->StartPoint = Homes[Index];
		bAttacking[Index] = false;
	}
	Centre.Z = (Homes[0].Z + Homes[1].Z) * 0.5; // the camera looks at the ground they stand on
	bChanged = bSent = false;
	Told = Missing ? FString::Printf(TEXT("%d found no room here"), Missing) : FString();
	UE_LOG(LogWar, Display, TEXT("Bench: %d of %s against %d of %s, %d m apart around %s, %d without room"), Stand[0], *Army(1).Text(), Stand[1], *Army(2).Text(), Metres, *Centre.ToCompactString(), Missing);
	Keep();
	return Stand[0] + Stand[1];
}

// ---------------------------------------------------------------- Orders

TArray<UWarUnit*> UWarBench::Alive(int32 Side) const
{
	TArray<UWarUnit*> Found;
	for (UWarBody* Body : Match->Bodies())
	{
		if (UWarUnit* Unit = Cast<UWarUnit>(Body); IsValid(Unit) && Unit->IsAlive() && Unit->GetSide() == Side)
		{
			Found.Add(Unit);
		}
	}
	return Found;
}

void UWarBench::Order(int32 Side, EWarBenchOrder What)
{
	if (!bOn)
	{
		return;
	}
	if (Side == 0)
	{
		Order(1, What);
		Order(2, What);
		return;
	}
	const TArray<UWarUnit*> Units = Alive(Side);
	const TArray<UWarUnit*> Enemies = Alive(3 - Side);
	bAttacking[Side - 1] = What == EWarBenchOrder::Attack && !Enemies.IsEmpty();
	Told.Reset();
	if (What == EWarBenchOrder::Stop)
	{
		FWarCommand Halt;
		Halt.Verb = TEXT("stop");
		Halt.Units.Append(Units);
		Match->Command(Side, Halt);
		return;
	}
	if (What == EWarBenchOrder::Attack && Enemies.IsEmpty())
	{
		Told = TEXT("No enemy is left to attack");
		return;
	}
	FWarOrder Go;
	Go.Kind = What == EWarBenchOrder::Attack ? EWarOrder::AttackMove : EWarOrder::Move;
	Go.Place = Homes[Side - 1];
	if (What == EWarBenchOrder::Attack)
	{
		FVector Sum = FVector::ZeroVector;
		for (const UWarUnit* Enemy : Enemies)
		{
			Sum += Enemy->Place();
		}
		Go.Place = Sum / Enemies.Num();
	}
	Match->Order(Side, Units, Go, false); // as a player sends a group: in formation, at the speed of the slowest
}
