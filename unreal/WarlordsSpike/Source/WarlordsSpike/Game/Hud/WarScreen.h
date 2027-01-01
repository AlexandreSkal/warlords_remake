#pragma once

#include "Game/Buildings/WarWallShooters.h"
#include "CoreMinimal.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/Hud/WarRetinuePage.h"
#include "Game/Music/WarMusic.h"
#include "Game/Sound/WarVolume.h"
#include "Game/WarPlayerController.h"
#include "Game/Weather/WarWeather.h"
#include "WarScreen.generated.h"

class AWarCameraPawn;
class SWarScreen;
class UTexture2D;
class UWarBench;
class UWarBuildings;
class UWarMatch;
class UWarCampaign;
class UWarStartMenu;
struct FWarScreenArt;

/** The dialog with cards that is open. */
enum class EWarDialog : uint8 { None, Buildings, Walls, Produce, Spells, Stances, Formations, Trade, Items };

/** The building in the player's hand. */
struct FWarPlacing
{
	/** One piece of a wall that is being drawn. */
	struct FPiece
	{
		FVector At = FVector::ZeroVector;
		bool bFree = false;
		bool bStands = false; // a piece of the same wall is there already
	};

	FName Type;
	int32 Turns = 0;
	/** The turns the player chose; a gate over an own wall turns by itself. */
	int32 Wanted = 0;
	/** Where the mouse is. */
	FVector Mouse = FVector::ZeroVector;
	/** A wall between two clicks: from here, bent like this (UWarWalls::Bends), and its pieces. */
	bool bLine = false;
	int32 Bend = 0;
	FVector From = FVector::ZeroVector;
	TArray<FPiece> Line;
	FVector At = FVector::ZeroVector;
	/** Whether the mouse has shown a place yet. */
	bool bThere = false;
	FString Why;
};

/** A page of the pop-up that can be open now, on its tab. */
struct FWarTab
{
	/** The button that opens it. */
	FName Button;
	FString Name;
	FString Key;
	bool bOpen = false;
};

struct FWarSpeed
{
	FString Name;
	float Factor = 1.f;
};

/**
 * The screen of a match: reads the state, and turns keys and buttons into
 * orders and commands of the player's controller. A key and its button run the
 * same function here; SWarScreen only draws and calls. What lies in the world,
 * such as the bars of hits, is drawn on the canvas.
 */
UCLASS()
class WARLORDSSPIKE_API AWarScreen : public AWarHUD
{
	GENERATED_BODY()

public:
	AWarScreen();

	// What it shows
	const FWarPanel& Panel() const { return NowPanel; }
	const TArray<FWarButton>& Buttons() const { return NowButtons; }
	const TArray<FWarButton>& Cards() const { return NowCards; }
	EWarDialog Dialog() const { return NowDialog; }
	/** The pages of the selection, while one of them is open. */
	TArray<FWarTab> Tabs() const;
	/** Whether the button of an order is on: its page is open, it is being aimed, or it is the present choice. */
	bool IsLit(const FWarButton& Button) const;
	const FWarPlacing& Placing() const { return InHand; }
	/** Its see-through model on the grid; null before the mouse shows a place. */
	const AActor* PlacingModel() const { return HandModel; }
	const FWarMessages& Messages() const { return News; }
	const FWarGroups& Groups() const { return Saved; }
	/** The saved group of a slot from 1. */
	const FWarGroupTile& Group(int32 Slot) const { return NowGroups[Slot]; }
	/** The lowest slot without a group; 0 when all have one. */
	int32 FreeSlot() const;
	/** The hero as he is, or as he fell. */
	const FWarHeroPanel& HeroPanel() const { return NowHero; }
	/** Seconds since the news shown came or was called back. */
	double NewsAge() const;
	/** The hint for what is chosen, or why not: here, or for a few seconds what was refused. */
	FString Status() const;
	/** Whether it says why not. */
	bool IsWarning() const;
	int32 IdleBuilders() const { return Idle; }
	UWarUnit* Hero() const { return OwnHero.Get(); }
	WarHud::EEnd End() const { return Ended; }
	const FWarMapView& MapView() const { return Map; }
	/** The corners of the view on the map. */
	const TArray<FVector2D>& MapFrame() const { return Frame; }
	UTexture2D* MapPicture() const { return Picture; }
	const FWarScreenArt& Art() const { return *Drawings; }
	UWarMatch* Match() const;
	AWarPlayerController* Player() const;
	int32 Side() const;

