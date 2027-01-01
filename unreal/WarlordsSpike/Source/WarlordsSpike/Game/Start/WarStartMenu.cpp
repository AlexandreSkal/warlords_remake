#include "Game/Start/WarStartMenu.h"

#include "Dom/JsonObject.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Start/WarSetup.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace
{
	const TCHAR* LayoutFormat = TEXT("warlords-test-layouts");
	const TCHAR* StartSetting = TEXT("StartLayout");
	const FName Asks(TEXT("ask"));
	const FName Nobody(TEXT("none"));
	constexpr int32 UnitsOfEach = 5;
	constexpr int32 NameMost = 40;

	struct FCheatNames { const TCHAR* Option; const TCHAR* Key; const TCHAR* Words; };
	const FCheatNames CheatNames[] = {
		{TEXT("Free"), TEXT("free"), TEXT("Everything is free")},
		{TEXT("Instant"), TEXT("instant"), TEXT("Built and trained at once")},
		{TEXT("Unlocked"), TEXT("unlocked"), TEXT("Everything unlocked")},
		{TEXT("NoLimit"), TEXT("noLimit"), TEXT("No army limit")}};
	static_assert(UE_ARRAY_COUNT(CheatNames) == int32(EWarCheat::Count));

	bool IsOn(const FString& Options, const TCHAR* Key) { return UGameplayStatics::GetIntOption(Options, Key, 0) > 0; }
}

const TCHAR* War::Name(EWarCheat Cheat) { return CheatNames[int32(Cheat)].Option; }
const TCHAR* War::Words(EWarCheat Cheat) { return CheatNames[int32(Cheat)].Words; }

FString FWarLayout::Options() const
{
	TArray<FString> Parts = {TEXT("Layout=1")};
	if (IsTest())
	{
		Parts.Append({TEXT("Test=1"), TEXT("Hero=none")});
	}
	if (bBench)
	{
		Parts.Add(TEXT("Bench=1")); // the rest is chosen there
		return FString::Join(Parts, TEXT("?"));
	}
	for (int32 Index = 0; Index < int32(EWarCheat::Count); ++Index)
	{
		if (Has(EWarCheat(Index)))
		{
			Parts.Add(FString(War::Name(EWarCheat(Index))) + TEXT("=1"));
		}
	}
	if (!Race.IsNone())
	{
		Parts.Add(TEXT("Race=") + Race.ToString());
	}
	if (!Body.IsEmpty())
	{
		Parts.Add(TEXT("Body=") + Body);
	}
	if (Units > 0)
	{
		Parts.Add(FString::Printf(TEXT("Units=%d"), Units));
	}
	if (Battle > 0)
	{
		Parts.Add(FString::Printf(TEXT("Battle=%d?Armies=%d"), Battle, Armies));
	}
	else if (Opponent == Nobody)
	{
		Parts.Add(TEXT("Computers=3")); // side 2 is there, but nobody plays it
	}
	else if (Opponent != Asks)
	{
		Parts.Add(TEXT("Level=") + Opponent.ToString());
	}
	return FString::Join(Parts, TEXT("?"));
}

// ---------------------------------------------------------------- Options of a map

bool UWarStartMenu::Wanted(const FString& Options, bool bUnattended)
{
	if (IsOn(Options, TEXT("Menu")))
	{
		return true;
	}
	for (const TCHAR* Key : {TEXT("Layout"), TEXT("Level"), TEXT("Hero"), TEXT("Computers"), TEXT("Battle"), TEXT("Bench")})
	{
		if (UGameplayStatics::HasOption(Options, Key))
		{
			return false;
		}
	}
	return !bUnattended && !IsTest(Options);
}

bool UWarStartMenu::IsTest(const FString& Options)
{
	bool bTest = IsOn(Options, TEXT("Test")) || IsOn(Options, TEXT("Units"));
	for (const FCheatNames& Each : CheatNames)
	{
		bTest |= IsOn(Options, Each.Option);
	}
	return bTest;
}

bool UWarStartMenu::Apply(const FString& Options, AWarSide& Side)
{
	for (int32 Index = 0; Index < int32(EWarCheat::Count); ++Index)
	{
		Side.Cheats |= IsOn(Options, CheatNames[Index].Option) << Index;
	}
	Side.bTest = IsTest(Options);
	return Side.bTest;
}

