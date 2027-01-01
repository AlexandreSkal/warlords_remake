// The pop-up over the map with the pages of what can be built, made, cast and traded.
#include "Framework/Application/SlateApplication.h"
#include "Game/Hud/SWarBacking.h"
#include "Game/Hud/SWarBar.h"
#include "Game/Hud/SWarScreen.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	using WarHud::CardGap;
	using WarHud::PageWide;
	constexpr int32 TradeAmounts = 6;
	constexpr int32 PageQueue = 6;

	using FLook = FWarScreenArt;

	FLinearColor PaleInk() { return FLook::Pale; }

	/** Its reason is only that something is missing in the stock, which its price shows by itself. */
	bool IsDear(const FWarButton& Card)
	{
		return Card.Why.StartsWith(TEXT("Needs ")) && Card.Why.Len() > 6 && FChar::IsDigit(Card.Why[6]);
	}

	FString CountText(const FWarButton* Card)
	{
		return !Card ? FString() : (Card->Count ? FString::Printf(TEXT("\xD7%d"), Card->Count) : FString()) + (Card->bRepeats ? TEXT(" \x221E") : TEXT(""));
	}
}

TSharedRef<SWidget> SWarScreen::Price(TFunction<const FWarButton*()> Now)
{
	const TSharedRef<SVerticalBox> All = SNew(SVerticalBox);
	for (const int32 Row : {0, 1})
	{
		const TSharedRef<SHorizontalBox> Line = SNew(SHorizontalBox);
		for (const EWarResource Kind : WarHud::PriceOrder)
		{
			const auto Amount = [Now, Kind] { return Now() ? Now()->Price[Kind] : 0; };
			const auto Colour = [this, Amount, Kind]
			{
				const AWarSide* Side = Screen->Match()->Side(Screen->Side());
				return Side && Side->Stock[Kind] < Amount() ? FLook::Ember : FLook::Pale;
			};
			Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 7.f, 0.f)
			[
				ShownWhen([this, Now, Kind, Row] { return Now() && WarHud::PriceRow(Now()->Price, Kind, Screen->Cards().Num()) == Row; },
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Image(Art->Picture(FName(FString(TEXT("icon_")) + War::Name(Kind))), 15.f)]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(3.f, 0.f, 0.f, 0.f)[Bold([Amount] { return FString::FromInt(Amount()); }, 15.f, Colour)])
			];
		}
		All->AddSlot().AutoHeight()[Line];
	}
	All->AddSlot().AutoHeight()
	[
		ShownWhen([Now] { return Now() && Now()->Price == FWarCost(); },
			Words([Now] { return Now() ? Now()->OtherPrice : FString(); }, 15.f, [Now] { return Now() && !Now()->Why.IsEmpty() ? FLook::Ember : FLook::Blue * 1.5f; }))
	];
	return All;
}

