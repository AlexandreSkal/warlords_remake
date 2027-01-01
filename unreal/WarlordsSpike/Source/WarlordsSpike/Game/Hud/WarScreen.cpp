#include "Game/Hud/WarScreen.h"

#include "Game/Effects/WarEffects.h"
#include "Game/Battle/WarBench.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hero/WarItems.h"
#include "Game/WarTiming.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingLook.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarWalls.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Economy/WarMine.h"
#include "Game/Hud/SWarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/Sound/WarClash.h"
#include "Game/Start/WarSetup.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Vision/WarSight.h"
#include "Game/Voice/WarVoices.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarCatalog.h"
#include "NavigationSystem.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "LandscapeProxy.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "RTSCameraComponent.h"

namespace
{
	constexpr double RefreshEvery = 0.1;     // seconds
	constexpr double LookEvery = 0.25;
	constexpr double WarningLasts = 4.0;
	constexpr double TwiceWithin = 0.35;     // between two presses of a group
	constexpr double PictureAfter = 1.0;     // seconds of the world, so that the ground is there
	constexpr int32 PercentStep = 5;
	constexpr int32 SetupStep = 5;           // points
	constexpr float FarView = 40000.f;       // cm; as far as the frame on the map reaches
}

namespace
{
	const FKey Digits[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine};

	/** The rule of a test a key stands for, as an index of EWarCheat. */
	int32 CheatOf(const FKey& Key)
	{
		const FKey Keys[] = {EKeys::F, EKeys::I, EKeys::U, EKeys::L};
		static_assert(UE_ARRAY_COUNT(Keys) == int32(EWarCheat::Count));
		return MakeArrayView(Keys).IndexOfByKey(Key);
	}
}

namespace
{

	/** For the next match; a check leaves alone what the player chose. */
	void Keep(const TCHAR* Setting, int32 Value)
	{
		if (!FApp::IsUnattended())
		{
			GConfig->SetInt(TEXT("Warlords"), Setting, Value, GGameUserSettingsIni);
			GConfig->Flush(false, GGameUserSettingsIni);
		}
	}
}