	// What the player does
	/** A key of the game went down; false when it means nothing now. */
	bool PressKey(const FKey& Key, bool bCtrl = false, bool bShift = false);
	/** A button of the orders; bQueue lets an order wait its turn. */
	void Press(FName Button, bool bQueue = false);
	/** A card of the open dialog; bRepeat makes a unit over and over, or ends that. */
	void Pick(FName Card, bool bRepeat = false, bool bQueue = false);
	void CloseDialog();
	/** The attitude of the selection. */
	void SetStance(EWarStance Stance);
	/** How the selected units stand and march. */
	void SetFormation(FName Formation);
	void Order(EWarOrder Kind, UWarBody* Target, const FVector& Place, bool bQueue);
	/** A click in the world while something is chosen; true ends the choice. */
	bool Click(UWarBody* Target, const FVector& Place, bool bQueue);
	/** The mouse is over this place with a building in hand. */
	void Hover(const FVector& Place);
	/** The places for shooters that are shown: of the selected wall, or of the one the mouse is over while shooters are selected. */
	const TArray<FWarWallPlace>& WallPlaces() const { return OnWall; }
	void CancelQueued(int32 Index);
	/** All of it, and what repeats. */
	void EmptyQueue();
	/** Lets the one at this place of the tower out. */
	void LetOut(int32 Index);
	void Destroy();
	/** Keeps only this type of the selected group, or drops it. */
	void NarrowTo(FName Type, bool bDrop);
	void SaveGroup(int32 Slot, bool bAdd);
	/** Twice in a row goes there. */
	void RecallGroup(int32 Slot);
	void SelectHero();
	/** All about the hero, at any time of the match. */
	bool IsSheetOpen() const { return bSheet && !ShowsEnd(); }
	void OpenSheet(bool bOpen);
	/** What he wears and carries, and the chest beside him or what a spell offers (T731). It opens by itself for these two. */
	bool IsItemsOpen() const { return NowDialog == EWarDialog::Items; }
	void OpenItems(bool bOpen);
	/** The rings on the ground as far as the hero, the generals and the Citadel convert (T552); kept for the next match. */
	bool IsRadiusOn() const { return bRadius; }
	void ShowRadius(bool bShow);
	/** The cm of the ring around a body; 0 while it has none. */
	float ShownRadius(const UWarBody& Body) const;
	/** How far the conversion of a mine or building is, 0 to 1, by whoever is farthest on; below 0 when nobody takes it (T576). */
	float TakenPart(const UWarBody& Body) const;
	/** What stands over who converts: how much of it is done, as "43%"; empty when it does not, or is not seen (T610). */
	FString ConvertingText(const UWarBody& Body) const;
	/** For development: rings as far as those on the map shoot; of a selection that shoots only its own (T576). */
	bool AreRangesOn() const { return bRanges; }
	void ShowRanges(bool bShow);
	/** The cm of the outer ring around a body; 0 while it has none. */
	float ShownRange(const UWarBody& Body) const;
	void SelectIdleBuilder();
	void SelectProducer();
	/** The newest message and where it happened, then older ones. */
	void LastMessage();
	/** A click on the map: looks there, or aims what is chosen; bOrder sends the selection. */
	void MapClick(const FVector2D& At, bool bOrder, bool bQueue);

	/** Before the match: how strong the computer shall be. */
	bool AsksLevel() const;
	const TArray<FWarButton>& Levels() const { return AllLevels; }
	FName LastLevel() const;
	void ChooseLevel(FName Level);