TSharedRef<SWidget> SWarScreen::Card(int32 Index)
{
	const auto Now = [this, Index] { return CardAt(Index); };
	const auto Lit = [this, Now, Index] { return Now() && (OverCard == Index || Now()->bOn); };
	const auto Name = [Now] { return Now() ? WarHud::ShortName(Now()->Name) : FString(); };
	const auto SaysWhy = [Now] { return Now() && !Now()->Why.IsEmpty() && !IsDear(*Now()); };
	const auto TwoRows = [this, Now, SaysWhy] { return Now() && !SaysWhy() && WarHud::PriceWide(Now()->Price, 1, Screen->Cards().Num()) > 0.f; };
	const TSharedRef<SWidget> Button = SNew(SButton)
		.ButtonStyle(&Art->Card)
		.IsFocusable(false)
		.ContentPadding(1.f)
		.HAlign(HAlign_Fill)
		.VAlign(VAlign_Fill)
		.OnHovered_Lambda([this, Index] { OverCard = Index; })
		.OnUnhovered_Lambda([this, Index] { OverCard = OverCard == Index ? INDEX_NONE : OverCard; })
		.OnClicked_Lambda([this, Now]
		{
			const FModifierKeysState Keys = FSlateApplication::Get().GetModifierKeys();
			if (Now()) { Screen->Pick(FName(Now()->Id), Keys.IsControlDown(), Keys.IsShiftDown()); }
			return FReply::Handled();
		})
		[
			SNew(SOverlay)
			+ SOverlay::Slot()[SNew(SImage).Image(Art->Picture(TEXT("card_back")))]
			+ SOverlay::Slot().Padding(TAttribute<FMargin>::CreateLambda([this, Now] { return FMargin(3.f, 4.f, 3.f, Now() && !FaceOf(Now()->Face()) && WarHud::CardHeight(Screen->Cards().Num()) < 100.f ? 58.f : Now() && Art->Covers(FaceOf(Now()->Face())) ? 4.f : 34.f); }))
			[
				SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush"))).Padding(0.f).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
				.ColorAndOpacity_Lambda([Now] { return Now() && !Now()->Why.IsEmpty() ? FLinearColor(0.5f, 0.5f, 0.5f) : FLinearColor::White; })
				[Face([Now] { return Now() ? Now()->Face() : FName(); }, [Now] { return Now() ? Now()->Name : FString(); }, 26.f)]
			]
			+ SOverlay::Slot().VAlign(VAlign_Bottom)[SNew(SBox).HeightOverride_Lambda([TwoRows] { return FOptionalSize(TwoRows() ? 90.f : 62.f); })[SNew(SImage).Image(Art->Picture(TEXT("fade")))]]
			+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0.f, 3.f, 7.f, 0.f)[Bold([Now] { return CountText(Now()); }, 17.f, [] { return FLook::Gold; })]
			+ SOverlay::Slot().VAlign(VAlign_Bottom).Padding(8.f, 0.f, 7.f, 4.f)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().Padding(0.f, 0.f, 3.f, 0.f)[Bold(Name, 16.f, [Lit, Now] { return Lit() ? FLook::Gold : Now() && !Now()->Why.IsEmpty() ? FLook::Dim : FLook::Pale; }, true)]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Bottom)[Bold([Now] { return Now() ? Now()->KeyText() : FString(); }, 16.f, PaleInk)]
				]
				+ SVerticalBox::Slot().AutoHeight()[ShownWhen([SaysWhy] { return !SaysWhy(); }, Price(Now))]
				+ SVerticalBox::Slot().AutoHeight()[ShownWhen(SaysWhy, Words([Now] { return Now() ? WarHud::ShortWhy(Now()->Why) : FString(); }, 15.f, FLook::Ember))]
			]
			+ SOverlay::Slot()[ShownWhen(Lit, SNew(SImage).Image(Art->Box(TEXT("card_hover"))).Visibility(EVisibility::HitTestInvisible))]
		];
	CardSpots.Add(Button);
	return SNew(SBox)
		.Visibility_Lambda([Now] { return Now() ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
		.WidthOverride_Lambda([this] { return FOptionalSize(WarHud::CardWide(Screen->Cards().Num())); })
		.HeightOverride_Lambda([this] { return FOptionalSize(WarHud::CardHeight(Screen->Cards().Num())); })
		[Button];
}

TSharedRef<SWidget> SWarScreen::TabStrip()
{
	// Under a frieze the tabs stand in the middle, each on a plate of its own.
	const auto Frieze = [this] { return Art->HasFrieze(); };
	const TSharedRef<SHorizontalBox> All = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < 3; ++Index)
	{
		const auto Now = [this, Index]
		{
			const TArray<FWarTab> Tabs = Screen->Tabs();
			return Tabs.IsValidIndex(Index) ? Tabs[Index] : FWarTab();
		};
		const auto OnPlate = [Now, Frieze] { return Now().bOpen && Frieze(); };
		All->AddSlot().AutoWidth().Padding(TAttribute<FMargin>::CreateLambda([Frieze] { return Frieze() ? FMargin(3.f, 0.f) : FMargin(0.f); }))
		[
			ShownWhen([Now] { return !Now().Button.IsNone(); },
				Named(FName(FString::Printf(TEXT("tab-%d"), Index)), SNew(SButton).ButtonStyle(&Art->Bare).IsFocusable(false).ContentPadding(0.f).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
				.OnClicked_Lambda([this, Now] { if (!Now().bOpen) { Screen->Press(Now().Button); } return FReply::Handled(); })
				[
					SNew(SOverlay)
					+ SOverlay::Slot()[ShownWhen([Now] { return Now().bOpen; }, SNew(SWarBacking).Brush(Art->Box(TEXT("tab_on"))))]
					+ SOverlay::Slot()[ShownWhen([Now, Frieze] { return !Now().bOpen && Frieze(); }, SNew(SWarBacking).Brush(Art->Box(TEXT("panel"))))]
					+ SOverlay::Slot().VAlign(VAlign_Center).Padding(TAttribute<FMargin>::CreateLambda([OnPlate] { return OnPlate() ? FMargin(34.f, 0.f) : FMargin(15.f, 0.f); }))
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
						[
							SNew(STextBlock).Visibility(EVisibility::HitTestInvisible)
							.Font_Lambda([OnPlate] { return OnPlate() ? FLook::Clean(FLook::Title(21.f)) : FLook::Title(19.f); })
							.ColorAndOpacity_Lambda([Now, OnPlate] { return FSlateColor(OnPlate() ? FLook::OnBrass : Now().bOpen ? FLook::Gold : FLook::Dim); })
							.Text_Lambda([Now] { return FText::FromString(Now().Name); })
						]
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(7.f, 0.f, 0.f, 0.f)
						[
							SNew(STextBlock).Visibility(EVisibility::HitTestInvisible)
							.Font_Lambda([OnPlate] { return OnPlate() ? FLook::Clean(FLook::Font(15.f, true)) : FLook::Font(15.f, true); })
							.ColorAndOpacity_Lambda([OnPlate] { return FSlateColor(OnPlate() ? FLook::OnBrass : FLook::Dim); })
							.Text_Lambda([Now] { return FText::FromString(Now().Key); })
						]
					]
				]))
		];
	}
	return SNew(SBox).HeightOverride_Lambda([Frieze] { return FOptionalSize(Frieze() ? 74.f : 42.f); })
	[
		SNew(SOverlay)
		+ SOverlay::Slot()[SNew(SWarBacking).Brush(Art->Picture(TEXT("frieze")))]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom)
		[
			// As wide as the strip under a frieze, so that the tabs can stand in its middle.
			SNew(SBox).WidthOverride_Lambda([Frieze] { return Frieze() ? FOptionalSize(PageWide + 20.f) : FOptionalSize(); }).HAlign(HAlign_Center)
			.HeightOverride_Lambda([Frieze] { return FOptionalSize(Frieze() ? 44.f : 42.f); })
			.Padding(TAttribute<FMargin>::CreateLambda([Frieze] { return Frieze() ? FMargin(0.f, 0.f, 0.f, 8.f) : FMargin(0.f); }))[All]
		]
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom)
		[
			SNew(SBox).HeightOverride(42.f)
			[
				Named(TEXT("close"), SNew(SButton).ButtonStyle(&Art->Bare).IsFocusable(false).VAlign(VAlign_Center).ContentPadding(FMargin(14.f, 0.f))
				.OnClicked_Lambda([this] { Screen->CloseDialog(); return FReply::Handled(); })[Words(TEXT("Esc"), 15.f, FLook::Pale)])
			]
		]
	];
}