AWarScreen::AWarScreen()
{
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

UWarMatch* AWarScreen::Match() const
{
	return GetWorld()->GetSubsystem<UWarMatch>();
}

AWarPlayerController* AWarScreen::Player() const
{
	return Cast<AWarPlayerController>(GetOwningPlayerController());
}

int32 AWarScreen::Side() const
{
	return Player() ? Player()->Side : War::Neutral;
}

AWarCameraPawn* AWarScreen::Eye() const
{
	return Player() ? Cast<AWarCameraPawn>(Player()->GetPawn()) : nullptr;
}

TArray<UWarBody*> AWarScreen::Selection() const
{
	TArray<UWarBody*> Bodies;
	if (const AWarPlayerController* Mine = Player())
	{
		for (const TWeakObjectPtr<UWarBody>& Each : Mine->Selection())
		{
			if (Each.IsValid() && Each->IsAlive())
			{
				Bodies.Add(Each.Get());
			}
		}
	}
	return Bodies;
}

void AWarScreen::BeginPlay()
{
	Super::BeginPlay();
	const FWarCatalog& Catalog = FWarCatalog::Get();
	AllLevels = WarHud::Levels();
	bShowFull = Catalog.Number(TEXT("hp-bar-visibility"), TEXT("show-at-full")) != 0.0;
	if (const FWarTable* Table = Catalog.Table(TEXT("game-speed"), TEXT("speeds")))
	{
		for (const TArray<FString>& Row : Table->Rows)
		{
			AllSpeeds.Add({Row[0], float(Table->At(Row[0]))});
			if (AllSpeeds.Last().Factor == 1.f)
			{
				NowSpeed = AllSpeeds.Num() - 1;
			}
		}
	}
	if (!FApp::IsUnattended())
	{
		GConfig->GetBool(TEXT("Warlords"), TEXT("HeroRadius"), bRadius, GGameUserSettingsIni);
	}
	AWarPlayerController* Mine = Player();
	if (!Mine)
	{
		return;
	}
	AddTickPrerequisiteActor(Mine); // it reads the mouse first
	Mine->OnSelection.AddUObject(this, &AWarScreen::Refresh);
	Mine->OnRefused.AddUObject(this, &AWarScreen::Warn);
	Mine->OnOrdered.AddWeakLambda(this, [this](const FWarOrder& Order)
	{
		// What is done on the spot has no place to show.
		if (Order.Target || (Order.Kind != EWarOrder::Hold && Order.Kind != EWarOrder::Cast && Order.Kind != EWarOrder::Convert))
		{
			Marks.Add({Order.Kind, Order.Place, Order.Target.Get(), GetWorld()->GetRealTimeSeconds()});
		}
	});
	GetWorld()->GetSubsystem<UWarBuildings>()->OnTold.AddUObject(this, &AWarScreen::Hear);
	GetWorld()->GetSubsystem<UWarItems>()->OnShow.AddUObject(this, &AWarScreen::ShowItems);
	GetWorld()->GetSubsystem<UWarVoices>()->Listen(*Mine);
	GetWorld()->GetSubsystem<UWarMusic>()->Listen(*Mine);
	GetWorld()->GetSubsystem<UWarClash>()->Listen(*Mine);
	if (UGameViewportClient* Viewport = GetWorld()->GetGameViewport(); Viewport && Mine->IsLocalController())
	{
		Drawings = FWarScreenArt::Load(Pictures);
		SAssignNew(Widget, SWarScreen).Screen(this);
		Viewport->AddViewportWidgetContent(Widget.ToSharedRef(), 5);
		// The mouse belongs to the buttons too, and stays seen while it drags a box.
		FInputModeGameAndUI Both;
		Both.SetHideCursorDuringCapture(false);
		Mine->SetInputMode(Both);
	}
	Refresh();
}

void AWarScreen::EndPlay(const EEndPlayReason::Type Reason)
{
	UGameViewportClient* Viewport = GetWorld()->GetGameViewport();
	if (Viewport && Widget)
	{
		Viewport->RemoveViewportWidgetContent(Widget.ToSharedRef());
	}
	Widget.Reset();
	Super::EndPlay(Reason);
}

void AWarScreen::Tick(float DeltaTime)
{
	WAR_TIME(Screen);
	Super::Tick(DeltaTime);
	AWarPlayerController* Mine = Player();
	if (!Mine)
	{
		return;
	}
	if (UGameViewportClient* Viewport = GetWorld()->GetGameViewport(); Viewport && Mine->IsLocalController())
	{
		// The map of the campaign covers all of it. The viewport outlives this world, so it is said in every frame.
		Viewport->bDisableWorldRendering = Campaign().IsOpen();
	}
	ReadKeys();
	ReadRally();
	const double Now = GetWorld()->GetRealTimeSeconds();
	if (Now >= RefreshAt)
	{
		RefreshAt = Now + RefreshEvery;
		Refresh();
	}
	if (Now >= LookAt)
	{
		LookAt = Now + LookEvery;
		LookAtMatch();
	}
	if (Widget)
	{
		MeasureFrame();
		if (!Picture && GetWorld()->GetTimeSeconds() > PictureAfter)
		{
			Map.Half = Eye() ? Eye()->Bounds + 1000.f : Map.Half;
			Picture = FWarScreenArt::TakeMap(*GetWorld(), Map);
		}
	}
	Mine->CurrentMouseCursor = Aiming.IsNone() ? EMouseCursor::Default : EMouseCursor::Crosshairs;
	bHadMode = Mine->HasMode();
}

void AWarScreen::LookAtMatch()
{
	for (const FWarMessages::FEntry& Each : Watch.Look(*Match(), Side()))
	{
		Post(Each);
	}
	Ended = WarHud::End(*Match(), Side());
	if (Ended != WarHud::EEnd::None)
	{
		Grown = WarHud::Growth(*GetWorld()->GetSubsystem<UWarHeroes>(), MagicPage);
		Comrades.Show(Grown, *GetWorld()->GetSubsystem<UWarVeterans>());
	}
	if (Ended != WarHud::EEnd::None && !bWatchOn)
	{
		CloseDialog();
		Player()->EndMode();
	}
}

void AWarScreen::Refresh()
{
	const UWarMatch& Now = *Match();
	if (Drawings && Now.Side(Side()))
	{
		Drawings->Wear(Now.Side(Side())->Race, Pictures);
	}
	const TArray<UWarBody*> Chosen = Selection();
	NowPanel = WarHud::Panel(Now, Side(), Chosen);
	NowButtons = WarHud::Grid(Now, Side(), Chosen);
	const auto Has = [&](FName Id) { return NowButtons.ContainsByPredicate([&](const FWarButton& Each) { return Each.Id == Id; }); };
	const UWarBuilding* Building = WarHud::Building(Side(), Chosen);
	NowCards.Reset();
	switch (NowDialog)
	{
	case EWarDialog::Buildings:
	case EWarDialog::Walls:
		if (Has(TEXT("build")))
		{
			NowCards = WarHud::Buildings(Now, Side(), NowDialog == EWarDialog::Walls);
		}
		break;
	case EWarDialog::Produce:
		if (Building && Building == DialogOf && Has(TEXT("produce")))
		{
			NowCards = WarHud::Products(Now, *Building);
		}
		break;
	case EWarDialog::Trade:
		if (Building && Building == DialogOf && Has(TEXT("trade")))
		{
			if (!Trading)
			{
				Trading = WarHud::UsualTrade(*Now.Side(Side()));
			}
			NowCards = WarHud::Trade(Now, *Building, *Trading);
		}
		break;
	case EWarDialog::Spells: NowCards = WarHud::Spells(Now, TArray<UWarBody*>(WarHud::Units(Side(), Chosen)), SpellPage); break;
	case EWarDialog::Items:
	{
		// The one that opened by itself goes when he goes; his letters are those of orders too.
		const UWarItems& Items = *GetWorld()->GetSubsystem<UWarItems>();
		const UWarUnit* Who = Now.Hero(Side());
		const bool bGone = bChestPage && !Items.Beside(Side()) && !Items.Offered(Side()) && Who && Who->Now();
		NowCards = bGone ? TArray<FWarButton>() : WarHud::Items(Now, Side());
		break;
	}
	case EWarDialog::Formations: NowCards = WarHud::Formations(Side(), Chosen); break;
	case EWarDialog::Stances: NowCards = NowPanel.bHasStance ? WarHud::Stances(WarHud::WithStance(Side(), Chosen)) : TArray<FWarButton>(); break;
	default: break;
	}
	if (NowCards.IsEmpty())
	{
		NowDialog = EWarDialog::None;
	}
	Idle = 0;
	Converters.Reset();
	const UWarEconomy& Rules = *GetWorld()->GetSubsystem<UWarEconomy>();
	OwnHero.Reset();
	for (UWarBody* Body : Now.Bodies())
	{
		if (IsValid(Body) && Body->IsAlive() && Body->GetSide() == Side())
		{
			Idle += WarHud::IsIdleBuilder(*Body);
			if (Rules.CanConvert(*Body))
			{
				Converters.Add(Body);
			}
			if (!OwnHero.IsValid() && WarHud::IsHero(*Body))
			{
				OwnHero = Cast<UWarUnit>(Body);
			}
		}
	}
	LookForRings();
	if (OwnHero.IsValid())
	{
		NowHero = WarHud::Hero(Now, *OwnHero);
	}
	else if (!NowHero.Name.IsEmpty())
	{
		NowHero.bFallen = true;
		NowHero.Hits = NowHero.Mana = 0.f;
		NowHero.Doing = TEXT("Fallen");
	}
	for (int32 Slot = 1; Slot <= FWarGroups::Slots; ++Slot)
	{
		NowGroups[Slot] = Saved.Tile(Slot, Chosen);
	}
	if (InHand.bThere)
	{
		Aimed();
	}
	LookForWallPlaces();
	ShowInHand();
}

void AWarScreen::Aimed()
{
	const UWarWalls& Walls = *GetWorld()->GetSubsystem<UWarWalls>();
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(InHand.Type);
	InHand.Turns = Plan.bGate ? Walls.GateTurns(Side(), InHand.Type, InHand.Mouse, InHand.Wanted) : InHand.Wanted;
	InHand.At = Works().Snap(InHand.Type, InHand.Mouse, InHand.Turns);
	InHand.bThere = true;
	InHand.Line.Reset();
	if (!InHand.bLine)
	{
		InHand.Why = Works().WhyNotPlace(Side(), InHand.Type, InHand.At, InHand.Turns);
		return;
	}
	int32 New = 0;
	InHand.Why = TEXT("The wall stands there already");
	for (const FVector& Each : UWarWalls::Line(InHand.From, InHand.At, InHand.Bend))
	{
		const bool bStands = Walls.Stands(Side(), InHand.Type, Each);
		const FString Why = bStands ? FString() : Walls.WhyNotPiece(Side(), InHand.Type, Each);
		InHand.Line.Add({Each, Why.IsEmpty(), bStands});
		New += Why.IsEmpty() && !bStands;
		InHand.Why = Why.IsEmpty() ? InHand.Why : Why;
	}
	if (New)
	{
		InHand.Why.Reset(); // what has no place is left out
		FWarCost All = Works().Price(Side(), Plan.At(1).Cost);
		for (int32 Kind = 0; Kind < War::Resources; ++Kind) { All[EWarResource(Kind)] *= New; }
		Hint = FString::Printf(TEXT("%s: %d pieces, %s. Click builds, R: corner or aslant, Shift: on from there"), *WarHud::NameOf(InHand.Type), New, *WarHud::PriceText(All));
	}
}

void AWarScreen::LookForWallPlaces()
{
	OnWall.Reset();
	const TArray<UWarBody*> Chosen = Selection();
	const UWarBuilding* Wall = WarHud::Building(Side(), Chosen);
	if (!Wall && Player() && !Player()->HasMode() && WarHud::Units(Side(), Chosen).ContainsByPredicate([](const UWarUnit* Each) { return UWarWallShooters::IsShooter(*Each); }))
	{
		FVector2D Mouse;
		UWarBody* Body = nullptr;
		FVector Ground;
		if (Player()->GetMousePosition(Mouse.X, Mouse.Y) && Player()->Under(Mouse, Body, Ground))
		{
			const UWarUnit* Up = Cast<UWarUnit>(Body);
			Wall = Cast<UWarBuilding>(Up ? Up->Upon() : Body);
			Wall = Wall && Wall->GetSide() == Side() ? Wall : nullptr;
		}
	}
	if (Wall)
	{
		OnWall = GetWorld()->GetSubsystem<UWarWallShooters>()->Places(*Wall);
	}
}

void AWarScreen::ShowInHand()
{
	const int32 Percent = War::BuildPercent();
	if (HandModel && (!InHand.bThere || HandType != InHand.Type || HandPercent != Percent))
	{
		HandModel->Destroy();
		HandModel = nullptr;
		HandType = NAME_None;
	}
	if (!InHand.bThere)
	{
		HandType = NAME_None;
		return;
	}
	const bool bFree = InHand.Why.IsEmpty();
	if (HandType != InHand.Type)
	{
		HandType = InHand.Type; // asked for once, also when there is none
		HandPercent = Percent;
		const AWarSide* Mine = Match()->Side(Side());
		HandModel = WarBuildingLook::InHand(*GetWorld(), InHand.Type, Mine ? Mine->Colour : FLinearColor::Gray);
		bHandFree = !bFree;
	}
	if (!HandModel)
	{
		return;
	}
	if (bHandFree != bFree)
	{
		bHandFree = bFree;
		WarBuildingLook::ShowFree(*HandModel, bFree);
	}
	HandModel->SetActorLocationAndRotation(InHand.At, FRotator(0.f, 45.f * InHand.Turns, 0.f));
}

const UWarBuildings& AWarScreen::Works() const
{
	return *GetWorld()->GetSubsystem<UWarBuildings>();
}

void AWarScreen::Hear(int32 To, const FString& Text)
{
	if (To == Side())
	{
		Post({Text});
		Warn(Text);
	}
}

void AWarScreen::Post(const FWarMessages::FEntry& Entry)
{
	News.Post(Entry);
	NewsAt = GetWorld()->GetRealTimeSeconds();
}

double AWarScreen::NewsAge() const
{
	return GetWorld()->GetRealTimeSeconds() - NewsAt;
}

int32 AWarScreen::FreeSlot() const
{
	for (int32 Slot = 1; Slot <= FWarGroups::Slots; ++Slot)
	{
		if (!NowGroups[Slot].Count)
		{
			return Slot;
		}
	}
	return 0;
}

bool AWarScreen::Seen(FName Id, FVector2D& At) const
{
	return Widget && Widget->Find(Id, At);
}

void AWarScreen::Warn(const FString& Why)
{
	Warning = Why;
	WarnedAt = GetWorld()->GetRealTimeSeconds();
}

bool AWarScreen::IsWarning() const
{
	return !InHand.Why.IsEmpty() || IsRefused();
}

bool AWarScreen::IsRefused() const
{
	return !Warning.IsEmpty() && GetWorld()->GetRealTimeSeconds() - WarnedAt < WarningLasts;
}

FString AWarScreen::Status() const
{
	if (IsRefused())
	{
		return Warning;
	}
	if (Player() && Player()->HasMode())
	{
		return InHand.Type.IsNone() || InHand.Why.IsEmpty() ? Hint : InHand.Why;
	}
	return FString();
}

namespace
{
	struct FPage
	{
		EWarDialog Dialog;
		const TCHAR* Button;
		const TCHAR* Name; // null for that of the building
	};
	constexpr FPage Pages[] = {{EWarDialog::Buildings, TEXT("build"), TEXT("Build")}, {EWarDialog::Walls, TEXT("walls"), TEXT("Walls")}, {EWarDialog::Spells, TEXT("spells"), TEXT("Magic")},
		{EWarDialog::Produce, TEXT("produce"), nullptr}, {EWarDialog::Trade, TEXT("trade"), TEXT("Trade")}, {EWarDialog::Stances, TEXT("attitudes"), TEXT("Attitude")},
		{EWarDialog::Formations, TEXT("formation"), TEXT("Formation")}};

	/** No page among the others: it has one alone. */
	bool StandsAlone(EWarDialog Dialog) { return Dialog == EWarDialog::Stances || Dialog == EWarDialog::Formations || Dialog == EWarDialog::Items; }
}

TArray<FWarTab> AWarScreen::Tabs() const
{
	TArray<FWarTab> Found;
	if (NowDialog == EWarDialog::Items) { Found.Add({TEXT("items"), TEXT("Items"), TEXT("O"), true}); } // it has no button among the orders
	for (const FPage& Page : Pages)
	{
		const FWarButton* Button = NowButtons.FindByPredicate([&](const FWarButton& Each) { return Each.Id == Page.Button; });
		if (NowDialog != EWarDialog::None && Button && (Page.Dialog == NowDialog || (!StandsAlone(Page.Dialog) && !StandsAlone(NowDialog))))
		{
			const TPair<FString, FString>* Level = NowPanel.Lines.FindByPredicate([](const auto& Each) { return Each.Key == TEXT("Level"); });
			const int32 Number = Level ? FCString::Atoi(*Level->Value) : 0;
			Found.Add({Button->Id, Page.Name ? FString(Page.Name) : Number ? FString::Printf(TEXT("%s, level %d"), *NowPanel.Title, Number) : NowPanel.Title, Button->KeyText(), Page.Dialog == NowDialog});
		}
	}
	return Found;
}

bool AWarScreen::IsLit(const FWarButton& Button) const
{
	const FPage* Page = MakeArrayView(Pages).FindByPredicate([&](const FPage& Each) { return Button.Id == Each.Button; });
	return Button.bOn || (!Aiming.IsNone() && Button.Id == Aiming) || (Page && Page->Dialog == NowDialog);
}

void AWarScreen::CloseDialog()
{
	NowDialog = EWarDialog::None;
	NowCards.Reset();
}

void AWarScreen::SetStance(EWarStance Stance)
{
	FWarCommand Command;
	Command.Verb = TEXT("stance");
	Command.What = FName(StaticEnum<EWarStance>()->GetNameStringByValue(int64(Stance)));
	Command.Units.Append(WarHud::WithStance(Side(), Selection()));
	if (!Command.Units.IsEmpty())
	{
		Player()->Command(Command);
		Refresh();
	}
}

void AWarScreen::SetFormation(FName Formation)
{
	FWarCommand Command;
	Command.Verb = TEXT("formation");
	Command.What = Formation;
	Command.Units.Append(WarHud::Units(Side(), Selection()));
	if (!Command.Units.IsEmpty())
	{
		Player()->Command(Command);
		Refresh();
	}
}

void AWarScreen::Open(EWarDialog Which)
{
	NowDialog = NowDialog == Which ? EWarDialog::None : Which;
	bSheet = false; // it lies where the page comes
	DialogOf = WarHud::Building(Side(), Selection());
	Refresh();
}

bool AWarScreen::PressKey(const FKey& Key, bool bCtrl, bool bShift)
{
	AWarPlayerController* Mine = Player();
	if (!Mine)
	{
		return false;
	}
	if (ShowsEnd())
	{
		if (const FWarButton* Button = Grown.On(Key))
		{
			Raise(Button->Id);
			return true;
		}
		if (Key == EKeys::Enter)
		{
			AfterEnd();
		}
		return Key == EKeys::Enter;
	}
	if (Key == EKeys::Escape || Key == EKeys::F12)
	{
		if (bMenu)
		{
			OpenMenu(false);
		}
		else if (Key == EKeys::Escape && bSound)
		{
			OpenSound(false);
		}
		else if (Key == EKeys::Escape && Campaign().IsOpen())
		{
			Campaign().Close();
		}
		else if (Key == EKeys::Escape && Start().ShowsSetup())
		{
			Start().OpenSetup(false);
		}
		else if (Key == EKeys::Escape && bSheet)
		{
			OpenSheet(false);
		}
		else if (Key == EKeys::Escape && NowDialog != EWarDialog::None)
		{
			CloseDialog();
		}
		else if (Key == EKeys::Escape && (bHadMode || Mine->HasMode()))
		{
			Mine->EndMode();
		}
		else if (Key == EKeys::Escape && bTry)
		{
			OpenTry(false);
		}
		else if (Key == EKeys::Escape && IsBenchOpen())
		{
			OpenBench(false);
		}
		else
		{
			OpenMenu(true);
		}
		return true;
	}
	if (Key == EKeys::F9) { OpenSound(!IsSoundOpen()); return true; }
	if (bMenu)
	{
		if (IsTest() && (Key == EKeys::One || Key == EKeys::Two || Key == EKeys::G))
		{
			if (Key == EKeys::G) ToggleTestFog();
			else GiveTestUnit(Key == EKeys::One ? Side() : 3 - Side());
			return true;
		}
		const int32 Cheat = CheatOf(Key);
		if (IsTest() && Cheat != INDEX_NONE)
		{
			SwitchCheat(EWarCheat(Cheat));
			return true;
		}
		return false;
	}
	if (bSound && PressSoundKey(Key))
	{
		return true;
	}
	if (Campaign().IsOpen())
	{
		return PressCampaignKey(Key);
	}
	if (Start().IsAsking())
	{
		return PressStartKey(Key, bShift);
	}
	if (AsksLevel())
	{
		const FWarButton* Level = AllLevels.FindByPredicate([&](const FWarButton& Each) { return Key == EKeys::Enter ? Each.Id == LastLevel() : Each.Key == Key; });
		if (Level)
		{
			ChooseLevel(Level->Id);
		}
		return Level != nullptr;
	}
	if (Bench().IsOn() && PressBenchKey(Key, bCtrl, bShift)) { return true; }
	if (Key == EKeys::F10) { OpenTry(!bTry); return true; }
	if (Key == EKeys::F8) { ShowRanges(!bRanges); return true; }
	if (bTry)
	{
		if (Key == EKeys::F7) { NextCamera(); return true; }
		if (Key == EKeys::F6) { SetTime(EWarTime((int32(Weather().Time()) + 1) % int32(EWarTime::Count))); return true; }
		if (Key == EKeys::F5) { SetSky(EWarSky((int32(Weather().Sky()) + 1) % int32(EWarSky::Count))); return true; }
		if (Key == EKeys::Hyphen || Key == EKeys::Subtract) { SetBuildPercent(War::BuildPercent() - PercentStep); return true; }
		if (Key == EKeys::Equals || Key == EKeys::Add) { SetBuildPercent(War::BuildPercent() + PercentStep); return true; }
		if (Key == EKeys::Zero) { SetBuildPercent(100); return true; }
	}
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(Digits); ++Index)
	{
		if (Key == Digits[Index])
		{
			bCtrl || bShift ? SaveGroup(Index + 1, bShift) : RecallGroup(Index + 1);
			return true;
		}
	}
	if (!InHand.Type.IsNone() && Key == EKeys::R)
	{
		if (InHand.bLine)
		{
			InHand.Bend = (InHand.Bend + 1) % UWarWalls::Bends;
		}
		else
		{
			// A gate stands along the grid only.
			InHand.Wanted = (InHand.Wanted + (FWarBuildingPlan::Of(InHand.Type).bGate ? 2 : 1)) % 8;
			InHand.Turns = InHand.Wanted;
		}
		Refresh();
		return true;
	}
	Refresh();
	if (Key == EKeys::O && !bCtrl && IsItemsOpen()) // before the Unload of a building
	{
		OpenItems(false);
		return true;
	}
	const auto WithKey = [&](const FWarButton& Each) { return Each.Key == Key && Each.bCtrl == bCtrl; };
	if (NowDialog != EWarDialog::None && Key.ToString().Len() == 1)
	{
		// On a page the letters belong to its cards first, and Ctrl repeats a unit or drops an item.
		const FWarButton* Card = !bCtrl || NowDialog == EWarDialog::Produce || NowDialog == EWarDialog::Items ? NowCards.FindByPredicate([&](const FWarButton& Each) { return Each.Key == Key; }) : nullptr;
		const FWarButton* Button = NowButtons.FindByPredicate(WithKey);
		if (Card)
		{
			Pick(FName(Card->Id), bCtrl, bShift);
		}
		else if (Button && Button->Id != TEXT("destroy")) // a wrong letter must not tear a building down
		{
			Press(FName(Button->Id), bShift);
		}
		else if (Key == EKeys::I && !bCtrl)
		{
			OpenSheet(true);
		}
		else if (Key == EKeys::O && !bCtrl)
		{
			OpenItems(!IsItemsOpen());
		}
		return true;
	}
	if (const FWarButton* Button = NowButtons.FindByPredicate(WithKey))
	{
		Press(FName(Button->Id), bShift);
		return true;
	}
	if (Key == EKeys::F && !bCtrl && WarHud::Units(Side(), Selection()).Num() > 1) { Player()->EndMode(); Open(EWarDialog::Formations); return true; } // when its button has no room
	if (NowPanel.bHasStance && !bCtrl) // the same
	{
		if (Key == EKeys::V) { SetStance(EWarStance::Aggressive); return true; }
		if (Key == EKeys::D) { SetStance(EWarStance::Defensive); return true; }
	}
	if (Key == EKeys::I && !bCtrl) { OpenSheet(!bSheet); return true; }
	if (Key == EKeys::O && !bCtrl) { OpenItems(true); return true; }
	if (Key == EKeys::H && !bCtrl) { SelectHero(); return true; }
	if (Key == EKeys::R && !bCtrl) { ShowRadius(!bRadius); return true; } // as in WBC2
	if (Key == EKeys::Period) { SelectIdleBuilder(); return true; }
	if (Key == EKeys::Tab) { SelectProducer(); return true; }
	if (Key == EKeys::SpaceBar) { LastMessage(); return true; }
	if (Key == EKeys::Delete) { bCtrl ? EmptyQueue() : CancelQueued(NowPanel.Queue.Num() - 1); return true; }
	return false;
}