	/** The menu before anything is played. */
	UWarStartMenu& Start() const;
	void SaveLayout(const FString& Name);
	/** What became of the last wish to save. */
	const FString& StartNews() const { return SaveNews; }
	/** Leaves the match for the menu it began with. */
	void GoToStart();
	/** The map of the campaign, or the battle for one of its provinces. */
	UWarCampaign& Campaign() const;
	/** The small menu of what the map shows. */
	bool ShowsViews() const { return bViews; }
	void OpenViews(bool bOpen) { bViews = bOpen; }
	/** The first button of the end: the match again, or the map of the campaign. */
	void AfterEnd();
	/** Whether rules may be switched while it runs. */
	bool IsTest() const;
	bool HasCheat(EWarCheat Cheat) const;
	void SwitchCheat(EWarCheat Cheat);
	UWarUnit* AddTestUnit(FName Type, int32 Team);
	void ToggleTestFog();
	FName TestUnit;
	FString TestResult;
	void GiveTestUnit(int32 Team);

	/** The test bench (T710): its orders are shown while it runs, its armies when opened. */
	UWarBench& Bench() const;
	bool IsBenchShown() const;
	bool IsBenchOpen() const { return bBench && IsBenchShown(); }
	void OpenBench(bool bOpen);
	/** What the keys change: the side, and the unit of its roster; INDEX_NONE is the race. */
	int32 BenchSide() const { return MarkedSide; }
	int32 BenchRow() const { return MarkedRow; }
	void SetBenchRace(int32 Side, FName Race);
	/** The lists show researches in place of units (T726). */
	bool IsBenchLore() const { return bBenchLore; }
	void ShowBenchLore(bool bShow);
	/** Puts both armies around the place the camera looks at. */
	void PlaceBenchHere();
	/** Saved armies of the bench (T720). BenchName: what is written in the box of a side, 1 or 2; empty is fine. */
	FString BenchName[2];
	void SaveBenchArmy(int32 Side);
	/** Without a name: the next one. */
	void TakeBenchArmy(int32 Side, const FString& Name = FString());
	/** Both armies away, and the lists open to put others together. */
	void ClearBench();
	/** The player commands this side from now on, in a test only. */
	void Lead(int32 NewSide);

	bool IsMenuOpen() const { return bMenu; }
	void OpenMenu(bool bOpen);
	const TArray<FWarSpeed>& Speeds() const { return AllSpeeds; }
	int32 Speed() const { return NowSpeed; }
	void SetSpeed(int32 Index);
	FString CameraName() const;
	void NextCamera();
	/** The panel to try sizes (T530): it lies beside the view, and the match goes on. */
	bool IsTryOpen() const { return bTry && !bMenu && !ShowsEnd(); }
	void OpenTry(bool bOpen);
	/** The panel of the sounds (T584): beside the view as well, and over the start menu. */
	bool IsSoundOpen() const { return bSound && !bMenu && !ShowsEnd(); }
	void OpenSound(bool bOpen);
	/** The slider the arrow keys move. */
	EWarVolume SoundRow() const { return NowSound; }
	/** Heard at once; the last step of a change lets a sound of that kind be heard with HearVolume. */
	void SetVolume(EWarVolume Kind, int32 Percent);
	void HearVolume(EWarVolume Kind);
	void ResetVolumes();
	/** Degrees the cameras look down, in the order of SetCamera. */
	TArray<int32> Cameras() const;
	int32 Camera() const;
	void SetCamera(int32 Index);
	/** All buildings and mines in percent of their size. */
	void SetBuildPercent(int32 Percent);
	/** Day and night, and what falls from the sky (T537). */
	UWarWeather& Weather() const;
	void SetTime(EWarTime Wanted);
	void SetSky(EWarSky Wanted);
	void SetWeatherSound(EWarWeatherSound Wanted);
	/** Music, or none (T557). */
	UWarMusic& Music() const;
	void SetMusic(bool bOn);
	FString BloodName() const;
	void NextBlood();
	void Restart();
	void Quit();
	/** Puts the end aside, to look at the map. */
	void WatchOn() { bWatchOn = true; }
	/** What the end tells about the hero; empty before it. */
	const WarHud::FGrowth& Growth() const { return Grown; }
	/** A profession, a class or an attribute for the hero. */
	void Raise(FName What);
	bool ShowsEnd() const { return Ended != WarHud::EEnd::None && !bWatchOn; }