TSharedRef<SWidget> SWarScreen::Well()
{
	const auto Over = [this]
	{
		const int32 Chosen = Screen->Cards().IndexOfByPredicate([](const FWarButton& Each) { return Each.bOn; });
		return CardAt(CardAt(OverCard) ? OverCard : FMath::Max(0, Chosen));
	};
	const auto IsMaking = [this] { return Screen->Dialog() == EWarDialog::Produce; };
	const auto Line = [this](FWords Text, const FLinearColor& Colour) { return ShownWhen([Text] { return !Text().IsEmpty(); }, Words(Text, 16.f, Colour, true)); };
	const TSharedRef<SWidget> About = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Title([Over] { return Over() ? Over()->Name : FString(); }, 20.f, PaleInk)]
		+ SVerticalBox::Slot().AutoHeight()[Line([Over] { return Over() ? Over()->Text : FString(); }, FLook::Pale)]
		+ SVerticalBox::Slot().AutoHeight()[Line([Over] { return Over() && !Over()->Requires.IsEmpty() ? TEXT("Requires: ") + Over()->Requires : FString(); }, FLook::Dim)]
		+ SVerticalBox::Slot().AutoHeight()[Line([Over] { return Over() ? Over()->Why : FString(); }, FLook::Ember)];
	return InWell(FMargin(WarHud::AboutEdge, 8.f),
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[SNew(SBox).HeightOverride(WarHud::AboutHigh)[About]]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
		[
			ShownWhen(IsMaking,
				SNew(SBox).HeightOverride(54.f)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth()[QueueRow(TEXT("page-queue"), PageQueue, 54.f)]
					+ SHorizontalBox::Slot().VAlign(VAlign_Center).Padding(6.f, 0.f, 0.f, 0.f)
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight()[ShownWhen([this] { return !Screen->Panel().Queue.IsEmpty(); }, Words([this] { return WarHud::ShortName(Screen->Panel().Doing); }, 15.f, FLook::Gold, true))]
						+ SVerticalBox::Slot().AutoHeight()[Words([this] { return FString(Screen->Panel().Queue.IsEmpty() ? TEXT("Ctrl+click makes a unit again and again") : TEXT("A click takes one out")); }, 15.f, FLook::Dim, true)]
					]
				])
		]);
}