void AWarScreen::ReadKeys()
{
	static const TArray<FKey> Watched = []
	{
		TArray<FKey> Keys = {EKeys::Escape, EKeys::F12, EKeys::Enter, EKeys::Period, EKeys::Tab, EKeys::SpaceBar, EKeys::Delete, EKeys::Up, EKeys::Down,
			EKeys::F1, EKeys::PageUp, EKeys::PageDown, EKeys::Home, EKeys::End, EKeys::Insert, EKeys::BackSpace,
			EKeys::F2, EKeys::F3, EKeys::F4, EKeys::F5, EKeys::F6, EKeys::F7, EKeys::F8, EKeys::F9, EKeys::F10, EKeys::Left, EKeys::Right, EKeys::Hyphen, EKeys::Subtract, EKeys::Equals, EKeys::Add, EKeys::Zero,
			EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine};
		for (TCHAR Letter = 'A'; Letter <= 'Z'; ++Letter)
		{
			Keys.Add(FKey(FName(1, &Letter)));
		}
		return Keys;
	}();
	const AWarPlayerController* Mine = Player();
	const bool bAlt = Mine->IsInputKeyDown(EKeys::LeftAlt) || Mine->IsInputKeyDown(EKeys::RightAlt);
	const bool bCtrl = Mine->IsInputKeyDown(EKeys::LeftControl) || Mine->IsInputKeyDown(EKeys::RightControl);
	const bool bShift = Mine->IsInputKeyDown(EKeys::LeftShift) || Mine->IsInputKeyDown(EKeys::RightShift);
	for (const FKey& Key : Watched)
	{
		if (!bAlt && Mine->WasInputKeyJustPressed(Key))
		{
			PressKey(Key, bCtrl, bShift);
		}
	}
}