	/** Works out again what is shown; also done ten times a second. */
	void Refresh();
	void Warn(const FString& Why);
	/** Where on the desktop a card, a button or a part of the screen is seen, by its id; false when it is not. */
	bool Seen(FName Id, FVector2D& At) const;

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaTime) override;
	virtual void DrawHUD() override;

private:
	TArray<UWarBody*> Selection() const;
	AWarCameraPawn* Eye() const;
	const UWarBuildings& Works() const;
	void Hear(int32 To, const FString& Text);
	void Post(const FWarMessages::FEntry& Entry);
	void GoTo(const FVector& Place);
	FVector Ground(const FVector& At) const;
	void Open(EWarDialog Which);
	void Place(FName Type);
	void Aim(FName Button, const FString& Text);
	/** A card of the trade dialog: a choice, or the trade itself. */
	void PickTrade(FName Card);
	void PickItem(FName Card, bool bDrop);
	/** The hero of a side has a chest or an offer before him. */
	void ShowItems(int32 Of);
	void Ask(FName Verb, UWarBody* Subject, FName What = NAME_None, const FVector& Place = FVector::ZeroVector, int32 Number = 0);
	void SelectOne(UWarBody* Body, bool bGo);
	bool IsRefused() const;
	bool PressStartKey(const FKey& Key, bool bShift);
	bool PressCampaignKey(const FKey& Key);
	bool PressBenchKey(const FKey& Key, bool bCtrl, bool bShift);
	bool PressSoundKey(const FKey& Key);
	void ReadKeys();
	void ReadRally();
	void LookAtMatch();
	void MeasureFrame();

	void PaintBars(float Scale);
	void PaintPlacing(float Scale);
	/** The pieces of a wall that is being drawn. */
	void PaintLine(float Scale);
	/** Where shooters may stand on a wall: green while free, red when taken. */
	void PaintWallPlaces(float Scale);
	void LookForWallPlaces();
	/** Works out what is in hand anew: its place and turn, the line, and why not. */
	void Aimed();
	void PaintRally(float Scale);
	/** While Shift is held: the way of the selected units through all their orders. */
	void PaintRoutes(float Scale);
	/** Over the head of who converts: how much of it is done, as a bar and a number. */
	void PaintConverting(float Scale);
	/** How far each of the side converts, how far those shown shoot, and what is being converted. */
	void PaintRings(float Scale);
	/** Works out who shoots and what is being converted. */
	void LookForRings();
	/** A ring that closes where an order was just given. */
	void PaintMarks(float Scale);
	/** Points on the ground along the way from From to To as Unit would walk it. */
	TArray<FVector> Way(const UWarUnit& Unit, const FVector& From, const FVector& To) const;
	/** The rest of the way it is walking now, else Way. */
	TArray<FVector> WayNow(const UWarUnit& Unit, const FVector& To) const;
	/** Adds points between, so that a line lies on the ground. */
	TArray<FVector> OnGround(const TArray<FVector>& Points) const;
	/** A place in the world on the canvas; false behind the eye. */
	bool OnCanvas(const FVector& At, FVector2D& Out) const;

	FWarPanel NowPanel;
	TArray<FWarButton> NowButtons;
	TArray<FWarButton> NowCards;
	EWarDialog NowDialog = EWarDialog::None;
	int32 SpellPage = 0;
	/** The building whose products the dialog shows. */
	TWeakObjectPtr<UWarBuilding> DialogOf;
	/** Kept from one trade to the next; nothing before the first. */
	TOptional<FWarTrading> Trading;
	FWarPlacing InHand;
	TArray<FWarWallPlace> OnWall;
	FName Aiming;
	FString Hint;
	FString Warning;
	double WarnedAt = -100.0;
	FWarMessages News;
	FWarWatch Watch;
	FWarGroups Saved;
	FWarGroupTile NowGroups[FWarGroups::Slots + 1];
	FWarHeroPanel NowHero;
	bool bSheet = false;
	bool bChestPage = false; // the page of items opened by itself at a chest
	bool bRadius = false;
	bool bRanges = false;
	double NewsAt = 0.0;
	int32 LastSlot = 0;
	double LastRecall = -100.0;
	int32 Idle = 0;
	TWeakObjectPtr<UWarUnit> OwnHero;
	TWeakObjectPtr<UWarBody> LastIdle;
	TWeakObjectPtr<UWarBody> LastProducer;
	WarHud::FGrowth Grown;
	/** The page of his magic there, -1 for none. */
	int32 MagicPage = -1;
	FWarRetinuePage Comrades;
	WarHud::EEnd Ended = WarHud::EEnd::None;
	bool bWatchOn = false;
	FWarMapView Map;
	TArray<FVector2D> Frame;
	TArray<FWarSpeed> AllSpeeds;
	TArray<FWarButton> AllLevels;
	int32 NowSpeed = 0;
	bool bMenu = false;
	bool bTry = false;
	bool bSound = false;
	bool bBench = true;
	bool bBenchLore = false;
	int32 MarkedSide = 1;
	int32 MarkedRow = 0;
	bool bViews = false;
	EWarVolume NowSound = EWarVolume::All;
	FString SaveNews;
	bool bHadMode = false; // at the end of the last frame
	bool bShowFull = false;
	double RefreshAt = 0.0;
	double LookAt = 0.0;

	struct FMark
	{
		EWarOrder Kind = EWarOrder::Move;
		FVector Place = FVector::ZeroVector;
		TWeakObjectPtr<UWarBody> Target;
		double At = 0.0;
	};
	TArray<FMark> Marks;
	/** What PaintRoutes shows, worked out again a few times a second. */
	struct FTrail
	{
		TArray<FVector> Points;
		TArray<FWarStop> Stops;
	};
	TArray<FTrail> Trails;
	double TrailsAt = 0.0;
	/** Ways between places, kept while Shift is held: a search for each is dear. */
	TMap<TPair<FIntVector, FIntVector>, TArray<FVector>> Ways;

	/** Who of the side can convert now. */
	TArray<TWeakObjectPtr<UWarBody>> Converters;
	/** What is being converted, and by whom. */
	TMap<TWeakObjectPtr<UWarBody>, TArray<TWeakObjectPtr<UWarBody>>> Taken;
	/** Who shoots, and from where to where, as UWarCombat::ShotReach. */
	TMap<TWeakObjectPtr<UWarBody>, FVector2f> Shots;
	/** Heights of the ground under a ring, and where its body stood then. */
	struct FRing
	{
		TArray<float> Heights;
		FVector At = FVector::ZeroVector;
		float Wide = 0.f;
		double Next = 0.0;
		uint64 Seen = 0; // the frame it was last drawn in
	};
	/** By body and kind of ring. */
	TMap<TPair<TWeakObjectPtr<UWarBody>, int32>, FRing> Rings;

	/** Makes, moves or takes away the model of the building in hand. */
	void ShowInHand();
	UPROPERTY(Transient) TObjectPtr<AActor> HandModel;
	/** What it shows now. */
	FName HandType;
	int32 HandPercent = 0;
	bool bHandFree = false;

	/** Heights of the ground under the corners of the grid around the building in hand. */
	TArray<float> Heights;
	FWarPlacing Measured;

	TSharedPtr<FWarScreenArt> Drawings;
	TSharedPtr<SWarScreen> Widget;
	/** Keeps the pictures of Drawings. */
	UPROPERTY(Transient) TArray<TObjectPtr<UTexture2D>> Pictures;
	UPROPERTY(Transient) TObjectPtr<UTexture2D> Picture;
};