TSharedRef<SWidget> SWarScreen::InWell(const FMargin& Padding, const TSharedRef<SWidget>& Inside)
{
	return SNew(SOverlay)
		+ SOverlay::Slot()[SNew(SWarBacking).Brush(Art->Picture(TEXT("well")))]
		+ SOverlay::Slot().Padding(Padding)[Inside];
}

TSharedRef<SWidget> SWarScreen::CardPage()
{
	const TSharedRef<SWrapBox> Cards = SNew(SWrapBox).PreferredSize(PageWide + 1.f).InnerSlotPadding(FVector2D(CardGap, CardGap));
	for (int32 Index = 0; Index < WarHud::MostCards; ++Index)
	{
		Cards->AddSlot()[Card(Index)];
	}
	return SNew(SBox).VAlign(VAlign_Bottom)
	[
		ShownWhen([this] { return Screen->Dialog() != EWarDialog::None && Screen->Dialog() != EWarDialog::Trade; },
			Framed(TEXT("slab"), 12.f,
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(TAttribute<FMargin>::CreateLambda([this] { return Art->HasFrieze() ? FMargin(-10.f, -10.f, -10.f, 9.f) : FMargin(-1.f, -1.f, -1.f, 9.f); }))[TabStrip()]
				+ SVerticalBox::Slot().AutoHeight()[Cards]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 9.f, 0.f, 0.f)[Well()]))
	];
}