void AWarScreen::ReadRally()
{
	AWarPlayerController* Mine = Player();
	UWarBuilding* Building = WarHud::Building(Side(), Selection());
	FVector2D Mouse;
	if (!Building || bHadMode || bMenu || !Mine->WasInputKeyJustPressed(EKeys::RightMouseButton) || !Mine->GetMousePosition(Mouse.X, Mouse.Y)
		|| !NowButtons.ContainsByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("rally"); }))
	{
		return;
	}
	UWarBody* Body = nullptr;
	FVector At;
	if (Mine->Under(Mouse, Body, At))
	{
		Ask(TEXT("rally"), Building, NAME_None, Body ? Body->Place() : At);
	}
}

void AWarScreen::Press(FName Id, bool bQueue)
{
	if (bMenu || ShowsEnd())
	{
		return;
	}
	Refresh();
	const FWarButton* Button = NowButtons.FindByPredicate([&](const FWarButton& Each) { return Each.Id == Id; });
	if (!Button)
	{
		return;
	}
	if (!Button->Why.IsEmpty())
	{
		Warn(Button->Why);
		return;
	}
	if (Id == TEXT("aggressive")) { SetStance(EWarStance::Aggressive); return; }
	if (Id == TEXT("defensive")) { SetStance(EWarStance::Defensive); return; }
	if (Id == TEXT("destroy")) { Destroy(); return; }
	Player()->EndMode();
	UWarBuilding* Building = WarHud::Building(Side(), Selection());
	const FString Text = Button->Name + TEXT(": ") + Button->Text + TEXT(". A right click ends it");
	if (Id == TEXT("build")) { Open(EWarDialog::Buildings); }
	else if (Id == TEXT("walls")) { Open(EWarDialog::Walls); }
	else if (Id == TEXT("produce")) { Open(EWarDialog::Produce); }
	else if (Id == TEXT("spells")) { SpellPage = 0; Open(EWarDialog::Spells); }
	else if (Id == TEXT("trade")) { Open(EWarDialog::Trade); }
	else if (Id == TEXT("attitudes")) { Open(EWarDialog::Stances); }
	else if (Id == TEXT("formation")) { Open(EWarDialog::Formations); }
	else if (Id == TEXT("hold")) { Order(EWarOrder::Hold, nullptr, WarHud::Units(Side(), Selection())[0]->Place(), bQueue); }
	else if (Building && (Id == TEXT("convert") || Id == TEXT("stop-converting") || Id == TEXT("leave") || Id == TEXT("unload") || Id == TEXT("lock"))) { Ask(Id, Building); }
	else if (Building && UWarBuildings::CallsOf(Building->Type).Contains(Id)) { Ask(TEXT("power"), Building, Id); }
	else if (Id == TEXT("repair-building") || Id == TEXT("repair-fast")) { Ask(TEXT("repair"), Building, NAME_None, FVector::ZeroVector, Id == TEXT("repair-fast")); }
	else if (Id == TEXT("convert"))
	{
		// Only who has something to take; one who is at it already would begin anew, and the others go on with what they do.
		const UWarEconomy& Rules = *GetWorld()->GetSubsystem<UWarEconomy>();
		TArray<UWarUnit*> Takers = WarHud::Units(Side(), Selection());
		Takers.RemoveAll([&](const UWarUnit* Unit) { return !Rules.CanConvert(*Unit) || (!bQueue && (Unit->IsConverting() || Rules.InReach(*Unit).IsEmpty())); });
		if (!Takers.IsEmpty())
		{
			FWarOrder Wanted;
			Wanted.Kind = EWarOrder::Convert;
			Wanted.Place = Takers[0]->Place();
			Player()->Order(Takers, Wanted, bQueue);
		}
	}
	else if (Id == TEXT("stop") || Id == TEXT("brew"))
	{
		FWarCommand Command;
		Command.Verb = Id;
		Command.Units.Append(Player()->SelectedUnits());
		Player()->Command(Command);
	}
	else { Aim(Id, Text); }
	Refresh();
}

void AWarScreen::Aim(FName Button, const FString& Text)
{
	CloseDialog();
	const TWeakObjectPtr<AWarScreen> Self(this);
	Player()->SetMode({
		[Self](UWarBody* Target, const FVector& Place, bool bQueue) { return !Self.IsValid() || Self->Click(Target, Place, bQueue); },
		nullptr,
		[Self]
		{
			if (Self.IsValid())
			{
				Self->Aiming = NAME_None;
			}
		}});
	Aiming = Button;
	Hint = Text;
}

void AWarScreen::Pick(FName Id, bool bRepeat, bool bQueue)
{
	const FWarButton* Card = NowCards.FindByPredicate([&](const FWarButton& Each) { return Each.Id == Id; });
	if (!Card)
	{
		return;
	}
	if (bRepeat && NowDialog != EWarDialog::Items)
	{
		if (NowDialog == EWarDialog::Produce && FWarCatalog::Get().Unit(Id))
		{
			Ask(TEXT("train"), WarHud::Building(Side(), Selection()), Id, FVector::ZeroVector, 1);
			Refresh();
		}
		return;
	}
	if (!Card->Why.IsEmpty())
	{
		Warn(Card->Why);
		return;
	}
	if (NowDialog == EWarDialog::Items)
	{
		PickItem(Id, bRepeat);
		return;
	}
	if (NowDialog == EWarDialog::Trade)
	{
		PickTrade(Id);
		return;
	}
	if (NowDialog == EWarDialog::Formations)
	{
		SetFormation(Id);
		CloseDialog();
		return;
	}
	if (NowDialog == EWarDialog::Stances)
	{
		SetStance(EWarStance(StaticEnum<EWarStance>()->GetValueByNameString(Id.ToString())));
		CloseDialog();
		return;
	}
	if (NowDialog == EWarDialog::Spells)
	{
		if (Id == WarHud::MoreSpells())
		{
			++SpellPage;
			Refresh();
			return;
		}
		FWarOrder Cast;
		Cast.Kind = EWarOrder::Cast;
		Cast.What = Id;
		Player()->Order(TArray<UWarUnit*>{WarHud::Caster(*Match(), Selection(), Id)}, Cast, bQueue);
		CloseDialog();
		return;
	}
	if (NowDialog != EWarDialog::Produce)
	{
		Place(Id);
		return;
	}
	if (Id == TEXT("upgrade"))
	{
		Ask(TEXT("upgrade"), WarHud::Building(Side(), Selection()));
		Refresh();
		return;
	}
	Ask(FWarCatalog::Get().Unit(Id) ? TEXT("train") : TEXT("research"), WarHud::Building(Side(), Selection()), Id);
	Refresh();
}

void AWarScreen::PickTrade(FName Card)
{
	if (Card == TEXT("trade"))
	{
		FWarCommand Command;
		Command.Verb = Card;
		Command.Subject = WarHud::Building(Side(), Selection());
		Command.What = War::Name(Trading->From);
		Command.For = War::Name(Trading->For);
		Command.Number = Trading->Amount;
		Player()->Command(Command);
		Refresh();
		return;
	}
	const FString Id = Card.ToString();
	for (int32 Index = 0; Index < War::Resources; ++Index)
	{
		const EWarResource Kind = EWarResource(Index);
		const bool bFrom = Id == FString(TEXT("from-")) + War::Name(Kind);
		if (bFrom || Id == FString(TEXT("for-")) + War::Name(Kind))
		{
			EWarResource& This = bFrom ? Trading->From : Trading->For;
			EWarResource& Other = bFrom ? Trading->For : Trading->From;
			Other = Other == Kind ? This : Other; // one for itself turns them round
			This = Kind;
		}
	}
	if (Id.StartsWith(TEXT("amount-")))
	{
		Trading->Amount = FCString::Atoi(*Id.RightChop(7));
	}
	Refresh();
}

void AWarScreen::Place(FName Type)
{
	CloseDialog();
	const TWeakObjectPtr<AWarScreen> Self(this);
	Player()->SetMode({
		[Self](UWarBody* Target, const FVector& Place, bool bQueue) { return !Self.IsValid() || Self->Click(Target, Place, bQueue); },
		[Self](const FVector& Place)
		{
			if (Self.IsValid())
			{
				Self->Hover(Place);
			}
		},
		[Self]
		{
			if (Self.IsValid())
			{
				Self->InHand = FWarPlacing();
				Self->ShowInHand();
			}
		}});
	InHand.Type = Type;
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Type);
	Hint = WarHud::NameOf(Type) + (Plan.Wall.IsNone() || Plan.bGate ? TEXT(": click where it goes. R turns, Shift: more, right click: end")
		: TEXT(": click for one piece; Shift and a click begin a line, the next click ends it"));
}

