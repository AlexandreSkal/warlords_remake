#include "Game/WarGameMode.h"

#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/Battle/WarBench.h"
#include "Game/Battle/WarBigBattle.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Computer/WarComputerHero.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Computer/WarComputerLinks.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hero/WarItems.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Record/WarRecorder.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Start/WarSetup.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "NavigationSystem.h"

namespace
{
	const FName Dwarves(TEXT("dwarves"));

	/** The Hero (1) or the builder (2) a race begins with; none for a race that cannot be played yet. */
	FName FirstOf(FName Race, int32 Column)
	{
		const FWarTable* Table = FWarCatalog::Get().Table(TEXT("starting-towers"), TEXT("first-units"));
		const TArray<FString>* Row = Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Race; }) : nullptr;
		return Row ? FName(*(*Row)[Column]) : FName();
	}

	constexpr float ParadeAhead = 1200.f, ParadeRow = 300.f; // cm
	constexpr float FieldApart = 7000.f; // cm from the middle of an open field to a start
}

// An AInfo has no place of its own, so these get one.
AWarStart::AWarStart()
{
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Place")));
}

AWarMineSpot::AWarMineSpot()
{
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Place")));
}

AWarGameMode::AWarGameMode()
{
	DefaultPawnClass = AWarCameraPawn::StaticClass();
	PlayerControllerClass = AWarPlayerController::StaticClass();
	HUDClass = AWarScreen::StaticClass();
}

void AWarGameMode::Found(UWarMatch& Match, int32 Number, const FVector& At, bool bComputer, const FWarHero* Hero, FName Level, FName Race)
{
	AWarSide* Side = Match.AddSide(Number);
	Side->StartPoint = At;
	Side->bComputer = bComputer;
	Side->Level = Level;
	const bool bPlays = !bComputer && !FirstOf(Race, 1).IsNone(); // the computer has a plan for the Dwarves only
	UE_CLOG(!Race.IsNone() && !bPlays && Race != Dwarves, LogWar, Warning, TEXT("Side %d cannot play %s yet; it plays the Dwarves"), Number, *Race.ToString());
	Side->Race = bPlays ? Race : Dwarves;
	const FName StartingHero = FirstOf(Side->Race, 1);
	UE_CLOG(bComputer && !Level.IsNone() && FWarComputerLevel::Of(Side).Id.IsNone(), LogWar, Error, TEXT("There is no computer level '%s'; side %d plays by the rules of a player"), *Level.ToString(), Number);
	Side->Stock = {300, 300, 300, 300};
	const float Yaw = (-At).Rotation().Yaw; // toward the middle of the map
	FWarHero Made;
	const FWarUnitType* Sheet = FWarCatalog::Get().Unit(StartingHero);
	if (bComputer && !Hero && Sheet)
	{
		int32 Best = 0;
		for (const AWarSide* Other : Match.Sides())
		{
			const UWarUnit* His = Other->bComputer ? nullptr : Match.Hero(Other->Number);
			Best = FMath::Max(Best, His ? His->Learned().Level : 0);
		}
		Made = WarComputerHero::Make(*Sheet, Side->Race, WarComputerHero::Level(Best, FWarComputerLevel::Of(Side).Hero, Match.Dice), Match.Dice);
		Match.GetWorld()->GetSubsystem<UWarItems>()->Equip(Made);
		Hero = &Made;
		UE_LOG(LogWar, Display, TEXT("The hero of the computer, side %d%s: %s, level %d"), Number, *(Level.IsNone() ? FString() : TEXT(", ") + Level.ToString()), *Made.Class.ToString(), Made.Level);
	}
	Match.SpawnUnit(StartingHero, Number, At, Yaw, Hero);
	Match.SpawnUnit(FirstOf(Side->Race, 2), Number, At + FVector(250.f, 0.f, 0.f), Yaw);
}