// ---------------------------------------------------------------- The menu

bool UWarStartMenu::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarStartMenu::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	OwnFile = FPaths::ProjectSavedDir() / TEXT("TestLayouts.json");
	Collection.InitializeDependency<UWarMatch>()->TeachCommand(TEXT("cheat"), [](AWarSide& Side, const FWarCommand& Command)
	{
		if (!Side.bTest)
		{
			return FString(TEXT("Only in a test"));
		}
		for (int32 Index = 0; Index < int32(EWarCheat::Count); ++Index)
		{
			if (Command.What == CheatNames[Index].Option)
			{
				Side.Cheats = Command.Number ? Side.Cheats | 1 << Index : Side.Cheats & ~(1 << Index);
				return FString();
			}
		}
		return FString(TEXT("There is no such rule"));
	});
}

bool UWarStartMenu::Read(const FString& File, bool bOwn)
{
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json
		|| Json->GetStringField(TEXT("format")) != LayoutFormat || !Json->TryGetArrayField(TEXT("layouts"), Rows))
	{
		UE_LOG(LogWar, Error, TEXT("The layouts in %s cannot be read"), *File);
		return false;
	}
	for (const TSharedPtr<FJsonValue>& Row : *Rows)
	{
		const TSharedPtr<FJsonObject>* From = nullptr;
		FWarLayout Each;
		if (!Row->TryGetObject(From) || !(*From)->TryGetStringField(TEXT("name"), Each.Name))
		{
			continue;
		}
		FString Opponent;
		(*From)->TryGetStringField(TEXT("text"), Each.Text);
		(*From)->TryGetStringField(TEXT("map"), Each.Map);
		(*From)->TryGetStringField(TEXT("body"), Each.Body);
		Each.Opponent = (*From)->TryGetStringField(TEXT("opponent"), Opponent) ? FName(*Opponent) : Asks;
		FString Race;
		Each.Race = (*From)->TryGetStringField(TEXT("race"), Race) ? FName(*Race) : FName();
		(*From)->TryGetNumberField(TEXT("units"), Each.Units);
		(*From)->TryGetNumberField(TEXT("battle"), Each.Battle);
		(*From)->TryGetNumberField(TEXT("armies"), Each.Armies);
		(*From)->TryGetBoolField(TEXT("bench"), Each.bBench);
		for (int32 Index = 0; Index < int32(EWarCheat::Count); ++Index)
		{
			bool bOn = false;
			(*From)->TryGetBoolField(CheatNames[Index].Key, bOn);
			Each.Cheats |= bOn << Index;
		}
		Each.bOwn = bOwn;
		All.Add(Each);
	}
	const TArray<TSharedPtr<FJsonValue>>* Names = nullptr;
	if (Json->TryGetArrayField(TEXT("maps"), Names))
	{
		for (const TSharedPtr<FJsonValue>& Row : *Names)
		{
			const TSharedPtr<FJsonObject>* From = nullptr;
			FWarMapName Each;
			if (Row->TryGetObject(From) && (*From)->TryGetStringField(TEXT("id"), Each.Id) && (*From)->TryGetStringField(TEXT("name"), Each.Name))
			{
				(*From)->TryGetBoolField(TEXT("field"), Each.bField);
				Maps.Add(Each);
			}
		}
	}
	return true;
}