void AWarScreen::Hover(const FVector& Place)
{
	if (InHand.Type.IsNone())
	{
		return;
	}
	InHand.Mouse = Place;
	if (!InHand.bThere || !FVector2D(InHand.At).Equals(FVector2D(Works().Snap(InHand.Type, Place, InHand.Turns))))
	{
		Aimed();
		ShowInHand();
	}
}

bool AWarScreen::Click(UWarBody* Target, const FVector& Place, bool bQueue)
{
	const TArray<UWarBody*> Chosen = Selection();
	if (!InHand.Type.IsNone())
	{
		FWarCommand Command;
		for (UWarUnit* Unit : WarHud::Units(Side(), Chosen))
		{
			if (Unit->Has(TEXT("builder")))
			{
				Command.Units.Add(Unit);
			}
		}
		if (Command.Units.IsEmpty())
		{
			Warn(TEXT("No builder is selected"));
			return true;
		}
		InHand.Mouse = Place;
		Aimed();
		const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(InHand.Type);
		if (!InHand.Why.IsEmpty() && (InHand.bLine || !bQueue || !GetWorld()->GetSubsystem<UWarWalls>()->Stands(Side(), InHand.Type, InHand.At)))
		{
			Warn(InHand.Why);
			return false;
		}
		// Shift and a click begin a wall; it follows the mouse to the next click.
		const bool bWall = !Plan.Wall.IsNone() && !Plan.bGate && !(InHand.Turns & 1);
		if (bWall && !InHand.bLine && bQueue)
		{
			InHand.bLine = true;
			InHand.From = InHand.At;
			Aimed();
			return false;
		}
		Command.Verb = InHand.bLine ? TEXT("wall") : TEXT("place");
		Command.What = InHand.Type;
		Command.Place = InHand.bLine ? InHand.From : InHand.At;
		Command.To = InHand.At;
		Command.Number = InHand.bLine ? InHand.Bend : InHand.Turns;
		Command.bQueue = bQueue;
		Player()->Command(Command);
		InHand.From = InHand.At; // with Shift the next part goes on from here
		return !bQueue;
	}
	const bool bOwn = Target && Target->GetSide() == Side();
	if (Aiming == TEXT("attack"))
	{
		const bool bVictim = Target && !bOwn;
		Order(bVictim ? EWarOrder::Attack : EWarOrder::AttackMove, bVictim ? Target : nullptr, Place, bQueue);
	}
	else if (Aiming == TEXT("patrol"))
	{
		Order(EWarOrder::Patrol, nullptr, Place, bQueue);
	}
	else if (Aiming == TEXT("guard"))
	{
		if (!bOwn)
		{
			Warn(TEXT("Choose an own unit or building"));
			return false;
		}
		Order(EWarOrder::Guard, Target, Place, bQueue);
	}
	else if (Aiming == TEXT("repair"))
	{
		const UWarBuilding* Building = Cast<UWarBuilding>(Target);
		const bool bSite = Building && !Building->IsFinished();
		if (!bOwn || Target->IsA<UWarUnit>() || (!bSite && Target->Hits >= Target->MaxHits))
		{
			Warn(TEXT("Choose a damaged building of your own"));
			return false;
		}
		if (const FString Never = UWarBuildings::NeverRepairs(Player()->GetWorld()->GetSubsystem<UWarMatch>()->Side(Side())->Race); !bSite && !Never.IsEmpty())
		{
			Warn(Never);
			return false;
		}
		Order(bSite ? EWarOrder::Build : EWarOrder::Repair, Target, Place, bQueue);
	}
	else if (Aiming == TEXT("rally"))
	{
		if (UWarBuilding* Building = WarHud::Building(Side(), Chosen))
		{
			Ask(TEXT("rally"), Building, NAME_None, Place);
		}
		return true;
	}
	return !bQueue;
}

void AWarScreen::Order(EWarOrder Kind, UWarBody* Target, const FVector& Place, bool bQueue)
{
	FWarOrder Wanted;
	Wanted.Kind = Kind;
	Wanted.Target = Target;
	Wanted.Place = Target ? Target->Place() : Place;
	Player()->Order(Wanted, bQueue);
}

void AWarScreen::Ask(FName Verb, UWarBody* Subject, FName What, const FVector& Place, int32 Number)
{
	FWarCommand Command;
	Command.Verb = Verb;
	Command.Subject = Subject;
	Command.What = What;
	Command.Place = Place;
	Command.Number = Number;
	Player()->Command(Command);
}

void AWarScreen::CancelQueued(int32 Index)
{
	UWarBuilding* Building = WarHud::Building(Side(), Selection());
	if (Building && Building->Queue.IsValidIndex(Index))
	{
		Ask(TEXT("cancel"), Building, NAME_None, FVector::ZeroVector, Index);
		Refresh();
	}
}

void AWarScreen::LetOut(int32 Index)
{
	UWarBuilding* Building = WarHud::Building(Side(), Selection());
	const TArray<UWarUnit*> Crew = Building ? WarHud::Crew(*Match(), *Building) : TArray<UWarUnit*>();
	if (Crew.IsValidIndex(Index))
	{
		FWarCommand Command;
		Command.Verb = TEXT("unload");
		Command.Subject = Building;
		Command.Units.Add(Crew[Index]);
		Player()->Command(Command);
		Refresh();
	}
}

void AWarScreen::EmptyQueue()
{
	UWarBuilding* Building = WarHud::Building(Side(), Selection());
	if (Building && (!Building->Queue.IsEmpty() || !Building->Repeats.IsEmpty()))
	{
		Ask(TEXT("cancel"), Building, NAME_None, FVector::ZeroVector, -1);
		Refresh();
	}
}

void AWarScreen::Destroy()
{
	const TArray<UWarBody*> Chosen = Selection();
	Refresh();
	if (NowPanel.bCanDestroy)
	{
		UWarBuilding* Building = WarHud::Building(Side(), Chosen);
		Ask(TEXT("raze"), Building ? Building : Chosen[0]);
	}
}

void AWarScreen::NarrowTo(FName Type, bool bDrop)
{
	TArray<UWarBody*> Kept = Selection();
	Kept.RemoveAll([&](const UWarBody* Each) { return (Each->Type == Type) == bDrop; });
	Player()->Select(Kept);
}

void AWarScreen::SaveGroup(int32 Slot, bool bAdd)
{
	TArray<UWarBody*> Own = Selection();
	Own.RemoveAll([this](const UWarBody* Each) { return Each->GetSide() != Side(); });
	Saved.Save(Slot, Own, bAdd);
	Refresh();
}

void AWarScreen::OpenSheet(bool bOpen)
{
	if (bMenu || ShowsEnd())
	{
		return;
	}
	Refresh();
	bSheet = bOpen && !NowHero.Name.IsEmpty();
	if (bSheet)
	{
		CloseDialog();
	}
}

void AWarScreen::OpenItems(bool bOpen)
{
	if (bMenu || ShowsEnd() || bOpen == IsItemsOpen())
	{
		return;
	}
	bChestPage = false;
	Player()->EndMode();
	Open(EWarDialog::Items); // closes it as well
}

void AWarScreen::ShowItems(int32 Of)
{
	if (Of != Side() || IsItemsOpen() || bMenu || ShowsEnd())
	{
		Refresh();
		return;
	}
	const bool bOffer = GetWorld()->GetSubsystem<UWarItems>()->Offered(Of) != nullptr;
	// At a chest only while the player has him in hand: the letters of the page would take the orders for others.
	const TArray<TWeakObjectPtr<UWarBody>>& Chosen = Player()->Selection();
	const bool bHis = bOffer || (Chosen.Num() == 1 && Chosen[0].IsValid() && Chosen[0].Get() == Match()->Hero(Of));
	if (NowDialog != EWarDialog::None || Player()->HasMode() || !bHis)
	{
		Hear(Of, bOffer ? TEXT("Your hero has an item to choose: H, then O") : TEXT("There is a chest beside your hero: H, then O"));
		return;
	}
	OpenItems(true);
	bChestPage = !bOffer;
}

void AWarScreen::PickItem(FName Card, bool bDrop)
{
	FString Where, Number;
	if (!Card.ToString().Split(TEXT("-"), &Where, &Number))
	{
		Ask(TEXT("item"), nullptr, Card); // refuse
	}
	else
	{
		const int32 At = FCString::Atoi(*Number);
		Ask(TEXT("item"), nullptr, Where == TEXT("offer") ? TEXT("choose") : Where == TEXT("chest") ? TEXT("take") : bDrop ? TEXT("drop") : At < FWarHeroItems::Worn ? TEXT("take-off") : TEXT("wear"), FVector::ZeroVector, At);
	}
	Refresh();
}

void AWarScreen::ShowRadius(bool bShow)
{
	if (bMenu || ShowsEnd())
	{
		return;
	}
	Refresh();
	bRadius = bShow;
	Keep(TEXT("HeroRadius"), bRadius);
}

float AWarScreen::ShownRadius(const UWarBody& Body) const
{
	const UWarEconomy& Rules = *GetWorld()->GetSubsystem<UWarEconomy>();
	return bRadius && Body.GetSide() == Side() && Body.IsOnMap() && Rules.CanConvert(Body) ? Rules.Reach(Body) : 0.f;
}

float AWarScreen::TakenPart(const UWarBody& Body) const
{
	float Part = -1.f;
	if (const TArray<TWeakObjectPtr<UWarBody>>* Takers = Taken.Find(&Body))
	{
		for (const TWeakObjectPtr<UWarBody>& Each : *Takers)
		{
			Part = Each.IsValid() && Each->IsAlive() && Each->IsConverting() && Each->GetSide() != Body.GetSide() ? FMath::Max(Part, Each->Converting) : Part;
		}
	}
	return Part;
}

