#include "Game/WarGameMode.h"

#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/Battle/WarBigBattle.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Computer/WarComputerHero.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Computer/WarComputerLinks.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Record/WarRecorder.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"

namespace
{
	const FName StartingHero(TEXT("dwarf-hero"));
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

void AWarGameMode::Dress(AWarSide& Side)
{
	// Bright on the map and the flags, washed on the clothes. The blue cloth is the owner's (T230); the others are about as light.
	struct FDress { FLinearColor Colour, Cloth; };
	static const FDress Dresses[] = {
		{FLinearColor(0.05f, 0.15f, 0.8f), FLinearColor(0.056f, 0.079f, 0.108f)},
		{FLinearColor(0.7f, 0.04f, 0.03f), FLinearColor(0.160f, 0.040f, 0.034f)},
		{FLinearColor(0.05f, 0.5f, 0.1f), FLinearColor(0.046f, 0.098f, 0.050f)},
		{FLinearColor(0.8f, 0.6f, 0.05f), FLinearColor(0.150f, 0.105f, 0.030f)},
		{FLinearColor(0.35f, 0.08f, 0.7f), FLinearColor(0.090f, 0.050f, 0.130f)},
		{FLinearColor(0.85f, 0.25f, 0.02f), FLinearColor(0.170f, 0.070f, 0.025f)},
		{FLinearColor(0.02f, 0.55f, 0.6f), FLinearColor(0.035f, 0.100f, 0.105f)},
		{FLinearColor(0.75f, 0.15f, 0.4f), FLinearColor(0.150f, 0.055f, 0.085f)}};
	const FDress& Worn = Dresses[(Side.Number - 1) % UE_ARRAY_COUNT(Dresses)];
	Side.Colour = Worn.Colour;
	Side.Cloth = Worn.Cloth;
}

void AWarGameMode::Found(UWarMatch& Match, int32 Number, const FVector& At, bool bComputer, const FWarHero* Hero, FName Level)
{
	AWarSide* Side = Match.AddSide(Number);
	Side->bComputer = bComputer;
	Side->Level = Level;
	UE_CLOG(bComputer && !Level.IsNone() && FWarComputerLevel::Of(Side).Id.IsNone(), LogWar, Error, TEXT("There is no computer level '%s'; side %d plays by the rules of a player"), *Level.ToString(), Number);
	Dress(*Side);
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
		Hero = &Made;
		UE_LOG(LogWar, Display, TEXT("The hero of the computer, side %d%s: %s, level %d"), Number, *(Level.IsNone() ? FString() : TEXT(", ") + Level.ToString()), *Made.Class.ToString(), Made.Level);
	}
	Match.SpawnUnit(StartingHero, Number, At, Yaw, Hero);
	Match.SpawnUnit(TEXT("dwarven-smith"), Number, At + FVector(250.f, 0.f, 0.f), Yaw);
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
	const FWarCost Stock = Side->Stock;
	Side->Stock = Tower->Cost; // they are free, but a place is refused to who cannot pay
	int32 Left = FMath::RoundToInt32(Catalog.Number(File, TEXT("towers")));
	for (int32 Try = 0; Try < 200 && Left > 0; ++Try)
	{
		const float Cells = Match.Dice.FRandRange(Catalog.Number(File, TEXT("nearest")), Catalog.Number(File, TEXT("farthest")));
		const FVector Out = FVector(Cells * War::Cell, 0.f, 0.f).RotateAngleAxis(Match.Dice.FRandRange(0.f, 360.f), FVector::UpVector);
		const FVector Place = Buildings.Snap(Tower->Id, At + Out, 0);
		if (Buildings.WhyNotPlace(Number, Tower->Id, Place, 0).IsEmpty())
		{
			Buildings.SpawnBuilding(Tower->Id, Number, Place, 0, true);
			--Left;
		}
	}
	Side->Stock = Stock;
	UE_CLOG(Left > 0, LogWar, Warning, TEXT("No room for %d starting towers of side %d"), Left, Number);
}

void AWarGameMode::StartPlay()
{
	Super::StartPlay();
	UWarMatch* Match = GetWorld()->GetSubsystem<UWarMatch>();
	if (const int32 Army = UGameplayStatics::GetIntOption(OptionsString, TEXT("Battle"), 0); Army > 0)
	{
		WarBigBattle::SetUp(*Match, Army, UGameplayStatics::GetIntOption(OptionsString, TEXT("Armies"), 2), FVector::ZeroVector);
		Start(TEXT("battle"));
		return;
	}
	for (TActorIterator<AWarMineSpot> It(GetWorld()); It; ++It)
	{
		WarLinks::PlaceMine(*GetWorld(), It->Kind, It->Level, It->GetActorLocation());
	}
	// The computer plays all sides but the first; from this one on with L_Match?Computers=1.
	FirstComputer = UGameplayStatics::GetIntOption(OptionsString, TEXT("Computers"), 2);
	// The player's hero is kept in Saved/SaveGames; ?Hero=none plays with a new one and saves nothing.
	const FString Slot = UGameplayStatics::HasOption(OptionsString, TEXT("Hero")) ? UGameplayStatics::ParseOption(OptionsString, TEXT("Hero")) : TEXT("WarlordsHeroes");
	const bool bSaves = Slot != TEXT("none");
	UWarHeroes& Heroes = *GetWorld()->GetSubsystem<UWarHeroes>();
	Heroes.Across = 2.f * GetDefault<AWarCameraPawn>()->Bounds / War::Cell;
	if (FirstComputer > 1)
	{
		Heroes.Open(1, StartingHero, bSaves ? Slot : FString());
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
	Start(FString());
}

void AWarGameMode::FoundAt(const AWarStart& Place, bool bComputer, FName Level)
{
	UWarMatch& Match = *GetWorld()->GetSubsystem<UWarMatch>();
	const FVector At = Place.GetActorLocation();
	Found(Match, Place.Side, At, bComputer, Place.Side == 1 ? GetWorld()->GetSubsystem<UWarHeroes>()->Own() : nullptr, Level);
	if (Place.bTowers)
	{
		PlaceTowers(Match, Place.Side, At);
	}
	if (Place.Side == 1)
	{
		for (FConstPlayerControllerIterator Player = GetWorld()->GetPlayerControllerIterator(); Player; ++Player)
		{
			if (AWarCameraPawn* Eye = Cast<AWarCameraPawn>((*Player)->GetPawn()))
			{
				Eye->GoTo(At);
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
