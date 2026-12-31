#include "Game/Campaign/WarCampaign.h"

#include "Dom/JsonObject.h"
#include "Game/Computer/WarVictory.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "HAL/FileManager.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace
{
	const TCHAR* CampaignFormat = TEXT("warlords-campaign-save");
	const TCHAR* ViewWords[] = {TEXT("Names of the regions"), TEXT("Names of the capitals"), TEXT("Banners"), TEXT("What can be attacked"), TEXT("Colour by holder"), TEXT("Seen from the sky")};
	static_assert(UE_ARRAY_COUNT(ViewWords) == int32(EWarMapView::Count));
	// The world of tiles is about nine screens wide where it opens; nearer than NearestAtlas its finest tiles are blurred at 4K.
	constexpr double OpenAtlas = 9.0, NearestAtlas = 14.0;
	constexpr uint8 FirstViews = 1 << int32(EWarMapView::Capitals) | 1 << int32(EWarMapView::Banners) | 1 << int32(EWarMapView::Stars);
}

const TCHAR* War::Words(EWarMapView What) { return ViewWords[int32(What)]; }
FString War::Slug(const FString& Race) { return Race.ToLower().Replace(TEXT(" "), TEXT("-")); }

bool UWarCampaign::DoesSupportWorldType(const EWorldType::Type Type) const
{
	return Type == EWorldType::Game || Type == EWorldType::PIE;
}

void UWarCampaign::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	// A check that plays by itself never touches the campaign of the player.
	File = FPaths::ProjectSavedDir() / (FApp::IsUnattended() ? TEXT("CampaignOfChecks.json") : TEXT("Campaign.json"));
	// Beside every checkout, as the records of the matches (T129).
	AtlasFolder = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../../warlords-media/world/etheria/atlas"));
	Dice.GenerateNewSeed();
	Views = FirstViews;
}

bool UWarCampaign::HasAtlas() const { return FPaths::FileExists(AtlasFolder / TEXT("atlas.json")); }

bool UWarCampaign::ReadMap(bool bTiles)
{
	FWarEtheria Other;
	if (!Other.Read(FWarCatalog::ContentFolder() / TEXT("world"), bTiles ? TEXT("etheria/atlas") : TEXT("etheria")))
	{
		return false;
	}
	if (!Lands.Provinces().IsEmpty())
	{
		Other.Restore(*Lands.Write());
	}
	Lands = MoveTemp(Other);
	bAtlas = bTiles;
	return true;
}

void UWarCampaign::Look()
{
	Eye.Size = Lands.Size();
	Eye.Most = bAtlas ? NearestAtlas : FWarMapEye().Most;
	Eye.Whole();
	if (bAtlas)
	{
		LookHome();
	}
}

void UWarCampaign::LookHome()
{
	if (const FWarRealm* Mine = Lands.Realm(Own))
	{
		Eye.Look(Lands.Provinces()[Mine->Capital].At, bAtlas ? OpenAtlas : 3.0);
	}
}

void UWarCampaign::SwitchMap()
{
	if ((bAtlas || HasAtlas()) && ReadMap(!bAtlas))
	{
		Look();
		Changed();
		Write();
	}
}

void UWarCampaign::SwitchExample()
{
	if (Real)
	{
		Lands.Restore(*Real);
		Real.Reset();
	}
	else
	{
		Real = Lands.Write();
		FRandomStream Same(11);
		for (int32 Turn = 0; Turn < 16; ++Turn)
		{
			if (const TArray<int32> Open = Lands.Targets(Own); Turn % 2 == 0 && !Open.IsEmpty())
			{
				Lands.Take(Own, Open[Same.RandHelper(Open.Num())]);
			}
			Lands.OthersMove(Own, Same);
		}
	}
	Changed();
}