FString AWarScreen::ConvertingText(const UWarBody& Body) const
{
	const bool bShown = Body.IsConverting() && Body.IsAlive() && Body.IsOnMap() && GetWorld()->GetSubsystem<UWarSight>()->Sees(Side(), Body);
	return bShown ? FString::Printf(TEXT("%d%%"), FMath::Clamp(FMath::FloorToInt32(Body.Converting * 100.f), 0, 100)) : FString();
}

void AWarScreen::ShowRanges(bool bShow)
{
	bRanges = bShow;
	Refresh();
}

float AWarScreen::ShownRange(const UWarBody& Body) const
{
	const FVector2f* Shot = Shots.Find(&Body);
	return Shot && Body.IsAlive() && Body.IsOnMap() ? Shot->Y : 0.f;
}

void AWarScreen::LookForRings()
{
	const UWarEconomy& Rules = *GetWorld()->GetSubsystem<UWarEconomy>();
	const UWarCombat& Combat = *GetWorld()->GetSubsystem<UWarCombat>();
	const UWarSight& Sight = *GetWorld()->GetSubsystem<UWarSight>();
	Taken.Reset();
	Shots.Reset();
	for (UWarBody* Body : Match()->Bodies())
	{
		if (!IsValid(Body) || !Body->IsAlive())
		{
			continue;
		}
		if (Body->IsConverting())
		{
			const bool bOwn = Body->GetSide() == Side(), bSeen = bOwn || Sight.Sees(Side(), *Body);
			for (UWarBody* Each : Rules.InReach(*Body))
			{
				// Who loses something of his knows it, even when he does not see the one who takes it.
				if (Each->GetSide() == Side() || (bSeen && (bOwn ? Sight.Shows(Side(), *Each) : Sight.Sees(Side(), *Each))))
				{
					Taken.FindOrAdd(Each).Add(Body);
				}
			}
		}
		if (bRanges && Sight.Sees(Side(), *Body))
		{
			if (const FVector2f Shot = Combat.ShotReach(*Body); Shot.Y > 0.f)
			{
				Shots.Add(Body, Shot);
			}
		}
	}
	const TArray<UWarBody*> Chosen = Selection();
	if (Chosen.ContainsByPredicate([this](const UWarBody* Each) { return Shots.Contains(Each); }))
	{
		for (auto Each = Shots.CreateIterator(); Each; ++Each)
		{
			if (!Chosen.Contains(Each.Key().Get()))
			{
				Each.RemoveCurrent();
			}
		}
	}
}

void AWarScreen::RecallGroup(int32 Slot)
{
	const TArray<UWarBody*> Bodies = Saved.Living(Slot);
	if (Bodies.IsEmpty())
	{
		return;
	}
	Player()->Select(Bodies);
	const double Now = FPlatformTime::Seconds();
	if (Slot == LastSlot && Now - LastRecall < TwiceWithin)
	{
		FVector Middle = FVector::ZeroVector;
		for (const UWarBody* Body : Bodies)
		{
			Middle += Body->Place() / Bodies.Num();
		}
		GoTo(Middle);
	}
	LastSlot = Slot;
	LastRecall = Now;
}

void AWarScreen::SelectOne(UWarBody* Body, bool bGo)
{
	if (Body)
	{
		Player()->Select({Body});
		if (bGo)
		{
			GoTo(Body->Place());
		}
	}
}

void AWarScreen::SelectHero()
{
	Refresh();
	const TArray<UWarBody*> Chosen = Selection();
	SelectOne(OwnHero.Get(), Chosen.Num() == 1 && Chosen[0] == OwnHero.Get());
}

void AWarScreen::SelectIdleBuilder()
{
	LastIdle = WarHud::Next(*Match(), Side(), LastIdle.Get(), WarHud::IsIdleBuilder);
	SelectOne(LastIdle.Get(), true);
}

void AWarScreen::SelectProducer()
{
	LastProducer = WarHud::Next(*Match(), Side(), LastProducer.Get(), WarHud::IsProducer);
	SelectOne(LastProducer.Get(), true);
}

void AWarScreen::LastMessage()
{
	const FWarMessages::FEntry* Entry = News.Cycle();
	NewsAt = GetWorld()->GetRealTimeSeconds();
	if (Entry && !Entry->Place.IsZero())
	{
		GoTo(Entry->Place);
	}
}

void AWarScreen::GoTo(const FVector& Place)
{
	if (AWarCameraPawn* Mine = Eye())
	{
		Mine->GoTo(Place);
	}
}

FVector AWarScreen::Ground(const FVector& At) const
{
	TArray<FHitResult> Hits;
	GetWorld()->LineTraceMultiByObjectType(Hits, FVector(At.X, At.Y, 50000.f), FVector(At.X, At.Y, -50000.f), FCollisionObjectQueryParams(ECC_WorldStatic));
	const FHitResult* Land = Hits.FindByPredicate([](const FHitResult& Hit) { return Cast<ALandscapeProxy>(Hit.GetActor()) != nullptr; });
	Land = Land ? Land : Hits.IsEmpty() ? nullptr : &Hits[0];
	return FVector(At.X, At.Y, Land ? Land->ImpactPoint.Z : At.Z);
}

void AWarScreen::MapClick(const FVector2D& At, bool bOrder, bool bQueue)
{
	AWarPlayerController* Mine = Player();
	const FVector Place = Ground(Map.ToWorld(At));
	if (!bOrder)
	{
		if (Aiming.IsNone())
		{
			GoTo(Place);
		}
		else if (Click(nullptr, Place, bQueue))
		{
			Mine->EndMode();
		}
	}
	else if (Mine->HasMode())
	{
		Mine->EndMode();
	}
	else if (UWarBuilding* Building = WarHud::Building(Side(), Selection()))
	{
		Ask(TEXT("rally"), Building, NAME_None, Place);
	}
	else
	{
		Order(EWarOrder::Move, nullptr, Place, bQueue);
	}
}

bool AWarScreen::AsksLevel() const
{
	return GetWorld()->GetSubsystem<UWarLevelChoice>()->IsAsking();
}

FName AWarScreen::LastLevel() const
{
	return GetWorld()->GetSubsystem<UWarLevelChoice>()->Last();
}

void AWarScreen::ChooseLevel(FName Level)
{
	GetWorld()->GetSubsystem<UWarLevelChoice>()->Answer(Level);
	Refresh();
}

UWarStartMenu& AWarScreen::Start() const
{
	return *GetWorld()->GetSubsystem<UWarStartMenu>();
}

bool AWarScreen::PressStartKey(const FKey& Key, bool bShift)
{
	UWarStartMenu& Menu = Start();
	const int32 Digit = MakeArrayView(Digits).IndexOfByKey(Key);
	const int32 Cheat = CheatOf(Key);
	const bool bRules = Menu.Now().HasBases();
	if (bRules && (Key == EKeys::Left || Key == EKeys::Right)) { Menu.ChangeSetup(Key == EKeys::Left ? -SetupStep : SetupStep); return true; }
	if (bRules && (Key == EKeys::Hyphen || Key == EKeys::Subtract)) { Menu.ChangeSetup(-1); return true; }
	if (bRules && (Key == EKeys::Equals || Key == EKeys::Add)) { Menu.ChangeSetup(1); return true; }
	if (bRules && Key == EKeys::P) { Menu.OpenSetup(!Menu.ShowsSetup()); return true; }
	if (Menu.ShowsSetup())
	{
		const TArray<FName> Roster = WarSetup::Roster(Menu.RaceNow());
		if (Roster.IsValidIndex(Digit)) { Menu.ChangeTroop(Roster[Digit], bShift ? -1 : 1); return true; }
		if (const int32 Member = MakeArrayView(WarHud::MemberKeys).IndexOfByKey(Key); Menu.Retinue().Members.IsValidIndex(Member)) { Menu.Call(Member); return true; }
		if (Key == EKeys::Delete) { Menu.EmptySetup(); return true; }
		if (Key == EKeys::Enter) { Menu.Begin(); return true; }
		return false; // the rest of the menu is covered
	}
	if (Digit != INDEX_NONE) { Menu.Choose(Digit); return true; }
	if (Key == EKeys::Up || Key == EKeys::Down) { Menu.Choose(Menu.Chosen() + (Key == EKeys::Up ? -1 : 1)); return true; }
	if (Key == EKeys::Enter) { Menu.Begin(); return true; }
	if (Key == EKeys::C) { Menu.OpenCampaign(); return true; }
	if (bRules && Cheat != INDEX_NONE) { Menu.Switch(EWarCheat(Cheat)); return true; }
	if ((bRules || Menu.Now().bBench) && Key == EKeys::M) { Menu.NextMap(); return true; }
	if (bRules && Key == EKeys::O) { Menu.NextOpponent(); return true; }
	if (bRules && Key == EKeys::E) { Menu.SwitchUnits(); return true; }
	return false;
}

bool AWarScreen::PressSoundKey(const FKey& Key)
{
	constexpr int32 Kinds = int32(EWarVolume::Count);
	if (Key == EKeys::F4) { SetWeatherSound(EWarWeatherSound((int32(Weather().Sound()) + 1) % int32(EWarWeatherSound::Count))); return true; }
	if (Key == EKeys::F3) { SetMusic(!Music().IsOn()); return true; }
	if (Key == EKeys::F2) { Music().Next(); return true; }
	if (Key == EKeys::Up || Key == EKeys::Down) { NowSound = EWarVolume((int32(NowSound) + (Key == EKeys::Up ? Kinds - 1 : 1)) % Kinds); return true; }
	if (Key == EKeys::Left || Key == EKeys::Right)
	{
		SetVolume(NowSound, War::Volume(NowSound) + (Key == EKeys::Left ? -PercentStep : PercentStep));
		HearVolume(NowSound);
		return true;
	}
	if (Key == EKeys::Zero) { ResetVolumes(); return true; }
	return false;
}