void AWarGameMode::PlaceTowers(UWarMatch& Match, int32 Number, const FVector& At)
{
	const FName File = TEXT("starting-towers");
	const FWarCatalog& Catalog = FWarCatalog::Get();
	const FWarTable* Races = Catalog.Table(File, TEXT("tower-of-race"));
	AWarSide* Side = Match.Side(Number);
	const TArray<FString>* Row = Races ? Races->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[0]) == Side->Race; }) : nullptr;
	const FWarBuildingType* Tower = Row ? Catalog.Building(FName(*(*Row)[1])) : nullptr;
	if (!Tower)
	{
		return;
	}
	UWarBuildings& Buildings = *Match.GetWorld()->GetSubsystem<UWarBuildings>();
	int32 Left = FMath::RoundToInt32(Catalog.Number(File, TEXT("towers")));
	for (int32 Try = 0; Try < 200 && Left > 0; ++Try)
	{
		const float Cells = Match.Dice.FRandRange(Catalog.Number(File, TEXT("nearest")), Catalog.Number(File, TEXT("farthest")));
		const FVector Out = FVector(Cells * War::Cell, 0.f, 0.f).RotateAngleAxis(Match.Dice.FRandRange(0.f, 360.f), FVector::UpVector);
		const FVector Place = Buildings.Snap(Tower->Id, At + Out, 0);
		if (Buildings.WhyNotPlace(Number, Tower->Id, Place, 0, false).IsEmpty())
		{
			Buildings.SpawnBuilding(Tower->Id, Number, Place, 0, true);
			--Left;
		}
	}
	UE_CLOG(Left > 0, LogWar, Warning, TEXT("No room for %d starting towers of side %d"), Left, Number);
}

void AWarGameMode::StartPlay()
{
	Super::StartPlay();
	UWarMatch* Match = GetWorld()->GetSubsystem<UWarMatch>();
	if (UWarStartMenu::Wanted(OptionsString, FApp::IsUnattended()))
	{
		AskWhatToPlay();
		return;
	}
#if !UE_BUILD_SHIPPING
	if (UGameplayStatics::GetIntOption(OptionsString, TEXT("CombatLab"), 0) == 1)
	{
		Match->AddSide(1);
		Match->AddSide(2);
		Cover(false);
		Match->Begin();
		return;
	}
#endif
	if (UWarBench::Wanted(OptionsString))
	{
		// Nobody wins or loses there and nothing is recorded: the same fight is placed again and again.
		UWarBench& Bench = *GetWorld()->GetSubsystem<UWarBench>();
		Bench.Open(OptionsString, !FApp::IsUnattended());
		Cover(false);
		if (const APlayerController* Player = GetWorld()->GetFirstPlayerController())
		{
			if (AWarCameraPawn* Eye = Cast<AWarCameraPawn>(Player->GetPawn()))
			{
				Eye->GoTo(Bench.Middle());
				Eye->Widen(FVector::Dist2D(Match->Side(1)->StartPoint, Match->Side(2)->StartPoint) * 1.6f); // both armies, and room for the panel
			}
		}
		Match->Begin();
		return;
	}
	if (const int32 Army = UGameplayStatics::GetIntOption(OptionsString, TEXT("Battle"), 0); Army > 0)
	{
		WarBigBattle::SetUp(*Match, Army, UGameplayStatics::GetIntOption(OptionsString, TEXT("Armies"), 2), FVector::ZeroVector);
		Cover(false);
		Start(TEXT("battle"));
		return;
	}
	if (!TActorIterator<AWarStart>(GetWorld()))
	{
		// An open field has no places to start; it gets two, face to face.
		for (const int32 Number : {1, 2})
		{
			AWarStart* Start = GetWorld()->SpawnActor<AWarStart>(FVector(Number == 1 ? -FieldApart : FieldApart, 0.f, 0.f), FRotator::ZeroRotator);
			Start->Side = Number;
			Start->bTowers = false;
		}
	}
	for (TActorIterator<AWarMineSpot> It(GetWorld()); It; ++It)
	{
		WarLinks::PlaceMine(*GetWorld(), It->Kind, It->Level, It->GetActorLocation());
	}
	// The computer plays all sides but the first; from this one on with L_Match?Computers=1.
	FirstComputer = UGameplayStatics::GetIntOption(OptionsString, TEXT("Computers"), 2);
	if (UGameplayStatics::HasOption(OptionsString, TEXT("Province"))) // a battle of the campaign (T659)
	{
		GetWorld()->GetSubsystem<UWarCampaign>()->Fight(UGameplayStatics::ParseOption(OptionsString, TEXT("Province")), UGameplayStatics::ParseOption(OptionsString, TEXT("Race")));
	}
	// The player's hero is kept in Saved/SaveGames; ?Hero=none plays with a new one and saves nothing.
	const FString Slot = UGameplayStatics::HasOption(OptionsString, TEXT("Hero")) ? UGameplayStatics::ParseOption(OptionsString, TEXT("Hero")) : TEXT("WarlordsHeroes");
	const bool bSaves = Slot != TEXT("none");
	UWarHeroes& Heroes = *GetWorld()->GetSubsystem<UWarHeroes>();
	Heroes.Across = 2.f * GetDefault<AWarCameraPawn>()->Bounds / War::Cell;
	if (FirstComputer > 1)
	{
		const FName His = FirstOf(FName(*UGameplayStatics::ParseOption(OptionsString, TEXT("Race"))), 1);
		Heroes.Open(1, His.IsNone() ? FirstOf(Dwarves, 1) : His, bSaves ? UWarHeroes::SlotOf(Slot, FName(*UGameplayStatics::ParseOption(OptionsString, TEXT("Race")))) : FString());
		if (UGameplayStatics::HasOption(OptionsString, TEXT("Body")))
		{
			Heroes.Wear(*UGameplayStatics::ParseOption(OptionsString, TEXT("Body")));
		}
	}
	bool bPlayer = false, bComputer = false;
	for (TActorIterator<AWarStart> It(GetWorld()); It; ++It)
	{
		(It->Side < FirstComputer ? bPlayer : bComputer) = true;
		if (It->Side < FirstComputer)
		{
			FoundAt(**It, false, NAME_None);
		}
	}
	Cover(bPlayer);
	if (!bPlayer && !bComputer)
	{
		UE_LOG(LogWar, Error, TEXT("The map has no WarStart; nobody plays"));
		return;
	}
	// A player says how strong the computer shall be, unless ?Level=lord did.
	if (bPlayer && bComputer && !UGameplayStatics::HasOption(OptionsString, TEXT("Level")))
	{
		GetWorld()->GetSubsystem<UWarLevelChoice>()->Ask(bSaves, [this](FName Level) { Open(Level); });
		return;
	}
	Open(FName(*UGameplayStatics::ParseOption(OptionsString, TEXT("Level"))));
}

