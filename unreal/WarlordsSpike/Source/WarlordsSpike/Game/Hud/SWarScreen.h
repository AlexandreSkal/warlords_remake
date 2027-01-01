#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"

class AWarScreen;
class SConstraintCanvas;
class SEditableTextBox;
class SWarCampaignMap;
struct FSlateBrush;
struct FWarButton;
struct FWarScreenArt;

/**
 * The widgets of AWarScreen in the places of content/ui/layout.json. Every
 * widget is made once and reads the screen each frame; what a click does is a
 * function of AWarScreen. The viewport scales it by its height over 1080.
 */
class SWarScreen : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SWarScreen) {}
		SLATE_ARGUMENT(AWarScreen*, Screen)
	SLATE_END_ARGS()

	void Construct(const FArguments& Args);

	/** Where on the desktop the middle of a card, a button or another part is; false when it is not there. */
	bool Find(FName Id, FVector2D& At) const;

private:
	static constexpr int32 MostLayouts = 40; // the list shows

	using FWords = TFunction<FString()>;
	using FShown = TFunction<bool()>;
	using FColour = TFunction<FLinearColor()>;

	void Put(FName Region, const TSharedRef<SWidget>& Widget);
	/** One plate behind regions that lie side by side. */
	void PutPlate(FName First, FName Last);
	/** Gives a widget a name for Find. */
	TSharedRef<SWidget> Named(FName Id, const TSharedRef<SWidget>& Inside);
	/** A panel with the picture and the rim of the race of the player; clicks on it do not reach the world. Do: what they do instead. */
	TSharedRef<SWidget> Framed(FName Picture, float Padding, const TSharedRef<SWidget>& Inside, FName Rim = TEXT("rim"), TFunction<void()> Do = nullptr);
	TSharedRef<SWidget> Words(FWords Text, float Pixels, FColour Colour, bool bWrap = false);
	TSharedRef<SWidget> Words(FWords Text, float Pixels, const FLinearColor& Colour, bool bWrap = false);
	TSharedRef<SWidget> Words(const TCHAR* Text, float Pixels, const FLinearColor& Colour);
	TSharedRef<SWidget> Bold(FWords Text, float Pixels, FColour Colour, bool bWrap = false);
	/** A name, in small capitals. */
	TSharedRef<SWidget> Title(FWords Text, float Pixels, FColour Colour);
	TSharedRef<SWidget> PlainButton(FWords Text, float Pixels, TFunction<void()> Do, FShown Lit = nullptr);
	TSharedRef<SWidget> ShownWhen(FShown Shown, const TSharedRef<SWidget>& Inside);
	TSharedRef<SWidget> Image(const FSlateBrush* Brush, float Size);

	/** What a unit or building looks like, as large as there is room; one without a picture shows the initials of its name. */
	TSharedRef<SWidget> Face(TFunction<FName()> Type, FWords Name, float Letters);
	/** A small square with a face that can be clicked: a type, someone inside, something in the queue. Part: its bar, below 0 for none. */
	TSharedRef<SWidget> Tile(float Size, TFunction<FName()> Type, FWords Name, FWords Count, TFunction<float()> Part, FShown Lit, TFunction<void()> Do, bool bWork = false);
	const FSlateBrush* FaceOf(FName Type) const;

	TSharedRef<SWidget> MessageBar();
	TSharedRef<SWidget> Stocks();
	TSharedRef<SWidget> Clock();
	TSharedRef<SWidget> Hero();
	TSharedRef<SWidget> HeroSheet();
	/** A name at the left and its value; Wide: room of the name; Value: size of the value when it is larger. */
	TSharedRef<SWidget> Row(TFunction<const TPair<FString, FString>*()> Line, float Pixels, float Wide, bool bRight = false, float Value = 0.f);
	TSharedRef<SWidget> Selection();
	TSharedRef<SWidget> SelectionPicture();
	/** Slots: empty ones are shown too. */
	TSharedRef<SWidget> QueueRow(const FString& Name, int32 Slots, float Size);
	TSharedRef<SWidget> CrewRow();
	TSharedRef<SWidget> GroupTiles();
	TSharedRef<SWidget> CommandGrid();
	TSharedRef<SWidget> CommandButton(int32 Index);
	TSharedRef<SWidget> GroupColumn();
	TSharedRef<SWidget> StatusLine();

	// In SWarScreenPages.cpp
	TSharedRef<SWidget> CardPage();
	TSharedRef<SWidget> Card(int32 Index);
	TSharedRef<SWidget> Price(TFunction<const FWarButton*()> Now);
	/** What the card under the mouse is, and the queue of a building. */
	TSharedRef<SWidget> Well();
	TSharedRef<SWidget> InWell(const FMargin& Padding, const TSharedRef<SWidget>& Inside);
	/** The tabs of the pages, and Esc. */
	TSharedRef<SWidget> TabStrip();
	/** The cards of WarHud::Trade: a row for each question, and what comes out. */
	TSharedRef<SWidget> TradePage();
	TSharedRef<SWidget> TradeCard(int32 Index, float Wide);

	TSharedRef<SWidget> LevelChoice();
	/** In SWarStartMenu.cpp. */
	TSharedRef<SWidget> StartMenu();
	/** The units bought before the match (T729). In SWarSetup.cpp. */
	TSharedRef<SWidget> SetupPage();
	TSharedRef<SWidget> SetupAmount(FWords Text, bool bSmallSteps);
	TSharedRef<SWidget> TestTools();
	TSharedRef<SWidget> Choice(FWords Label, TFunction<TArray<FName>()> Items, TFunction<void(FName)> Pick, TFunction<FString(FName)> Name = nullptr);
	/** A line to write a name in. Enter: when Enter is pressed; Changed: at each letter. */
	TSharedRef<SEditableTextBox> NameBox(const TCHAR* Hint, TFunction<void()> Enter = nullptr, TFunction<void(const FString&)> Changed = nullptr);
	FName TestRace = TEXT("dwarves");
	/** In SWarCampaign.cpp. */
	TSharedRef<SWidget> CampaignPage();
	/** A rule of a test, switched by Do. Index: of EWarCheat. */
	TSharedRef<SWidget> CheatButton(int32 Index, TFunction<bool()> On, TFunction<void()> Do, float Pixels);
	TSharedRef<SWidget> Menu();
	/** Camera and size of the bases, to try while the match runs. */
	TSharedRef<SWidget> TryPanel();
	/** The test bench. In SWarBench.cpp. */
	TSharedRef<SWidget> BenchPanel();
	TSharedRef<SWidget> BenchOrders();
	TSharedRef<SWidget> BenchArmy(int32 Side);
	/** A slider for each kind of sound. In SWarSoundPanel.cpp. */
	TSharedRef<SWidget> SoundPanel();
	TSharedRef<SWidget> HeroAtTheEnd();
	TSharedRef<SWidget> EndOfMatch();

	const FWarButton* ButtonAt(int32 Index) const;
	const FWarButton* CardAt(int32 Index) const;
	FString StatusText() const;

	AWarScreen* Screen = nullptr; // it removes this widget before it goes
	const FWarScreenArt* Art = nullptr;
	TSharedPtr<SConstraintCanvas> Canvas;
	TSharedPtr<SWarCampaignMap> Etheria;
	int32 OverButton = INDEX_NONE;
	int32 OverCard = INDEX_NONE;
	TArray<TWeakPtr<SWidget>> CardSpots, ButtonSpots;
	TMap<FName, TWeakPtr<SWidget>> Spots;
};