UWarBench& AWarScreen::Bench() const
{
	return *GetWorld()->GetSubsystem<UWarBench>();
}

bool AWarScreen::IsBenchShown() const
{
	return Bench().IsOn() && !bMenu && !IsTryOpen() && !IsSoundOpen() && !ShowsEnd();
}

void AWarScreen::OpenBench(bool bOpen)
{
	bBench = bOpen;
	if (bOpen)
	{
		bTry = bSound = false; // they lie in the same place
	}
}

void AWarScreen::SetBenchRace(int32 Of, FName Race)
{
	Bench().SetRace(Of, Race);
	MarkedRow = Of == MarkedSide ? INDEX_NONE : MarkedRow;
	Refresh();
}

void AWarScreen::ShowBenchLore(bool bShow)
{
	bBenchLore = bShow;
	MarkedRow = (bShow ? Bench().Lore(MarkedSide) : Bench().Roster(MarkedSide)).IsEmpty() ? INDEX_NONE : 0;
}

void AWarScreen::SaveBenchArmy(int32 Of)
{
	if (Bench().Save(Of, BenchName[Of - 1]))
	{
		BenchName[Of - 1].Reset();
	}
}

void AWarScreen::TakeBenchArmy(int32 Of, const FString& Name)
{
	const FName Race = Bench().Army(Of).Race;
	Name.IsEmpty() ? Bench().TakeNext(Of) : Bench().Take(Of, Name);
	if (Of == MarkedSide && Bench().Army(Of).Race != Race)
	{
		MarkedRow = INDEX_NONE; // another list of units
	}
	Refresh();
}

void AWarScreen::ClearBench()
{
	Bench().Clear();
	OpenBench(true);
	Refresh();
}

void AWarScreen::PlaceBenchHere()
{
	if (const AWarCameraPawn* Mine = Eye())
	{
		Bench().PlaceAt(Ground(Mine->GetActorLocation()));
	}
}

void AWarScreen::Lead(int32 NewSide)
{
	if (!IsTest() || !HasAuthority() || !Match()->Side(NewSide) || !Match()->Side(NewSide)->bTest)
	{
		return;
	}
	CloseDialog();
	Player()->EndMode();
	Player()->Select({});
	Player()->Side = NewSide;
	GetWorld()->GetSubsystem<UWarSight>()->LookAs(NewSide);
	Refresh();
}

bool AWarScreen::PressBenchKey(const FKey& Key, bool bCtrl, bool bShift)
{
	UWarBench& Now = Bench();
	const FKey Sides[] = {EKeys::F4, EKeys::F3, EKeys::F2}; // both, the player, the enemy
	if (const int32 Side = MakeArrayView(Sides).IndexOfByKey(Key); Side != INDEX_NONE)
	{
		Now.Order(Side, bCtrl ? EWarBenchOrder::Stop : bShift ? EWarBenchOrder::Back : EWarBenchOrder::Attack);
		return true;
	}
	if (Key == EKeys::F1) { OpenBench(!IsBenchOpen()); return true; }
	if (Key == EKeys::BackSpace) { bShift ? PlaceBenchHere() : (void)Now.Place(); return true; }
	if (Key == EKeys::End) { Now.NextApart(); return true; }
	if (Key == EKeys::Insert) { Lead(3 - Side()); return true; }
	if (bCtrl && Key == EKeys::Delete) { ClearBench(); return true; }
	if (Key == EKeys::Home) { SetSpeed((NowSpeed + 1) % FMath::Max(AllSpeeds.Num(), 1)); return true; }
	if (!IsBenchOpen())
	{
		return false;
	}
	const auto Rows = [&]() -> const TArray<FName>& { return bBenchLore ? Now.Lore(MarkedSide) : Now.Roster(MarkedSide); };
	if (Key == EKeys::PageUp || Key == EKeys::PageDown)
	{
		// Down one side and on into the other; above the units is the race.
		MarkedRow += Key == EKeys::PageUp ? -1 : 1;
		if (MarkedRow < INDEX_NONE || MarkedRow >= Rows().Num())
		{
			MarkedSide = 3 - MarkedSide;
			MarkedRow = Key == EKeys::PageUp ? Rows().Num() - 1 : INDEX_NONE;
		}
		return true;
	}
	if (Key == EKeys::F7) { ShowBenchLore(!bBenchLore); return true; }
	const bool bMore = Key == EKeys::Equals || Key == EKeys::Add;
	if (bMore || Key == EKeys::Hyphen || Key == EKeys::Subtract)
	{
		if (bBenchLore && bShift)
		{
			Now.LearnAll(MarkedSide, bMore);
		}
		else if (bBenchLore && Rows().IsValidIndex(MarkedRow))
		{
			Now.Learn(MarkedSide, Rows()[MarkedRow], bMore);
		}
		else if (Now.Roster(MarkedSide).IsValidIndex(MarkedRow))
		{
			Now.Change(MarkedSide, Now.Roster(MarkedSide)[MarkedRow], (bMore ? 1 : -1) * (bShift ? 10 : 1));
		}
		else
		{
			const TArray<FName> Races = WarBench::Races();
			SetBenchRace(MarkedSide, Races[(Races.IndexOfByKey(Now.Army(MarkedSide).Race) + (bMore ? 1 : Races.Num() - 1)) % Races.Num()]);
		}
		return true;
	}
	if (Key == EKeys::Delete) { bBenchLore ? Now.LearnAll(MarkedSide, false) : Now.Empty(MarkedSide); return true; }
	if (Key == EKeys::F5) { SaveBenchArmy(MarkedSide); return true; }
	if (Key == EKeys::F6) { bCtrl ? (void)Now.Forget(MarkedSide) : TakeBenchArmy(MarkedSide); return true; }
	return false;
}

void AWarScreen::SaveLayout(const FString& Name)
{
	const FString Why = Start().Save(Name);
	SaveNews = Why.IsEmpty() ? TEXT("Saved") : Why;
}

void AWarScreen::GoToStart()
{
	Player()->SetPause(false);
	UGameplayStatics::OpenLevel(this, FName(*UWorld::RemovePIEPrefix(GetWorld()->GetOutermost()->GetName())), true, Campaign().IsFighting() ? TEXT("Menu=1?Campaign=1") : TEXT("Menu=1"));
}

UWarCampaign& AWarScreen::Campaign() const
{
	return *GetWorld()->GetSubsystem<UWarCampaign>();
}

void AWarScreen::AfterEnd()
{
	Campaign().IsFighting() ? GoToStart() : Restart();
}

bool AWarScreen::PressCampaignKey(const FKey& Key)
{
	UWarCampaign& Now = Campaign();
	const FVector2D Step = Now.Eye.Room * 0.15;
	const int32 Digit = MakeArrayView(Digits).IndexOfByKey(Key);
	if (Digit != INDEX_NONE && Digit < int32(EWarMapView::Count)) { Now.Switch(EWarMapView(Digit)); return true; }
	if (Key == EKeys::Enter) { Now.Attack(); return true; }
	if (Key == EKeys::Period) { Now.NextTarget(); return true; }
	if (Key == EKeys::Tab) { Now.NextPointed(); return true; }
	if (Key == EKeys::R) { Now.NextRace(); return true; }
	if (Key == EKeys::N) { Now.StartAnew(); return true; }
	if (Key == EKeys::V) { OpenViews(!bViews); return true; }
	if (Key == EKeys::Equals || Key == EKeys::Add) { Now.Eye.Zoom(1.5); return true; }
	if (Key == EKeys::Hyphen || Key == EKeys::Subtract) { Now.Eye.Zoom(1.0 / 1.5); return true; }
	if (Key == EKeys::Zero) { Now.Eye.Whole(); return true; }
	if (Key == EKeys::H) { Now.LookHome(); return true; }
	if (Key == EKeys::E) { Now.SwitchExample(); return true; }
	if (Key == EKeys::M && (Now.HasAtlas() || Now.ShowsAtlas())) { Now.SwitchMap(); return true; }
	if (Key == EKeys::Left) { Now.Eye.Move(FVector2D(-Step.X, 0.0)); return true; }
	if (Key == EKeys::Right) { Now.Eye.Move(FVector2D(Step.X, 0.0)); return true; }
	if (Key == EKeys::Up) { Now.Eye.Move(FVector2D(0.0, -Step.Y)); return true; }
	if (Key == EKeys::Down) { Now.Eye.Move(FVector2D(0.0, Step.Y)); return true; }
	return false;
}

bool AWarScreen::IsTest() const
{
	const AWarSide* Own = Match()->Side(Side());
	return Own && Own->bTest;
}

bool AWarScreen::HasCheat(EWarCheat Cheat) const
{
	const AWarSide* Own = Match()->Side(Side());
	return Own && Own->Has(Cheat);
}

void AWarScreen::SwitchCheat(EWarCheat Cheat)
{
	Ask(TEXT("cheat"), nullptr, War::Name(Cheat), FVector::ZeroVector, !HasCheat(Cheat));
	Refresh();
}

void AWarScreen::ToggleTestFog()
{
	if (IsTest()) GetWorld()->GetSubsystem<UWarSight>()->ToggleFog();
}

void AWarScreen::GiveTestUnit(int32 Team)
{
	const UWarUnit* Added = AddTestUnit(TestUnit, Team);
	TestResult = Added ? Added->UnitType().Name + (Team == Side() ? TEXT(" added to your base") : TEXT(" added to enemy base"))
		: TestUnit.IsNone() ? TEXT("Choose a unit first") : TEXT("No room at this base");
}

