#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"

class AWarScreen;
class SConstraintCanvas;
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

private:
	static constexpr int32 MostLayouts = 40; // the list shows

	using FWords = TFunction<FString()>;
	using FShown = TFunction<bool()>;
	using FColour = TFunction<FLinearColor()>;

	void Put(FName Region, const TSharedRef<SWidget>& Widget);
	/** A framed box; clicks on it do not reach the world. */
	TSharedRef<SWidget> Framed(FName Picture, float Padding, const TSharedRef<SWidget>& Inside);
	TSharedRef<SWidget> Words(FWords Text, float Pixels, FColour Colour, bool bWrap = false);
	TSharedRef<SWidget> Words(FWords Text, float Pixels, const FLinearColor& Colour, bool bWrap = false);
	TSharedRef<SWidget> Words(const TCHAR* Text, float Pixels, const FLinearColor& Colour);
	TSharedRef<SWidget> PlainButton(FWords Text, float Pixels, TFunction<void()> Do, FShown Lit = nullptr);
	TSharedRef<SWidget> ShownWhen(FShown Shown, const TSharedRef<SWidget>& Inside);
	TSharedRef<SWidget> Image(const FSlateBrush* Brush, float Size);

	/** What a unit or building looks like, in a square of Size; one without a picture shows the initials of its name. */
	TSharedRef<SWidget> Face(TFunction<FName()> Type, FWords Name, float Size, float Letters, FColour Colour);

	TSharedRef<SWidget> MessageBar();
	TSharedRef<SWidget> Stocks();
	TSharedRef<SWidget> Portrait();
	TSharedRef<SWidget> Selection();
	TSharedRef<SWidget> SelectionPicture();
	TSharedRef<SWidget> QueueRow();
	TSharedRef<SWidget> CrewRow();
	TSharedRef<SWidget> GroupTiles();
	TSharedRef<SWidget> CommandGrid();
	TSharedRef<SWidget> Gems();
	TSharedRef<SWidget> RoundButton(int32 Index);
	TSharedRef<SWidget> CardDialog();
	TSharedRef<SWidget> Card(int32 Index);
	/** The title of the open dialog and the button that closes it. */
	TSharedRef<SWidget> DialogHead();
	/** The cards of WarHud::Trade: a row for each question, and what comes out. */
	TSharedRef<SWidget> TradeDialog();
	TSharedRef<SWidget> TradeCard(int32 Index, float Wide);
	TSharedRef<SWidget> GroupRow();
	TSharedRef<SWidget> StatusLine();
	TSharedRef<SWidget> LevelChoice();
	/** In SWarStartMenu.cpp. */
	TSharedRef<SWidget> StartMenu();
	/** A rule of a test, switched by Do. Index: of EWarCheat. */
	TSharedRef<SWidget> CheatButton(int32 Index, TFunction<bool()> On, TFunction<void()> Do, float Pixels);
	TSharedRef<SWidget> Menu();
	/** Camera and size of the bases, to try while the match runs. */
	TSharedRef<SWidget> TryPanel();
	TSharedRef<SWidget> HeroAtTheEnd();
	TSharedRef<SWidget> EndOfMatch();

	const FWarButton* ButtonAt(int32 Index) const;
	const FWarButton* CardAt(int32 Index) const;
	FString StatusText() const;

	AWarScreen* Screen = nullptr; // it removes this widget before it goes
	const FWarScreenArt* Art = nullptr;
	TSharedPtr<SConstraintCanvas> Canvas;
	int32 OverButton = INDEX_NONE;
	const TCHAR* OverGem = nullptr; // what the gem under the mouse does
	int32 OverCard = 0;
};