TSharedRef<SWidget> SWarScreen::TradeCard(int32 Index, float Wide)
{
	const auto Now = [this, Index] { return Screen->Dialog() == EWarDialog::Trade ? CardAt(Index) : nullptr; };
	const auto IsOn = [Now] { return Now() && Now()->bOn; };
	return ShownWhen([Now] { return Now() != nullptr; },
		Named(FName(FString::Printf(TEXT("trade-%d"), Index)), SNew(SBox).WidthOverride(Wide).HeightOverride(46.f)
		[
			SNew(SButton)
			.ButtonStyle(&Art->Command)
			.IsFocusable(false)
			.ContentPadding(0.f)
			.HAlign(HAlign_Fill)
			.VAlign(VAlign_Fill)
			.OnClicked_Lambda([this, Now] { if (Now()) { Screen->Pick(FName(Now()->Id)); } return FReply::Handled(); })
			[
				SNew(SOverlay)
				+ SOverlay::Slot()[ShownWhen(IsOn, SNew(SImage).Image(Art->Box(TEXT("command_on"))).Visibility(EVisibility::HitTestInvisible))]
				+ SOverlay::Slot().VAlign(VAlign_Center).Padding(8.f, 0.f)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
					[
						ShownWhen([Now] { return Now() && !Now()->Icon.IsNone(); },
							SNew(SBox).WidthOverride(26.f).HeightOverride(22.f).Padding(FMargin(0.f, 0.f, 4.f, 0.f))
							[
								SNew(SImage).Image_Lambda([this, Now] { return Now() ? Art->Picture(FName(TEXT("icon_") + Now()->Icon.ToString())) : nullptr; })
							])
					]
					+ SHorizontalBox::Slot().VAlign(VAlign_Center)[Words([Now] { return Now() ? Now()->Name : FString(); }, 16.f, [IsOn] { return IsOn() ? FLook::Gold : FLook::Pale; })]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Bold([Now] { return Now() ? Now()->KeyText() : FString(); }, 15.f, [] { return FLook::Dim; })]
				]
			]
		]));
}

TSharedRef<SWidget> SWarScreen::TradePage()
{
	const auto Last = [this]() -> const FWarButton* { return Screen->Cards().IsEmpty() ? nullptr : &Screen->Cards().Last(); };
	const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	const auto AddRow = [&](const TCHAR* Asks, int32 First, int32 Count, float Wide)
	{
		const TSharedRef<SHorizontalBox> Line = SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(62.f)[Words(Asks, 16.f, FLook::Dim)]];
		for (int32 Index = First; Index < First + Count; ++Index)
		{
			Line->AddSlot().AutoWidth().Padding(0.f, 0.f, 4.f, 0.f)[TradeCard(Index, Wide)];
		}
		Rows->AddSlot().AutoHeight().Padding(0.f, 0.f, 0.f, 5.f)[Line];
	};
	AddRow(TEXT("Give"), 0, War::Resources, 114.f);
	AddRow(TEXT("For"), War::Resources, War::Resources, 114.f);
	AddRow(TEXT("Amount"), 2 * War::Resources, TradeAmounts, 74.f);
	return SNew(SBox).VAlign(VAlign_Bottom)
	[
		ShownWhen([this] { return Screen->Dialog() == EWarDialog::Trade; },
			Framed(TEXT("slab"), 12.f,
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(TAttribute<FMargin>::CreateLambda([this] { return Art->HasFrieze() ? FMargin(-10.f, -10.f, -10.f, 9.f) : FMargin(-1.f, -1.f, -1.f, 9.f); }))[TabStrip()]
				+ SVerticalBox::Slot().AutoHeight()[Rows]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
				[
					InWell(FMargin(14.f, 12.f),
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot().VAlign(VAlign_Center)
						[
							Words([Last] { return !Last() ? FString() : Last()->Why.IsEmpty() ? Last()->Text : Last()->Why; }, 17.f, [Last] { return Last() && !Last()->Why.IsEmpty() ? FLook::Ember : FLook::Gold; }, true)
						]
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
						[
							SNew(SBox).WidthOverride(130.f).HeightOverride(44.f)[Named(TEXT("do-trade"), PlainButton([] { return FString(TEXT("Trade  T")); }, 18.f, [this] { Screen->Pick(TEXT("trade")); }))]
						])
				]))
	];
}