UWarUnit* AWarScreen::AddTestUnit(FName Type, int32 Team)
{
	const AWarSide* Target = Match()->Side(Team);
	if (!IsTest() || !HasAuthority() || !Target || !FWarCatalog::Get().Unit(Type)) return nullptr;
	const FVector Base = Target->StartPoint;
	const UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
	for (int32 I = 0; I < 96; ++I)
	{
		const float Angle = I * 2.399963f;
		FVector At = Base + FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0) * (450.f + 140.f * FMath::Sqrt(float(I)));
		if (Nav && Nav->GetDefaultNavDataInstance())
		{
			FNavLocation Free;
			if (!Nav->ProjectPointToNavigation(At, Free, FVector(100, 100, 2000))) continue;
			At = Free.Location;
		}
		bool bTaken = false;
		for (const UWarBody* Body : Match()->Bodies())
		{
			if (Body->IsOnMap() && FVector::Dist2D(Body->Place(), At) < 150.f)
			{
				bTaken = true;
				break;
			}
		}
		if (!bTaken) return Match()->SpawnUnit(Type, Team, At, (-Base).Rotation().Yaw);
	}
	return nullptr;
}

void AWarScreen::OpenMenu(bool bOpen)
{
	bMenu = bOpen;
	Player()->SetPause(bOpen);
}

void AWarScreen::SetSpeed(int32 Index)
{
	if (AllSpeeds.IsValidIndex(Index))
	{
		NowSpeed = Index;
		UGameplayStatics::SetGlobalTimeDilation(this, AllSpeeds[Index].Factor);
	}
}

FString AWarScreen::CameraName() const
{
	const URTSCameraComponent* View = Eye() ? Eye()->FindComponentByClass<URTSCameraComponent>() : nullptr;
	return View && View->Presets.IsValidIndex(View->GetPreset()) ? View->Presets[View->GetPreset()].Name.ToString() : FString();
}

void AWarScreen::NextCamera()
{
	SetCamera((Camera() + 1) % FMath::Max(Cameras().Num(), 1));
}

TArray<int32> AWarScreen::Cameras() const
{
	TArray<int32> Angles;
	if (const URTSCameraComponent* View = Eye() ? Eye()->FindComponentByClass<URTSCameraComponent>() : nullptr)
	{
		for (const FRTSCameraPreset& Each : View->Presets)
		{
			Angles.Add(FMath::RoundToInt32(-Each.Pitch));
		}
	}
	return Angles;
}

int32 AWarScreen::Camera() const
{
	const URTSCameraComponent* View = Eye() ? Eye()->FindComponentByClass<URTSCameraComponent>() : nullptr;
	return View ? View->GetPreset() : 0;
}

void AWarScreen::SetCamera(int32 Index)
{
	if (URTSCameraComponent* View = Eye() ? Eye()->FindComponentByClass<URTSCameraComponent>() : nullptr)
	{
		View->SetPreset(Index);
		Keep(TEXT("Camera"), View->GetPreset());
	}
}

void AWarScreen::OpenTry(bool bOpen)
{
	bTry = bOpen;
	bSound &= !bOpen; // they lie in the same place
	if (bMenu)
	{
		OpenMenu(false); // from its button there: the panel is for looking at the match
	}
}

void AWarScreen::OpenSound(bool bOpen)
{
	bSound = bOpen;
	bTry &= !bOpen;
	NowSound = EWarVolume::All;
	if (bMenu)
	{
		OpenMenu(false); // rain and thunder rest while the match does
	}
}

void AWarScreen::SetVolume(EWarVolume Kind, int32 Percent)
{
	NowSound = Kind;
	War::SetVolume(Kind, Percent);
}

void AWarScreen::HearVolume(EWarVolume Kind)
{
	if (Kind == EWarVolume::Attacks) { GetWorld()->GetSubsystem<UWarClash>()->Try(); }
	if (Kind == EWarVolume::Rain) { Weather().TryRain(); }
	if (Kind == EWarVolume::Thunder) { Weather().TryThunder(); }
	if (Kind == EWarVolume::Voices)
	{
		TArray<UWarUnit*> Units = Player()->SelectedUnits();
		for (UWarBody* Each : Match()->Bodies())
		{
			UWarUnit* Unit = Units.IsEmpty() && Each && Each->IsAlive() && Each->GetSide() == Side() ? Cast<UWarUnit>(Each) : nullptr;
			if (Unit && GetWorld()->GetSubsystem<UWarVoices>()->Speaker({Unit}))
			{
				Units.Add(Unit);
			}
		}
		if (const UWarUnit* Unit = GetWorld()->GetSubsystem<UWarVoices>()->Speaker(Units))
		{
			GetWorld()->GetSubsystem<UWarVoices>()->Say(*Unit, EWarVoice::Select);
		}
	}
}

void AWarScreen::ResetVolumes()
{
	War::ResetVolumes();
}

void AWarScreen::SetBuildPercent(int32 Percent)
{
	if (GetWorld()->GetNetMode() != NM_Standalone)
	{
		Warn(TEXT("The size of the bases can only be tried in a match on this computer"));
		return;
	}
	GetWorld()->GetSubsystem<UWarBuildings>()->Resize(Percent);
	Keep(TEXT("BuildCell"), FMath::RoundToInt32(War::BuildCell()));
	if (InHand.bThere)
	{
		InHand.bLine = false;
		Aimed();
	}
	Measured = FWarPlacing(); // the grid around it has other cells
	Refresh();
}

UWarWeather& AWarScreen::Weather() const
{
	return *GetWorld()->GetSubsystem<UWarWeather>();
}

void AWarScreen::SetTime(EWarTime Wanted)
{
	if (GetWorld()->GetNetMode() != NM_Standalone)
	{
		Warn(TEXT("Day and weather can only be chosen in a match on this computer"));
		return;
	}
	Weather().SetTime(Wanted);
	Keep(TEXT("Time"), int32(Wanted));
	Refresh();
}

void AWarScreen::SetSky(EWarSky Wanted)
{
	if (GetWorld()->GetNetMode() != NM_Standalone)
	{
		Warn(TEXT("Day and weather can only be chosen in a match on this computer"));
		return;
	}
	Weather().SetSky(Wanted);
	Keep(TEXT("Weather"), int32(Wanted));
	Refresh();
}

void AWarScreen::SetWeatherSound(EWarWeatherSound Wanted)
{
	Weather().SetSound(Wanted);
	Keep(TEXT("WeatherSound"), int32(Wanted));
}

UWarMusic& AWarScreen::Music() const
{
	return *GetWorld()->GetSubsystem<UWarMusic>();
}

void AWarScreen::SetMusic(bool bOn)
{
	Music().SetOn(bOn);
	Keep(TEXT("MusicOn"), int32(bOn));
}

FString AWarScreen::BloodName() const
{
	static const TCHAR* Names[] = {TEXT("none"), TEXT("some"), TEXT("much")};
	return Names[FMath::Clamp(UWarEffects::Blood(), 0, 2)];
}

void AWarScreen::NextBlood()
{
	UWarEffects::SetBlood((UWarEffects::Blood() + 1) % 3);
}

void AWarScreen::Raise(FName What)
{
	if (!ShowsEnd())
	{
		return;
	}
	UWarHeroes& Heroes = *GetWorld()->GetSubsystem<UWarHeroes>();
	for (int32 Index = 0; Index < War::Attributes; ++Index)
	{
		if (What == War::Name(EWarAttribute(Index)))
		{
			Heroes.Buy(EWarAttribute(Index));
		}
	}
	for (int32 Index = 0; Index < War::Skills; ++Index)
	{
		if (What == FName(WarHud::SkillId + War::Name(EWarSkill(Index))))
		{
			Heroes.Buy(EWarSkill(Index));
		}
	}
	if (FString Ability = What.ToString(); Ability.RemoveFromStart(WarHud::AbilityId))
	{
		Heroes.BuyAbility(FName(*Ability));
	}
	if (FString Lesson = What.ToString(); Lesson.RemoveFromStart(WarHud::LessonId))
	{
		Heroes.Study(FName(*Lesson));
	}
	MagicPage = What == WarHud::MagicId ? (MagicPage < 0 ? 0 : -1) : What == WarHud::MoreMagicId ? MagicPage + 1 : MagicPage;
	Heroes.Choose(What);
	UWarVeterans& Veterans = *GetWorld()->GetSubsystem<UWarVeterans>();
	Comrades.Press(What, Veterans);
	Grown = WarHud::Growth(Heroes, MagicPage);
	Comrades.Show(Grown, Veterans);
}

void AWarScreen::Restart()
{
	Player()->SetPause(false);
	Player()->RestartLevel(); // the same map and options
}

void AWarScreen::Quit()
{
	UKismetSystemLibrary::QuitGame(this, Player(), EQuitPreference::Quit, false);
}

void AWarScreen::MeasureFrame()
{
	Frame.Reset();
	AWarPlayerController* Mine = Player();
	int32 Wide = 0, High = 0;
	Mine->GetViewportSize(Wide, High);
	const double Floor = Eye() ? Eye()->GetActorLocation().Z : 0.0;
	for (const FVector2D& Corner : {FVector2D(0, 0), FVector2D(Wide, 0), FVector2D(Wide, High), FVector2D(0, High)})
	{
		FVector From, Way;
		if (Mine->DeprojectScreenPositionToWorld(Corner.X, Corner.Y, From, Way))
		{
			const double Far = Way.Z < -0.01 ? (Floor - From.Z) / Way.Z : FarView;
			Frame.Add(Map.ToMap(From + Way * FMath::Clamp(Far, 0.0, double(FarView))));
		}
	}
}
