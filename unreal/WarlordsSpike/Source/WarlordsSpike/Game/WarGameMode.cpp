#include "Game/WarGameMode.h"

#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Computer/WarComputerHero.h"
#include "Game/Computer/WarComputerLinks.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hud/WarScreen.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarPlayerController.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	const FName StartingHero(TEXT("dwarf-hero"));
}

// An AInfo has no place of its own, so these get one.
AWarStart::AWarStart()
{
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Place")));
}

AWarPlaced::AWarPlaced()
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

static AWarSide* NewSide(UWarMatch& Match, int32 Number)
{
	// Bright on the map and the flags, dark and washed on the clothes. The blue cloth is the owner's (T269); the others are about as light.
	struct FDress { FLinearColor Colour, Cloth; };
	static const FDress Dresses[] = {
		{FLinearColor(0.05f, 0.15f, 0.8f), FLinearColor(0.017f, 0.030f, 0.054f)},
		{FLinearColor(0.7f, 0.04f, 0.03f), FLinearColor(0.066f, 0.014f, 0.012f)},
		{FLinearColor(0.05f, 0.5f, 0.1f), FLinearColor(0.017f, 0.040f, 0.019f)},
		{FLinearColor(0.8f, 0.6f, 0.05f), FLinearColor(0.062f, 0.042f, 0.011f)}};
	const FDress& Dress = Dresses[(Number - 1) % UE_ARRAY_COUNT(Dresses)];
	AWarSide* Side = Match.AddSide(Number);
	Side->Colour = Dress.Colour;
	Side->Cloth = Dress.Cloth;
	Side->Stock = {300, 300, 300, 300};
	return Side;
}

void AWarGameMode::Found(UWarMatch& Match, int32 Number, const FVector& At, bool bComputer, const FWarHero* Hero)
{
	AWarSide* Side = NewSide(Match, Number);
	Side->bComputer = bComputer;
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
		Made = WarComputerHero::Make(*Sheet, Side->Race, WarComputerHero::Level(Best, Match.Dice), Match.Dice);
		Hero = &Made;
		UE_LOG(LogWar, Display, TEXT("The hero of the computer, side %d: %s, level %d"), Number, *Made.Class.ToString(), Made.Level);
	}
	Match.SpawnUnit(StartingHero, Number, At, Yaw, Hero);
	Match.SpawnUnit(TEXT("dwarven-smith"), Number, At + FVector(250.f, 0.f, 0.f), Yaw);
}

UWarBody* AWarGameMode::Place(UWarMatch& Match, FName Type, int32 Number, const FVector& At, float Yaw)
{
	if (!Match.Side(Number))
	{
		NewSide(Match, Number);
	}
	if (FWarCatalog::Get().Building(Type))
	{
		return Match.GetWorld()->GetSubsystem<UWarBuildings>()->SpawnBuilding(Type, Number, At, FMath::RoundToInt32(Yaw / 90.f), true);
	}
	return Match.SpawnUnit(Type, Number, At, Yaw);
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
	for (TActorIterator<AWarMineSpot> It(GetWorld()); It; ++It)
	{
		WarLinks::PlaceMine(*GetWorld(), It->Kind, It->Level, It->GetActorLocation());
	}
	// The computer plays all sides but the first; from this one on with L_Match?Computers=1.
	const int32 FirstComputer = UGameplayStatics::GetIntOption(OptionsString, TEXT("Computers"), 2);
	// The player's hero is kept in Saved/SaveGames; ?Hero=none plays with a new one and saves nothing.
	UWarHeroes& Heroes = *GetWorld()->GetSubsystem<UWarHeroes>();
	Heroes.Across = 2.f * GetDefault<AWarCameraPawn>()->Bounds / War::Cell;
	if (FirstComputer > 1)
	{
		const FString Slot = UGameplayStatics::HasOption(OptionsString, TEXT("Hero")) ? UGameplayStatics::ParseOption(OptionsString, TEXT("Hero")) : TEXT("WarlordsHeroes");
		Heroes.Open(1, StartingHero, Slot == TEXT("none") ? FString() : Slot);
	}
	TArray<const AWarStart*> Starts;
	for (TActorIterator<AWarStart> It(GetWorld()); It; ++It)
	{
		Starts.Add(*It);
	}
	Starts.Sort([](const AWarStart& A, const AWarStart& B) { return A.Side < B.Side; }); // the hero of a computer looks at those of the players
	for (const AWarStart* It : Starts)
	{
		Found(*Match, It->Side, It->GetActorLocation(), It->Side >= FirstComputer, It->Side == 1 ? Heroes.Own() : nullptr);
		if (It->bTowers)
		{
			PlaceTowers(*Match, It->Side, It->GetActorLocation());
		}
		if (It->Side == 1)
		{
			for (FConstPlayerControllerIterator Player = GetWorld()->GetPlayerControllerIterator(); Player; ++Player)
			{
				if (AWarCameraPawn* Eye = Cast<AWarCameraPawn>((*Player)->GetPawn()))
				{
					Eye->GoTo(It->GetActorLocation());
				}
			}
		}
	}
	for (const bool bBuildings : {true, false}) // a building moves the units it finds in its place
	{
		for (TActorIterator<AWarPlaced> It(GetWorld()); It; ++It)
		{
			if ((FWarCatalog::Get().Building(It->Type) != nullptr) == bBuildings)
			{
				Place(*Match, It->Type, It->Side, It->GetActorLocation(), It->GetActorRotation().Yaw);
			}
		}
	}
	if (Match->Sides().IsEmpty())
	{
		UE_LOG(LogWar, Error, TEXT("The map has no WarStart and no WarPlaced; nobody plays"));
		return;
	}
	if (Match->Sides().Num() > 1) // alone there is nothing to win
	{
		GetWorld()->GetSubsystem<UWarVictory>()->Watch();
	}
	Match->Begin();
}