void AWarGameMode::Cover(bool bPlayer)
{
	// ?Fog=none, known or hidden. Who only watches computers sees all.
	const FString Asked = UGameplayStatics::ParseOption(OptionsString, TEXT("Fog"));
	const EWarFog Kind = Asked == TEXT("none") ? EWarFog::None : Asked == TEXT("known") ? EWarFog::Known : Asked == TEXT("hidden") || bPlayer ? EWarFog::Hidden : EWarFog::None;
	UE_CLOG(!Asked.IsEmpty() && Asked != TEXT("none") && Asked != TEXT("known") && Asked != TEXT("hidden"), LogWar, Error, TEXT("There is no ?Fog=%s; say none, known or hidden"), *Asked);
	UWarSight& Sight = *GetWorld()->GetSubsystem<UWarSight>();
	Sight.Begin(Kind, GetDefault<AWarCameraPawn>()->Bounds + 1000.f); // the land the map of the screen shows
	const AWarPlayerController* Player = Cast<AWarPlayerController>(GetWorld()->GetFirstPlayerController());
	Sight.LookAs(Player ? Player->Side : 1);
}

void AWarGameMode::Open(FName Level)
{
	TArray<const AWarStart*> Starts;
	for (TActorIterator<AWarStart> It(GetWorld()); It; ++It)
	{
		if (It->Side >= FirstComputer)
		{
			Starts.Add(*It);
		}
	}
	Starts.Sort([](const AWarStart& A, const AWarStart& B) { return A.Side < B.Side; }); // the same dice make the same match
	for (const AWarStart* Each : Starts)
	{
		const FString Own = UGameplayStatics::ParseOption(OptionsString, FString::Printf(TEXT("Level%d"), Each->Side)); // ?Level2=knight
		FoundAt(*Each, true, Own.IsEmpty() ? Level : FName(*Own));
	}
	GetWorld()->GetSubsystem<UWarItems>()->Scatter(GetWorld()->GetSubsystem<UWarHeroes>()->Across);
	Start(UWarStartMenu::IsTest(OptionsString) ? TEXT("test") : TEXT(""));
}