bool UWarStartMenu::WriteOwn() const
{
	TArray<TSharedPtr<FJsonValue>> Rows;
	for (const FWarLayout& Each : All)
	{
		if (!Each.bOwn)
		{
			continue;
		}
		const TSharedRef<FJsonObject> Row = MakeShared<FJsonObject>();
		Row->SetStringField(TEXT("name"), Each.Name);
		Row->SetStringField(TEXT("text"), Each.Text);
		Row->SetStringField(TEXT("map"), Each.Map);
		Row->SetStringField(TEXT("body"), Each.Body);
		Row->SetStringField(TEXT("opponent"), Each.Opponent.ToString());
		if (!Each.Race.IsNone())
		{
			Row->SetStringField(TEXT("race"), Each.Race.ToString());
		}
		Row->SetNumberField(TEXT("units"), Each.Units);
		Row->SetNumberField(TEXT("battle"), Each.Battle);
		Row->SetNumberField(TEXT("armies"), Each.Armies);
		Row->SetBoolField(TEXT("bench"), Each.bBench);
		for (int32 Index = 0; Index < int32(EWarCheat::Count); ++Index)
		{
			Row->SetBoolField(CheatNames[Index].Key, Each.Has(EWarCheat(Index)));
		}
		Rows.Add(MakeShared<FJsonValueObject>(Row));
	}
	const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
	Out->SetStringField(TEXT("format"), LayoutFormat);
	Out->SetNumberField(TEXT("version"), 1);
	Out->SetArrayField(TEXT("layouts"), Rows);
	FString Text;
	return FJsonSerializer::Serialize(Out, TJsonWriterFactory<>::Create(&Text)) && FFileHelper::SaveStringToFile(Text, *OwnFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}

void UWarStartMenu::Ask(const FString& MapNow, bool bRemember, FGo Then)
{
	All.Reset();
	Maps.Reset();
	Here = MapNow;
	Go = MoveTemp(Then);
	bKeep = bRemember;
	if (!Read(FWarCatalog::ContentFolder() / TEXT("test-layouts.json"), false) || All.IsEmpty())
	{
		All.Insert(FWarLayout(), 0); // a match can always be played
		All[0].Name = TEXT("Match");
	}
	bOwnBroken = FPaths::FileExists(OwnFile) && !Read(OwnFile, true);
	if (!Maps.ContainsByPredicate([&](const FWarMapName& Each) { return Each.Id == Here; }))
	{
		Maps.Insert({Here, Here}, 0);
	}
	else if (Maps.ContainsByPredicate([&](const FWarMapName& Each) { return Each.Id == Here && Each.bField; }))
	{
		if (const FWarMapName* Played = Maps.FindByPredicate([](const FWarMapName& Each) { return !Each.bField; }))
		{
			Here = Played->Id;
		}
	}
	FString Last;
	if (bKeep)
	{
		GConfig->GetString(*SettingsSection, StartSetting, Last, GGameUserSettingsIni);
	}
	Choose(FMath::Max(All.IndexOfByPredicate([&](const FWarLayout& Each) { return Each.Name == Last; }), 0));
	ReadSetup();
}

void UWarStartMenu::ChooseRace(FName Race)
{
	const FName Was = RaceNow();
	Edited.Race = Race == TEXT("dwarves") ? NAME_None : Race;
	if (RaceNow() != Was) { Called.Reset(); }
	if (!Edited.Race.IsNone())
	{
		Edited.Body.Reset();
	}
	ChangeSetup(0); // its army may be from a day with more points
}

void UWarStartMenu::Choose(int32 Which)
{
	if (All.IsValidIndex(Which))
	{
		Picked = Which;
		const FName Was = RaceNow();
		Edited = All[Which];
		if (RaceNow() != Was) { Called.Reset(); }
		ChangeSetup(0); // it may have another race
	}
}

void UWarStartMenu::Switch(EWarCheat Cheat)
{
	Edited.Cheats ^= 1 << int32(Cheat);
	ChangeSetup(0); // his retinue comes only to a match
}

void UWarStartMenu::SwitchUnits()
{
	Edited.Units = Edited.Units ? 0 : UnitsOfEach;
	ChangeSetup(0);
}

FString UWarStartMenu::MapName() const
{
	const FString& Id = Edited.Map.IsEmpty() ? Here : Edited.Map;
	const FWarMapName* Found = Maps.FindByPredicate([&](const FWarMapName& Each) { return Each.Id == Id; });
	return Found ? Found->Name : Id;
}

void UWarStartMenu::NextMap()
{
	const FString& Id = Edited.Map.IsEmpty() ? Here : Edited.Map;
	Edited.Map = Maps[(Maps.IndexOfByPredicate([&](const FWarMapName& Each) { return Each.Id == Id; }) + 1) % Maps.Num()].Id;
}

FString UWarStartMenu::OpponentName() const
{
	if (Edited.Battle > 0)
	{
		return FString::Printf(TEXT("%d armies of %d"), Edited.Armies, Edited.Battle);
	}
	const FWarComputerLevel* Level = FWarComputerLevel::All().FindByPredicate([&](const FWarComputerLevel& Each) { return Each.Id == Edited.Opponent; });
	return Level ? Level->Name() : Edited.Opponent == Nobody ? FString(TEXT("Nobody attacks")) : FString(TEXT("Computer, ask how strong"));
}

void UWarStartMenu::NextOpponent()
{
	TArray<FName> Row = {Asks, Nobody};
	for (const FWarComputerLevel& Each : FWarComputerLevel::All())
	{
		Row.Add(Each.Id);
	}
	Edited.Opponent = Row[(Row.IndexOfByKey(Edited.Opponent) + 1) % Row.Num()];
	ChangeSetup(0);
}

FString UWarStartMenu::Save(const FString& Wanted)
{
	const FString Name = Wanted.TrimStartAndEnd().Left(NameMost);
	if (Name.IsEmpty())
	{
		return TEXT("Write a name first");
	}
	if (bOwnBroken)
	{
		return TEXT("Your saved layouts cannot be read, so nothing was written over them");
	}
	int32 At = All.IndexOfByPredicate([&](const FWarLayout& Each) { return Each.Name == Name; });
	if (At != INDEX_NONE && !All[At].bOwn)
	{
		return TEXT("This name belongs to a layout of the game");
	}
	const TArray<FWarLayout> Before = All;
	FWarLayout Made = Edited;
	Made.Name = Name;
	Made.Text = TEXT("Saved by you.");
	Made.bOwn = true;
	At = At == INDEX_NONE ? All.Add(Made) : At;
	All[At] = Made;
	if (!WriteOwn())
	{
		All = Before;
		return TEXT("It could not be saved");
	}
	Choose(At);
	return FString();
}

void UWarStartMenu::Forget()
{
	if (All.IsValidIndex(Picked) && All[Picked].bOwn && !bOwnBroken)
	{
		const FWarLayout Was = All[Picked];
		All.RemoveAt(Picked);
		if (!WriteOwn())
		{
			All.Insert(Was, Picked);
			return;
		}
		Choose(FMath::Min(Picked, All.Num() - 1));
	}
}

FString UWarStartMenu::WhyNot() const
{
	return Edited.Map.IsEmpty() || Edited.Map == Here || FPackageName::DoesPackageExist(TEXT("/Game/Warlords/Maps/") + Edited.Map)
		? FString() : MapName() + TEXT(" is not built on this machine");
}

void UWarStartMenu::Begin()
{
	if (!IsAsking() || !WhyNot().IsEmpty())
	{
		return;
	}
	if (bKeep)
	{
		GConfig->SetString(*SettingsSection, StartSetting, *All[Picked].Name, GGameUserSettingsIni);
		WriteSetup();
		GConfig->Flush(false, GGameUserSettingsIni);
	}
	FString Options = Edited.Options();
	if (Edited.HasBases() && Points > 0)
	{
		const bool bComes = !Called.IsEmpty() && !Retinue().Members.IsEmpty();
		Options += FString::Printf(TEXT("?Setup=%d"), Points) + (bComes ? TEXT("?SetupRetinue=") + FString::JoinBy(Called, TEXT("."), [this](int32 Each) { return FString::FromInt(Retinue().Members[Each].Id); }) : FString()) + (SetupArmy().Size() ? TEXT("?SetupArmy=") + SetupArmy().Text() : FString());
	}
	Leave(Edited.Map.IsEmpty() ? Here : Edited.Map, Options);
}

void UWarStartMenu::Leave(const FString& Map, const FString& Options)
{
	if (const FGo Then = MoveTemp(Go))
	{
		Go = nullptr;
		Then(Map, Options);
	}
}

void UWarStartMenu::OpenCampaign()
{
	if (IsAsking())
	{
		GetWorld()->GetSubsystem<UWarCampaign>()->Open([this](const FString& Map, const FString& Options) { Leave(Map, Options); });
	}
}

// ---------------------------------------------------------------- Units before the match

const FWarArmy& UWarStartMenu::SetupArmy() const
{
	static const FWarArmy None;
	const FWarArmy* Found = Armies.Find(RaceNow());
	return Found ? *Found : None;
}

int32 UWarStartMenu::SetupLeft() const
{
	return Points - WarSetup::Spent(SetupArmy()) - WarRetinue::Spent(Retinue(), Called);
}

void UWarStartMenu::ChangeSetup(int32 By)
{
	Points = FMath::Clamp(Points + By, 0, WarSetup::Most());
	while (!Called.IsEmpty() && WarRetinue::Spent(Retinue(), Called) > Points)
	{
		Called.Pop();
	}
	if (FWarArmy* Army = Armies.Find(RaceNow()))
	{
		WarSetup::Fit(*Army, Points - WarRetinue::Spent(Retinue(), Called));
	}
}

bool UWarStartMenu::ChangeTroop(FName Type, int32 By)
{
	const FName Race = RaceNow();
	const int32 Count = SetupArmy().Count(Type) + By;
	if (Count < 0 || !WarSetup::Roster(Race).Contains(Type) || WarSetup::Price(Type) * By > SetupLeft())
	{
		return false;
	}
	FWarArmy& Army = Armies.FindOrAdd(Race);
	Army.Race = Race;
	const int32 At = Army.Troops.IndexOfByPredicate([&](const TPair<FName, int32>& Each) { return Each.Key == Type; });
	if (At == INDEX_NONE)
	{
		Army.Troops.Emplace(Type, Count);
	}
	else if (Count)
	{
		Army.Troops[At].Value = Count;
	}
	else
	{
		Army.Troops.RemoveAt(At);
	}
	return true;
}

void UWarStartMenu::EmptySetup()
{
	Armies.Remove(RaceNow());
	Called.Reset();
}

const FWarRetinue& UWarStartMenu::Retinue() const
{
	static const FWarRetinue None;
	const FWarRetinue* His = Edited.IsTest() ? nullptr : Retinues.Find(RaceNow());
	return His ? *His : None;
}

bool UWarStartMenu::Call(int32 Member)
{
	if (!Retinue().Members.IsValidIndex(Member))
	{
		return false;
	}
	if (Called.Remove(Member))
	{
		return true;
	}
	if (WarRetinue::Price(Retinue().Members[Member]) > SetupLeft())
	{
		return false;
	}
	Called.Add(Member);
	return true;
}

void UWarStartMenu::OpenSetup(bool bOpen)
{
	bSetup = bOpen && Edited.HasBases();
}

void UWarStartMenu::ReadSetup()
{
	Points = FMath::RoundToInt32(FWarCatalog::Get().Number(TEXT("setup-points"), TEXT("points")));
	Armies.Reset();
	Called.Reset();
	bSetup = false;
	Retinues.Reset();
	if (const FWarTable* Starts = FWarCatalog::Get().Table(TEXT("starting-towers"), TEXT("first-units")))
	{
		for (const TArray<FString>& Row : Starts->Rows)
		{
			FWarHero Hero;
			if (UWarHeroes::Load(UWarHeroes::SlotOf(HeroSlot, FName(*Row[0])), FName(*Row[1]), Hero)) { Retinues.Add(FName(*Row[0]), Hero.Retinue); }
		}
	}
	if (bKeep)
	{
		GConfig->GetInt(*SettingsSection, TEXT("SetupPoints"), Points, GGameUserSettingsIni);
		FString Kept;
		GConfig->GetString(*SettingsSection, TEXT("SetupArmies"), Kept, GGameUserSettingsIni);
		TArray<FString> Texts;
		Kept.ParseIntoArray(Texts, TEXT(" "));
		for (const FString& Text : Texts)
		{
			if (FWarArmy Army; FWarArmy::Read(Text, Army))
			{
				Armies.Add(Army.Race, Army);
			}
		}
	}
	ChangeSetup(0);
}

void UWarStartMenu::WriteSetup() const
{
	TArray<FString> Texts;
	for (const TPair<FName, FWarArmy>& Each : Armies)
	{
		if (Each.Value.Size())
		{
			Texts.Add(Each.Value.Text());
		}
	}
	GConfig->SetInt(*SettingsSection, TEXT("SetupPoints"), Points, GGameUserSettingsIni);
	GConfig->SetString(*SettingsSection, TEXT("SetupArmies"), *FString::Join(Texts, TEXT(" ")), GGameUserSettingsIni);
}