bool UWarCampaign::Read()
{
	Real.Reset();
	if (Lands.Provinces().IsEmpty() && !ReadMap(false))
	{
		return false;
	}
	Lands.Home();
	Own = Lands.First();
	Told.Reset();
	Planted.Reset();
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TSharedPtr<FJsonObject>* Realms = nullptr;
	if (FFileHelper::LoadFileToString(Text, *File))
	{
		if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) && Json && Json->TryGetObjectField(TEXT("realms"), Realms) && Lands.Restore(**Realms))
		{
			FString Kept;
			if (Json->TryGetStringField(TEXT("race"), Kept) && Playable().Contains(Kept))
			{
				Own = Kept;
			}
			Json->TryGetStringField(TEXT("news"), Told);
			int32 Seen = Views;
			Json->TryGetNumberField(TEXT("views"), Seen);
			Views = uint8(Seen);
			bool bTiles = false;
			Json->TryGetBoolField(TEXT("atlas"), bTiles);
			bTiles &= HasAtlas();
			if (bTiles != bAtlas)
			{
				ReadMap(bTiles);
			}
			TArray<FString> Ids;
			Json->TryGetStringArrayField(TEXT("fresh"), Ids);
			for (const FString& Id : Ids)
			{
				Planted.Add(Lands.Find(Id));
			}
			Planted.Remove(INDEX_NONE);
		}
		else
		{
			// It is put aside, not written over.
			UE_LOG(LogWar, Error, TEXT("The campaign in %s cannot be read or does not fit the map; it is kept as .broken and a new one begins"), *File);
			IFileManager::Get().Move(*(File + TEXT(".broken")), *File);
		}
	}
	return true;
}