void AWarGameMode::AskWhatToPlay()
{
	const FString Path = UWorld::RemovePIEPrefix(GetWorld()->GetOutermost()->GetName());
	const FString Here = FPackageName::GetShortName(Path);
	GetWorld()->GetSubsystem<UWarStartMenu>()->Ask(Here, !FApp::IsUnattended(), [this, Path, Here](const FString& Map, const FString& Options)
	{
		UGameplayStatics::OpenLevel(this, FName(*(Map == Here ? Path : TEXT("/Game/Warlords/Maps/") + Map)), true, Options);
	});
	if (UGameplayStatics::HasOption(OptionsString, TEXT("Campaign")))
	{
		GetWorld()->GetSubsystem<UWarStartMenu>()->OpenCampaign();
	}
}

FVector AWarGameMode::Parade(UWarMatch& Match, int32 Side, const FVector& At, int32 Each) const
{
	TArray<FName> Types;
	for (const TPair<FName, FWarUnitType>& Type : FWarCatalog::Get().Units)
	{
		if (Type.Value.Race == Match.Side(Side)->Race)
		{
			Types.Add(Type.Key);
		}
	}
	Types.Sort(FNameLexicalLess());
	const FVector Ahead = (-At).GetSafeNormal2D();
	const FVector Along(-Ahead.Y, Ahead.X, 0.f);
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	int32 Missing = 0;
	for (int32 Index = 0; Index < Types.Num(); ++Index)
	{
		for (int32 Row = 0; Row < Each; ++Row)
		{
			const FVector Wanted = At + Along * ((Index - (Types.Num() - 1) * 0.5f) * 300.f) + Ahead * (ParadeAhead + Row * ParadeRow);
			FNavLocation Free;
			// On a map with woods and rocks some have no room.
			if (Nav && Nav->ProjectPointToNavigation(Wanted, Free, FVector(150.f, 150.f, 2000.f)))
			{
				Match.SpawnUnit(Types[Index], Side, Free.Location, Ahead.Rotation().Yaw);
			}
			else
			{
				++Missing;
			}
		}
	}
	UE_CLOG(Missing > 0, LogWar, Display, TEXT("No room for %d of the units shown at the start"), Missing);
	return At + Ahead * (ParadeAhead + (Each - 1) * 0.5f * ParadeRow);
}

void AWarGameMode::FoundAt(const AWarStart& Place, bool bComputer, FName Level)
{
	UWarMatch& Match = *GetWorld()->GetSubsystem<UWarMatch>();
	const FVector At = Place.GetActorLocation();
	FVector Look = At;
	Found(Match, Place.Side, At, bComputer, Place.Side == 1 ? GetWorld()->GetSubsystem<UWarHeroes>()->Own() : nullptr, Level,
		Place.Side == 1 ? FName(*UGameplayStatics::ParseOption(OptionsString, TEXT("Race"))) : FName());
	if (!bComputer && Place.Side == 1)
	{
		UWarStartMenu::Apply(OptionsString, *Match.Side(1));
		if (const int32 Each = FMath::Clamp(UGameplayStatics::GetIntOption(OptionsString, TEXT("Units"), 0), 0, 50); Each > 0)
		{
			Look = Parade(Match, 1, At, Each);
		}
	}
	if (Place.bTowers)
	{
		PlaceTowers(Match, Place.Side, At);
	}
	if (bComputer || Place.Side == 1) // a side nobody plays stays as it is
	{
		WarSetup::Give(Match, Place.Side, OptionsString);
	}
	if (Place.Side == 1)
	{
		for (FConstPlayerControllerIterator Player = GetWorld()->GetPlayerControllerIterator(); Player; ++Player)
		{
			if (AWarCameraPawn* Eye = Cast<AWarCameraPawn>((*Player)->GetPawn()))
			{
				Eye->GoTo(Look);
			}
		}
	}
}

void AWarGameMode::Start(const FString& Kind)
{
	GetWorld()->GetSubsystem<UWarVictory>()->Watch();
	if (const FString Folder = UWarRecorder::FolderFor(FCommandLine::Get(), FApp::IsUnattended()); !Folder.IsEmpty())
	{
		GetWorld()->GetSubsystem<UWarRecorder>()->Open(Folder, Kind);
	}
	GetWorld()->GetSubsystem<UWarMatch>()->Begin();
}