void UWarCampaign::Write() const
{
	const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
	Out->SetStringField(TEXT("format"), CampaignFormat);
	Out->SetNumberField(TEXT("version"), 1);
	Out->SetStringField(TEXT("race"), Own);
	Out->SetStringField(TEXT("news"), Told);
	Out->SetNumberField(TEXT("views"), Views);
	Out->SetBoolField(TEXT("atlas"), bAtlas);
	TArray<TSharedPtr<FJsonValue>> Ids;
	for (const int32 Each : Planted)
	{
		Ids.Add(MakeShared<FJsonValueString>(Lands.Provinces()[Each].Id));
	}
	Out->SetArrayField(TEXT("fresh"), Ids);
	Out->SetObjectField(TEXT("realms"), Real ? Real.ToSharedRef() : Lands.Write());
	FString Text;
	if (!FJsonSerializer::Serialize(Out, TJsonWriterFactory<>::Create(&Text)) || !FFileHelper::SaveStringToFile(Text, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
	{
		UE_LOG(LogWar, Error, TEXT("The campaign could not be saved in %s"), *File);
	}
}

void UWarCampaign::Changed()
{
	Border = Lands.Targets(Own);
	++Changes;
}

bool UWarCampaign::Open(FGo Then)
{
	if (!Read())
	{
		return false;
	}
	Go = MoveTemp(Then);
	Since = FPlatformTime::Seconds();
	Picked = INDEX_NONE;
	Point.Reset();
	bAnew = false;
	bOpen = true;
	Look();
	Changed();
	return true;
}

TArray<FString> UWarCampaign::Playable() const
{
	TArray<FString> Found;
	// Test starts may borrow a hero before the race has buildings.
	const auto* Table = FWarCatalog::Get().Table(TEXT("starting-towers"), TEXT("tower-of-race"));
	for (const FWarRealm& Realm : Lands.Realms())
	{
		if (Table && Table->Rows.ContainsByPredicate([&](const TArray<FString>& Row) { return Row[0] == War::Slug(Realm.Race); }))
		{
			Found.Add(Realm.Race);
		}
	}
	return Found;
}

void UWarCampaign::NextRace()
{
	const TArray<FString> All = Playable();
	if (!All.IsEmpty())
	{
		Own = All[(All.IndexOfByKey(Own) + 1) % All.Num()];
		bAnew = false;
		Changed();
		Write();
	}
}

void UWarCampaign::Choose(int32 Province)
{
	Picked = Lands.Provinces().IsValidIndex(Province) ? Province : INDEX_NONE;
	bAnew = false;
	if (Picked != INDEX_NONE)
	{
		Eye.Reveal(Lands.Provinces()[Picked].At);
	}
}

void UWarCampaign::NextTarget()
{
	if (!Border.IsEmpty())
	{
		Choose(Border[(Border.IndexOfByKey(Picked) + 1) % Border.Num()]);
	}
}

FString UWarCampaign::WhyNot() const
{
	if (Picked == INDEX_NONE)
	{
		return TEXT("Choose a province that glitters");
	}
	if (Real)
	{
		return TEXT("This is only an example (E)");
	}
	if (Border.Contains(Picked))
	{
		return FString();
	}
	const FWarRealm* Holder = Lands.Holder(Picked);
	return Holder && Holder->Race == Own ? TEXT("It is yours") : TEXT("It does not touch your lands");
}

void UWarCampaign::Attack()
{
	if (!bOpen || !WhyNot().IsEmpty())
	{
		return;
	}
	const FGo Then = MoveTemp(Go);
	Go = nullptr;
	bOpen = false;
	Then(Lands.Battlefield(Picked), FString::Printf(TEXT("Layout=1?Province=%s?Race=%s"), *Lands.Provinces()[Picked].Id, *War::Slug(Own)) + (FApp::IsUnattended() ? TEXT("?Hero=none") : TEXT(""))); // a check leaves the saved hero alone too
}

void UWarCampaign::PointAt(const FString& Race)
{
	Point = Point == Race ? FString() : Race;
	++Changes;
}

void UWarCampaign::NextPointed()
{
	const TArray<FWarRealm>& All = Lands.Realms();
	const int32 Next = All.IndexOfByPredicate([&](const FWarRealm& Each) { return Each.Race == Point; }) + 1;
	Point = All.IsValidIndex(Next) ? All[Next].Race : FString(); // after the last none
	++Changes;
}

void UWarCampaign::Switch(EWarMapView What)
{
	Views ^= 1 << int32(What);
	++Changes;
	Write();
}

void UWarCampaign::StartAnew()
{
	if (!bAnew)
	{
		bAnew = true;
		return;
	}
	bAnew = false;
	Real.Reset();
	Lands.Home();
	Told.Reset();
	Planted.Reset();
	Changed();
	Write();
}

// ---------------------------------------------------------------- The battle

bool UWarCampaign::Fight(const FString& Province, const FString& RaceSlug)
{
	if (!Read())
	{
		return false;
	}
	for (const FString& Each : Playable())
	{
		Own = War::Slug(Each) == RaceSlug ? Each : Own;
	}
	Changed();
	Battle = Lands.Find(Province);
	if (Battle == INDEX_NONE)
	{
		UE_LOG(LogWar, Error, TEXT("Etheria has no province '%s'; this match changes nothing there"), *Province);
		return false;
	}
	GetWorld()->GetSubsystem<UWarVictory>()->OnWon.AddWeakLambda(this, [this](AWarSide* Winner) { Decided(Winner && Winner->Number == 1); });
	return true;
}

void UWarCampaign::Decided(bool bWon)
{
	// Once for a battle, and only while the province is still there to be taken.
	if (bDecided || !IsFighting())
	{
		return;
	}
	bDecided = true;
	bVictory = bWon;
	if (!Border.Contains(Battle))
	{
		return;
	}
	const FString Name = Lands.Provinces()[Battle].Name;
	TArray<FWarTaken> Moves;
	if (const TOptional<FWarTaken> Taken = bWon ? Lands.Take(Own, Battle) : TOptional<FWarTaken>())
	{
		Moves.Add(*Taken);
	}
	Moves.Append(Lands.OthersMove(Own, Dice));
	Told = bWon ? FString() : FString::Printf(TEXT("The %s lost the battle for %s."), *Own, *Name);
	Planted.Reset();
	for (const FWarTaken& Each : Moves)
	{
		Told += (Told.IsEmpty() ? TEXT("") : TEXT(" ")) + FString::Printf(TEXT("%s took %s%s."), *Each.Race, *Lands.Provinces()[Each.Province].Name, *(Each.From.IsEmpty() ? FString() : TEXT(" from the ") + Each.From));
		Planted.AddUnique(Each.Province);
	}
	Changed();
	Write();
	UE_LOG(LogWar, Display, TEXT("Etheria: %s"), *Told);
}

FString UWarCampaign::About() const
{
	if (!IsFighting())
	{
		return FString();
	}
	const FString& Name = Lands.Provinces()[Battle].Name;
	const FWarRealm* Holder = Lands.Holder(Battle);
	return !bDecided ? TEXT("The battle for ") + Name : bVictory && Holder && Holder->Race == Own ? Name + TEXT(" is yours") : Name + TEXT(" was not taken");
}
