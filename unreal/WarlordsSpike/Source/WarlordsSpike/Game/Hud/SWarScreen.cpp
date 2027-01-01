#include "Game/Hud/SWarScreen.h"

#include "Framework/Application/SlateApplication.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Economy/WarMine.h"
#include "Game/Hud/SWarBacking.h"
#include "Game/Hud/SWarBar.h"
#include "Game/Hud/SWarCampaignMap.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SConstraintCanvas.h"
#include "Widgets/Layout/SGridPanel.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	constexpr int32 QueueShown = 6;
	constexpr int32 CrewShown = 5;
	constexpr int32 TilesShown = 12;
	constexpr int32 LinesShown = 8;
	constexpr double NewsLast = 8.0;  // seconds until the news step back
	constexpr double DotsEvery = 0.1; // seconds between two looks at where the bodies are on the map

	using FArt = FWarScreenArt;

	const FSlateBrush* White()
	{
		return FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));
	}

	bool ShiftDown()
	{
		return FSlateApplication::Get().GetModifierKeys().IsShiftDown();
	}

	FLinearColor OfHits(float Part)
	{
		return Part > 0.5f ? FArt::Green : Part > 0.25f ? FLinearColor(0.9f, 0.55f, 0.08f) : FLinearColor(0.85f, 0.1f, 0.05f);
	}

	/** The map: its picture, a dot for every body, the frame of the view. */
	class SWarMap : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SWarMap) {}
			SLATE_ARGUMENT(AWarScreen*, Screen)
		SLATE_END_ARGS()

		void Construct(const FArguments& Args)
		{
			Screen = Args._Screen;
			SetClipping(EWidgetClipping::ClipToBounds);
		}

		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(256.0, 256.0); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Room, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			const FVector2D Size = Room.GetLocalSize();
			if (Screen->MapPicture() && Ground.GetResourceObject() != Screen->MapPicture())
			{
				Ground.SetResourceObject(Screen->MapPicture());
				Ground.SetImageSize(FVector2D(256.0, 256.0));
			}
			const bool bPicture = Ground.GetResourceObject() != nullptr;
			FSlateDrawElement::MakeBox(Out, Layer, Room.ToPaintGeometry(), bPicture ? &Ground : White(), ESlateDrawEffect::None, bPicture ? FLinearColor::White : FLinearColor(0.05f, 0.09f, 0.05f));

			const UWarMatch* Match = Screen->Match();
			const UWarSight& Sight = *Match->GetWorld()->GetSubsystem<UWarSight>();
			if (Sight.Picture())
			{
				Fog.SetResourceObject(Sight.Picture());
				FSlateDrawElement::MakeBox(Out, ++Layer, Room.ToPaintGeometry(), &Fog, ESlateDrawEffect::None, FLinearColor::Black); // dark where its opacity is high
			}
			// A dot is two boxes, and an army is thousands of them in every frame: the dots are
			// looked up a few times a second and drawn as one piece.
			const double Now = FSlateApplication::Get().GetCurrentTime();
			const FSlateRenderTransform& ToWindow = Room.GetAccumulatedRenderTransform();
			const bool bLook = Now >= DotsAt || Now < DotsAt - DotsEvery;
			if (bLook)
			{
				DotsAt = Now + DotsEvery;
				Dots = WarHud::MapDots(*Match, Sight, Screen->Side(), Screen->MapView());
			}
			if (!Paint.IsValid())
			{
				Paint = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*White());
			}
			if (bLook || !(ToWindow == DrawnBy) || Size != DrawnSize)
			{
				DrawnBy = ToWindow;
				DrawnSize = Size;
				Quads.Reset();
				Order.Reset();
				// Under each other as before: buildings, black behind and colour over it, then units.
				for (int32 Pass = 0; Pass < 4; ++Pass)
				{
					const bool bUnits = Pass >= 2, bColour = Pass % 2 == 1;
					for (const FWarMapDot& Dot : Dots)
					{
						if (Dot.bUnit != bUnits)
						{
							continue;
						}
						const double Wide = Dot.Wide + (bColour ? 0.0 : 2.0);
						const FVector2f From(Dot.At * Size - FVector2D(Wide, Wide) * 0.5);
						const FColor Colour = (bColour ? Dot.Colour : FLinearColor::Black).ToFColor(true);
						const int32 First = Quads.Num();
						for (const FVector2f Corner : {FVector2f(0, 0), FVector2f(1, 0), FVector2f(1, 1), FVector2f(0, 1)})
						{
							Quads.Add(FSlateVertex::Make<ESlateVertexRounding::Enabled>(ToWindow, From + Corner * float(Wide), Corner, Colour));
						}
						Order.Append({SlateIndex(First), SlateIndex(First + 1), SlateIndex(First + 2), SlateIndex(First), SlateIndex(First + 2), SlateIndex(First + 3)});
					}
				}
			}
			if (Paint.IsValid() && !Quads.IsEmpty())
			{
				FSlateDrawElement::MakeCustomVerts(Out, Layer + 1, Paint, Quads, Order, nullptr, 0, 0);
			}
			else
			{
				for (const FWarMapDot& Dot : Dots) // no renderer to draw them as one
				{
					FSlateDrawElement::MakeBox(Out, Layer + (Dot.bUnit ? 4 : 2), Room.ToPaintGeometry(FVector2D(Dot.Wide, Dot.Wide), FSlateLayoutTransform(Dot.At * Size - FVector2D(Dot.Wide, Dot.Wide) * 0.5)), White(), ESlateDrawEffect::None, Dot.Colour);
				}
			}
			TArray<FVector2f> Corners;
			for (const FVector2D& Corner : Screen->MapFrame())
			{
				Corners.Add(FVector2f(Corner * Size));
			}
			if (Corners.Num() == 4)
			{
				Corners.Add(FVector2f(Corners[0]));
				FSlateDrawElement::MakeLines(Out, Layer + 5, Room.ToPaintGeometry(), Corners, ESlateDrawEffect::None, FArt::Pale, true, 1.5f);
			}
			return Layer + 5;
		}

		virtual FReply OnMouseButtonDown(const FGeometry& Room, const FPointerEvent& Event) override
		{
			const bool bOrder = Event.GetEffectingButton() == EKeys::RightMouseButton;
			if (bOrder || Event.GetEffectingButton() == EKeys::LeftMouseButton)
			{
				bLooking = !bOrder && !Screen->Player()->HasMode();
				Screen->MapClick(Under(Room, Event), bOrder, Event.IsShiftDown());
				return bLooking ? FReply::Handled().CaptureMouse(SharedThis(this)) : FReply::Handled();
			}
			return FReply::Handled();
		}

		virtual FReply OnMouseButtonDoubleClick(const FGeometry& Room, const FPointerEvent& Event) override { return OnMouseButtonDown(Room, Event); }

		virtual FReply OnMouseMove(const FGeometry& Room, const FPointerEvent& Event) override
		{
			if (bLooking && HasMouseCapture())
			{
				Screen->MapClick(Under(Room, Event), false, false);
			}
			return FReply::Handled();
		}

		virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override
		{
			bLooking = false;
			return FReply::Handled().ReleaseMouseCapture();
		}

	private:
		static FVector2D Under(const FGeometry& Room, const FPointerEvent& Event)
		{
			const FVector2D At = FVector2D(Room.AbsoluteToLocal(Event.GetScreenSpacePosition())) / FVector2D(Room.GetLocalSize());
			return FVector2D(FMath::Clamp(At.X, 0.0, 1.0), FMath::Clamp(At.Y, 0.0, 1.0));
		}

		AWarScreen* Screen = nullptr;
		bool bLooking = false;
		mutable FSlateBrush Ground, Fog;
		// The dots, as last looked up, and as drawn in the room the map had then.
		mutable TArray<FWarMapDot> Dots;
		mutable double DotsAt = 0.0;
		mutable FSlateResourceHandle Paint;
		mutable FSlateRenderTransform DrawnBy;
		mutable FVector2D DrawnSize = FVector2D::ZeroVector;
		mutable TArray<FSlateVertex> Quads;
		mutable TArray<SlateIndex> Order;
	};
}

void SWarScreen::Construct(const FArguments& Args)
{
	Screen = Args._Screen;
	Art = &Screen->Art();
	SetVisibility(EVisibility::SelfHitTestInvisible);
	ChildSlot
	[
		SNew(SOverlay)
		.Visibility(EVisibility::SelfHitTestInvisible)
		+ SOverlay::Slot()[SAssignNew(Canvas, SConstraintCanvas).Visibility(EVisibility::SelfHitTestInvisible)]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(80.f, 66.f, 0.f, 0.f)[TryPanel()]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(80.f, 110.f, 0.f, 0.f)[BenchPanel()]
		+ SOverlay::Slot()[StartMenu()]
		+ SOverlay::Slot()[SetupPage()]
		+ SOverlay::Slot()[CampaignPage()]
		+ SOverlay::Slot()[LevelChoice()]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(80.f, 66.f, 0.f, 0.f)[SoundPanel()]
		+ SOverlay::Slot()[Menu()]
		+ SOverlay::Slot()[EndOfMatch()]
	];
	const auto Side = [this] { return Screen->Match()->Side(Screen->Side()); };
	const auto IsFull = [Side] { return Side() && !Side()->Has(EWarCheat::NoLimit) && Side()->ArmyLimit > 0 && Side()->ArmyUsed >= Side()->ArmyLimit; };

	PutPlate(TEXT("army-size"), TEXT("next-production"));
	Put(TEXT("army-size"), SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(16.f, 0.f, 8.f, 0.f)[Image(Art->Picture(TEXT("icon_army")), 24.f)]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Bold([Side] { return Side() ? FString::FromInt(Side()->ArmyUsed) : FString(); }, 20.f, [IsFull] { return IsFull() ? FArt::Red : FArt::Pale; })]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(4.f, 2.f, 0.f, 0.f)[Words([Side] { return Side() && !Side()->Has(EWarCheat::NoLimit) ? FString::Printf(TEXT("/ %d"), Side()->ArmyLimit) : FString(); }, 15.f, FArt::Dim)]);
	const auto Small = [this](FName Id, TFunction<void()> Do, const TSharedRef<SWidget>& Inside)
	{
		return Named(Id, SNew(SButton).ButtonStyle(&Art->Bare).IsFocusable(false).VAlign(VAlign_Center).HAlign(HAlign_Center).ContentPadding(0.f).OnClicked_Lambda([Do] { Do(); return FReply::Handled(); })[Inside]);
	};
	Put(TEXT("idle-peasant"), Small(TEXT("idle"), [this] { Screen->SelectIdleBuilder(); }, SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Image(Art->Picture(TEXT("icon_repair")), 22.f)]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(5.f, 0.f)[Bold([this] { return FString::FromInt(Screen->IdleBuilders()); }, 20.f, [this] { return Screen->IdleBuilders() ? FArt::Gold : FArt::Dim; })]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Words(TEXT("idle"), 15.f, FArt::Dim)]));
	Put(TEXT("next-production"), Small(TEXT("next"), [this] { Screen->SelectProducer(); }, SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 3.f, 0.f)[Image(Art->Picture(TEXT("icon_build")), 18.f)]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Words(TEXT("Tab"), 15.f, FArt::Dim)]));
	PutPlate(TEXT("resource-bar"), TEXT("day-night"));
	Put(TEXT("resource-bar"), Stocks());
	Put(TEXT("day-night"), Clock());
	Put(TEXT("message-bar"), MessageBar());
	Put(TEXT("control-groups"), GroupColumn());
	Put(TEXT("status-line"), StatusLine());
	Put(TEXT("hero-portrait"), Hero());
	Put(TEXT("selection-panel"), Selection());
	Put(TEXT("command-grid"), CommandGrid());
	Put(TEXT("minimap"), Framed(TEXT("slab"), 9.f, SNew(SWarMap).Screen(Screen)));
	Put(TEXT("card-dialog"), CardPage());
	Put(TEXT("card-dialog"), TradePage());
	Put(TEXT("hero-sheet"), HeroSheet());
}

bool SWarScreen::Find(FName Id, FVector2D& At) const
{
	if (FString Province = Id.ToString(); Province.RemoveFromStart(TEXT("province-")))
	{
		return Etheria->Find(Province, At);
	}
	const auto Is = [&](const FWarButton& Each) { return Each.Id == Id; };
	const int32 Card = Screen->Cards().IndexOfByPredicate(Is), Button = Screen->Buttons().IndexOfByPredicate(Is);
	const bool bTrade = Card != INDEX_NONE && Screen->Dialog() == EWarDialog::Trade; // that page has cards of its own
	const TWeakPtr<SWidget>* Known = bTrade ? Spots.Find(FName(FString::Printf(TEXT("trade-%d"), Card))) : CardSpots.IsValidIndex(Card) ? &CardSpots[Card] : ButtonSpots.IsValidIndex(Button) ? &ButtonSpots[Button] : Spots.Find(Id);
	const TSharedPtr<SWidget> Widget = Known ? Known->Pin() : nullptr;
	if (!Widget || Widget->GetTickSpaceGeometry().GetLocalSize().X <= 0.f)
	{
		return false;
	}
	At = FVector2D(Widget->GetTickSpaceGeometry().GetAbsolutePositionAtCoordinates(FVector2f(0.5f, 0.5f)));
	return true;
}

TSharedRef<SWidget> SWarScreen::Named(FName Id, const TSharedRef<SWidget>& Inside)
{
	Spots.Add(Id, Inside);
	return Inside;
}

void SWarScreen::PutPlate(FName First, FName Last)
{
	const FBox2D From = Art->Region(First);
	const FBox2D All(From.Min, Art->Region(Last).Max);
	const double Side = FArt::Anchor(From);
	Canvas->AddSlot().Anchors(FAnchors(Side, 0.0)).Offset(FMargin(All.Min.X - Side * 1920.0, All.Min.Y, All.GetSize().X, All.GetSize().Y)).Alignment(FVector2D::ZeroVector)
		[Framed(TEXT("top"), 0.f, SNullWidget::NullWidget, TEXT("rim_top"))];
}

void SWarScreen::Put(FName Region, const TSharedRef<SWidget>& Widget)
{
	const FBox2D Box = Art->Region(Region);
	const double Side = FArt::Anchor(Box);
	Canvas->AddSlot()
		.Anchors(FAnchors(Side, 0.0))
		.Offset(FMargin(Box.Min.X - Side * 1920.0, Box.Min.Y, Box.GetSize().X, Box.GetSize().Y))
		.Alignment(FVector2D::ZeroVector)
		[Widget];
}

TSharedRef<SWidget> SWarScreen::Framed(FName Picture, float Padding, const TSharedRef<SWidget>& Inside, FName Rim, TFunction<void()> Do)
{
	const auto Stop = [Do](const FGeometry&, const FPointerEvent&) { if (Do) { Do(); } return FReply::Handled(); };
	return SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
		+ SOverlay::Slot()[SNew(SWarBacking).Brush(Art->Picture(Picture))]
		+ SOverlay::Slot()
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush")))
			.Padding(Padding)
			.OnMouseButtonDown_Lambda(Stop)
			.OnMouseDoubleClick_Lambda(Stop)
			[Inside]
		]
		+ SOverlay::Slot().Padding(-3.f)[SNew(SWarBacking).Brush(Art->Picture(Rim))]; // it lies over the edge
}

TSharedRef<SWidget> SWarScreen::Words(FWords Text, float Pixels, FColour Colour, bool bWrap)
{
	return SNew(STextBlock)
		.Visibility(EVisibility::HitTestInvisible)
		.Font(Pixels < 26.f ? FArt::Font(Pixels) : FArt::Title(Pixels))
		.AutoWrapText(bWrap)
		.OverflowPolicy(ETextOverflowPolicy::Ellipsis)
		.ColorAndOpacity_Lambda([Colour] { return FSlateColor(Colour()); })
		.Text_Lambda([Text] { return FText::FromString(Text()); });
}

TSharedRef<SWidget> SWarScreen::Words(FWords Text, float Pixels, const FLinearColor& Colour, bool bWrap)
{
	return Words(MoveTemp(Text), Pixels, [Colour] { return Colour; }, bWrap);
}

TSharedRef<SWidget> SWarScreen::Words(const TCHAR* Text, float Pixels, const FLinearColor& Colour)
{
	return SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font(Pixels < 26.f ? FArt::Font(Pixels) : FArt::Title(Pixels)).ColorAndOpacity(Colour).Text(FText::FromString(Text));
}

TSharedRef<SWidget> SWarScreen::Bold(FWords Text, float Pixels, FColour Colour, bool bWrap)
{
	return SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font(FArt::Font(Pixels, true)).AutoWrapText(bWrap).OverflowPolicy(ETextOverflowPolicy::Ellipsis)
		.ColorAndOpacity_Lambda([Colour] { return FSlateColor(Colour()); }).Text_Lambda([Text] { return FText::FromString(Text()); });
}

TSharedRef<SWidget> SWarScreen::Title(FWords Text, float Pixels, FColour Colour)
{
	return SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font(FArt::Title(Pixels)).OverflowPolicy(ETextOverflowPolicy::Ellipsis)
		.ColorAndOpacity_Lambda([Colour] { return FSlateColor(Colour()); }).Text_Lambda([Text] { return FText::FromString(Text()); });
}

TSharedRef<SWidget> SWarScreen::PlainButton(FWords Text, float Pixels, TFunction<void()> Do, FShown Lit)
{
	return SNew(SButton)
		.ButtonStyle(&Art->Plain)
		.IsFocusable(false) // the keyboard stays with the game
		.HAlign(HAlign_Center)
		.VAlign(VAlign_Center)
		.ContentPadding(FMargin(8.f, 2.f))
		.OnClicked_Lambda([Do] { Do(); return FReply::Handled(); })
		[
			Words(MoveTemp(Text), Pixels, [Lit] { return Lit && Lit() ? FArt::Gold : FArt::Pale; })
		];
}

TSharedRef<SWidget> SWarScreen::ShownWhen(FShown Shown, const TSharedRef<SWidget>& Inside)
{
	return SNew(SBox).Visibility_Lambda([Shown] { return Shown() ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })[Inside];
}

TSharedRef<SWidget> SWarScreen::Image(const FSlateBrush* Brush, float Size)
{
	return SNew(SBox).WidthOverride(Size).HeightOverride(Size).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(Brush)];
}

const FSlateBrush* SWarScreen::FaceOf(FName Type) const
{
	const FSlateBrush* Own = Art->Face(Type);
	FString Race, Upgrade, Building, Level;
	if (!Own && Type.ToString().Split(TEXT("/"), &Race, &Upgrade) && Upgrade.Split(TEXT("-level-"), &Building, &Level))
	{
		return Art->Face(FName(Building)); // a next level nobody drew shows the building
	}
	return Own || !Art->IsHero(Type) ? Own : Art->Picture(TEXT("hero")); // his card has no painting of its own: the picture of the hero plate
}

TSharedRef<SWidget> SWarScreen::Face(TFunction<FName()> Type, FWords Name, float Letters)
{
	const auto Now = [this, Type]() -> const FSlateBrush*
	{
		const FString Id = Type().ToString();
		return Id.StartsWith(TEXT("mine-")) ? Art->Picture(FName(TEXT("icon_") + Id.RightChop(5))) : Id.StartsWith(TEXT("form-")) ? Art->Picture(FName(TEXT("icon_") + Id)) : FaceOf(FName(Id));
	};
	return SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
		[
			ShownWhen([this, Now] { return Now() && !Art->Covers(Now()); }, SNew(SScaleBox).Stretch(EStretch::ScaleToFit)[SNew(SImage).Image_Lambda(Now)])
		]
		+ SOverlay::Slot()
		[
			// A painting is seen whole; where the room is wider, its edges go on.
			ShownWhen([this, Now] { return Art->Covers(Now()); }, SNew(SOverlay)
				+ SOverlay::Slot()
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot()[SNew(SImage).Image_Lambda([this, Now] { return Art->Strip(Now(), 0); })]
					+ SHorizontalBox::Slot()[SNew(SImage).Image_Lambda([this, Now] { return Art->Strip(Now(), 1); })]
				]
				+ SOverlay::Slot()[SNew(SScaleBox).Stretch(EStretch::ScaleToFit).VAlign(VAlign_Top)[SNew(SImage).Image_Lambda(Now)]])
		]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
		[
			ShownWhen([Now] { return Now() == nullptr; }, Title([Name] { return WarHud::Initials(Name()); }, Letters, [Type] { return FArt::OfType(Type()); }))
		];
}

TSharedRef<SWidget> SWarScreen::Tile(float Size, TFunction<FName()> Type, FWords Name, FWords Count, TFunction<float()> Part, FShown Lit, TFunction<void()> Do, bool bWork)
{
	return SNew(SBox).WidthOverride(Size).HeightOverride(Size)
	[
		SNew(SButton).ButtonStyle(&Art->Card).IsFocusable(false).ContentPadding(1.f).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
		.OnClicked_Lambda([Do] { Do(); return FReply::Handled(); })
		[
			SNew(SOverlay)
			+ SOverlay::Slot()[SNew(SImage).Image(Art->Picture(TEXT("card_back")))]
			+ SOverlay::Slot().Padding(2.f, 2.f, 2.f, 5.f)[Face(Type, Name, Size * 0.36f)]
			+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0.f, 1.f, 4.f, 0.f)[Bold(Count, 16.f, [] { return FArt::Pale; })]
			+ SOverlay::Slot().VAlign(VAlign_Bottom).Padding(1.f)[SNew(SWarBar).Height(6.f).Part(Part).Colour([bWork](float Now) { return bWork ? FArt::Brass : OfHits(Now); })]
			+ SOverlay::Slot()[ShownWhen([Lit] { return Lit && Lit(); }, SNew(SImage).Image(Art->Box(TEXT("card_hover"))).Visibility(EVisibility::HitTestInvisible))]
		]
	];
}

TSharedRef<SWidget> SWarScreen::MessageBar()
{
	const auto Shown = [this] { return Screen->Messages().Shown(); };
	return SNew(SBox).HAlign(HAlign_Center)
	[
		ShownWhen([Shown] { return Shown() != nullptr; },
			SNew(SBorder).BorderImage(Art->Picture(TEXT("toast"))).Padding(0.f)
			.ColorAndOpacity_Lambda([this] { return FLinearColor(1.f, 1.f, 1.f, Screen->NewsAge() < NewsLast ? 1.f : 0.5f); })
			[
				Named(TEXT("news"), SNew(SButton)
				.ButtonStyle(&Art->Bare)
				.IsFocusable(false)
				.VAlign(VAlign_Center)
				.ContentPadding(FMargin(56.f, 0.f))
				.OnClicked_Lambda([this] { Screen->LastMessage(); return FReply::Handled(); })
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
					[
						Words([Shown] { return Shown() ? Shown()->Text : FString(); }, 20.f, [Shown] { return Shown() && Shown()->bAlarm ? FArt::Red : FArt::Pale; })
					]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(12.f, 2.f, 0.f, 0.f)
					[
						Words([this, Shown]
						{
							const FWarMessages& News = Screen->Messages();
							const FString Key = Shown() && Shown()->Place.IsZero() ? TEXT("Space: older news") : TEXT("Space: go there");
							return News.Number() < News.Num() ? FString::Printf(TEXT("%s, %d of %d"), *Key, News.Number(), News.Num()) : Key;
						}, 15.f, FArt::Dim)
					]
				])
			])
	];
}

TSharedRef<SWidget> SWarScreen::Stocks()
{
	const TSharedRef<SHorizontalBox> All = SNew(SHorizontalBox);
	for (const EWarResource Kind : {EWarResource::Gold, EWarResource::Metal, EWarResource::Stone, EWarResource::Crystal})
	{
		const auto Side = [this] { return Screen->Match()->Side(Screen->Side()); };
		All->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Center)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Image(Art->Picture(FName(FString(TEXT("icon_")) + War::Name(Kind))), 24.f)]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(7.f, 0.f, 0.f, 0.f)
			[
				// Another colour when full: what the mines pay now is lost.
				Bold([Side, Kind] { return Side() ? FString::FromInt(Side()->Stock[Kind]) : FString(); }, 19.f, [Side, Kind] { return Side() && Side()->Stock[Kind] >= Side()->StockLimit ? FArt::Ember : FArt::Pale; })
			]
		];
	}
	return All;
}

TSharedRef<SWidget> SWarScreen::Clock()
{
	return SNew(SHorizontalBox).Visibility(EVisibility::HitTestInvisible)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(4.f, 0.f, 6.f, 0.f)
		[
			SNew(SBox).WidthOverride(20.f).HeightOverride(20.f)[SNew(SImage).Image_Lambda([this] { return Art->Picture(Screen->Weather().IsNight() ? TEXT("icon_night") : TEXT("icon_day")); })]
		]
		+ SHorizontalBox::Slot().VAlign(VAlign_Center)
		[
			Bold([this]
			{
				const FString Time = WarHud::Clock(Screen->Match()->Seconds());
				const float Factor = Screen->Speeds().IsValidIndex(Screen->Speed()) ? Screen->Speeds()[Screen->Speed()].Factor : 1.f;
				return Factor == 1.f ? Time : FString::Printf(TEXT("%s \xD7%s"), *Time, *FString::SanitizeFloat(Factor, 0));
			}, 18.f, [] { return FArt::Gold; })
		];
}

TSharedRef<SWidget> SWarScreen::Row(TFunction<const TPair<FString, FString>*()> Line, float Pixels, float Wide, bool bRight, float Value)
{
	return ShownWhen([Line] { return Line() != nullptr; },
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, Value > Pixels ? 3.f : 0.f, 0.f, 0.f)[SNew(SBox).WidthOverride(Wide)[Words([Line] { return Line() ? Line()->Key : FString(); }, Pixels, FArt::Dim)]]
		+ SHorizontalBox::Slot().HAlign(bRight ? HAlign_Right : HAlign_Fill).VAlign(VAlign_Center)[Bold([Line] { return Line() ? Line()->Value : FString(); }, FMath::Max(Pixels, Value), [] { return FArt::Number; })]);
}

TSharedRef<SWidget> SWarScreen::Hero()
{
	const auto Now = [this]() -> const FWarHeroPanel& { return Screen->HeroPanel(); };
	const auto Bar = [this](TFunction<float()> Part, TFunction<FLinearColor(float)> Colour, FWords Text)
	{
		return SNew(SOverlay)
			+ SOverlay::Slot()[SNew(SWarBar).Height(20.f).Part(MoveTemp(Part)).Colour(MoveTemp(Colour))]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Bold(MoveTemp(Text), 15.f, [] { return FArt::Pale; })];
	};
	const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox);
	for (int32 Index = 0; Index < 4; ++Index)
	{
		Lines->AddSlot().AutoHeight()[SNew(SBox).HeightOverride(25.f)[Row([Now, Index] { return Now().Lines.IsValidIndex(Index) ? &Now().Lines[Index] : nullptr; }, 16.f, 88.f, false, 21.f)]];
	}
	return ShownWhen([Now] { return !Now().Name.IsEmpty(); },
		Framed(TEXT("hero_plate"), 11.f, SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush"))).Padding(0.f)
		.ColorAndOpacity_Lambda([Now] { return Now().bFallen ? FLinearColor(0.45f, 0.45f, 0.45f) : FLinearColor::White; })
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().Padding(0.f, 0.f, 15.f, 0.f)
			[
				SNew(SBox).WidthOverride(146.f)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight()
					[
						Named(TEXT("hero"), SNew(SBox).HeightOverride(146.f)
						[
							SNew(SOverlay)
							+ SOverlay::Slot()[SNew(SImage).Image(Art->Picture(TEXT("card_back")))]
							+ SOverlay::Slot()[Face([Now] { return Now().Type; }, [Now] { return Now().Name; }, 50.f)]
							+ SOverlay::Slot()[SNew(SImage).Image(Art->Box(TEXT("card")))]
							+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(6.f, 0.f)
							[
								SNew(SBox).WidthOverride(32.f).HeightOverride(40.f)
								[
									SNew(SBorder).BorderImage(Art->Picture(TEXT("level"))).Padding(FMargin(0.f, 0.f, 0.f, 6.f)).HAlign(HAlign_Center).VAlign(VAlign_Center)
									[Bold([Now] { return FString::FromInt(Now().Level); }, 19.f, [] { return FArt::Pale; })]
								]
							]
							+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom)
							[
								// What he wears and carries.
								SNew(SBox).WidthOverride(48.f).HeightOverride(34.f)
								[
									Named(TEXT("items"), SNew(SButton).ButtonStyle(&Art->Command).IsFocusable(false).ContentPadding(FMargin(4.f, 0.f)).VAlign(VAlign_Center)
									.OnClicked_Lambda([this] { Screen->OpenItems(!Screen->IsItemsOpen()); return FReply::Handled(); })
									[
										SNew(SHorizontalBox)
										+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Bold([] { return FString(TEXT("O")); }, 15.f, [this] { return Screen->IsItemsOpen() ? FArt::Gold : FArt::Pale; })]
										+ SHorizontalBox::Slot().HAlign(HAlign_Right).VAlign(VAlign_Center)[Image(Art->Picture(TEXT("icon_items")), 22.f)]
									])
								]
							]
							+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(4.f, 0.f)[Bold([] { return FString(TEXT("H")); }, 15.f, [] { return FArt::Pale; })]
						])
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)
					[
						Bar([Now] { return Now().MaxHits > 0.f ? Now().Hits / Now().MaxHits : 0.f; }, OfHits, [Now] { return FString::Printf(TEXT("%d / %d"), FMath::CeilToInt32(Now().Hits), FMath::CeilToInt32(Now().MaxHits)); })
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
					[
						ShownWhen([Now] { return Now().MaxMana > 0.f; },
							Bar([Now] { return Now().MaxMana > 0.f ? Now().Mana / Now().MaxMana : -1.f; }, [](float) { return FArt::Blue; }, [Now] { return FString::Printf(TEXT("%d / %d"), FMath::FloorToInt32(Now().Mana), FMath::CeilToInt32(Now().MaxMana)); }))
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
					[
						ShownWhen([Now] { return Now().MaxMana <= 0.f; }, Words([Now] { return Now().Doing; }, 15.f, FArt::Dim))
					]
				]
			]
			+ SHorizontalBox::Slot()
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().VAlign(VAlign_Center)[Title([Now] { return Now().Name; }, 25.f, [] { return FArt::Pale; })]
					+ SHorizontalBox::Slot().AutoWidth().Padding(0.f, 0.f, 4.f, 0.f)
					[
						// How far he converts, on the ground; lit while it is shown.
						SNew(SBox).WidthOverride(48.f).HeightOverride(34.f)
						[
							Named(TEXT("radius"), SNew(SButton).ButtonStyle(&Art->Command).IsFocusable(false).ContentPadding(FMargin(4.f, 0.f)).VAlign(VAlign_Center)
							.OnClicked_Lambda([this] { Screen->ShowRadius(!Screen->IsRadiusOn()); return FReply::Handled(); })
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Bold([] { return FString(TEXT("R")); }, 15.f, [this] { return Screen->IsRadiusOn() ? FArt::Gold : FArt::Pale; })]
								+ SHorizontalBox::Slot().HAlign(HAlign_Right).VAlign(VAlign_Center)[Image(Art->Picture(TEXT("icon_radius")), 22.f)]
							])
						]
					]
					+ SHorizontalBox::Slot().AutoWidth()
					[
						// All about him.
						SNew(SBox).WidthOverride(48.f).HeightOverride(34.f)
						[
							Named(TEXT("sheet"), SNew(SButton).ButtonStyle(&Art->Command).IsFocusable(false).ContentPadding(FMargin(4.f, 0.f)).VAlign(VAlign_Center)
							.OnClicked_Lambda([this] { Screen->OpenSheet(!Screen->IsSheetOpen()); return FReply::Handled(); })
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Bold([] { return FString(TEXT("I")); }, 15.f, [] { return FArt::Pale; })]
								+ SHorizontalBox::Slot().HAlign(HAlign_Right).VAlign(VAlign_Center)[Image(Art->Picture(TEXT("icon_sheet")), 22.f)]
							])
						]
					]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 8.f)[Words([Now] { return Now().Title; }, 16.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight()[Lines]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 2.f)[SNew(SWarBar).Height(9.f).Part([Now] { return Now().Part; }).Colour([](float) { return FArt::Brass; })]
				+ SVerticalBox::Slot().AutoHeight()[Words([Now] { return Now().Experience; }, 15.f, FArt::Dim)]
			]
		], TEXT("rim"), [this] { Screen->SelectHero(); }));
}

TSharedRef<SWidget> SWarScreen::HeroSheet()
{
	const auto Now = [this]() -> const FWarHeroPanel& { return Screen->HeroPanel(); };
	const TSharedRef<SVerticalBox> Attributes = SNew(SVerticalBox), Skills = SNew(SVerticalBox);
	for (int32 Index = 0; Index < War::Attributes; ++Index)
	{
		Attributes->AddSlot().AutoHeight().Padding(0.f, 5.f)[Row([Now, Index] { return Now().Attributes.IsValidIndex(Index) ? &Now().Attributes[Index] : nullptr; }, 18.f, 170.f, true)];
	}
	for (int32 Index = 0; Index < War::Skills; ++Index)
	{
		Skills->AddSlot().AutoHeight().Padding(0.f, 2.f)[Row([Now, Index] { return Now().Skills.IsValidIndex(Index) ? &Now().Skills[Index] : nullptr; }, 18.f, 170.f, true)];
	}
	const auto Pale = [] { return FArt::Pale; };
	return ShownWhen([this] { return Screen->IsSheetOpen(); },
		Framed(TEXT("sheet"), 28.f,
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()
			[
				SNew(SBox).WidthOverride(290.f)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight()[Title([Now] { return Now().Name; }, 30.f, Pale)]
					+ SVerticalBox::Slot().AutoHeight()[Words([Now] { return Now().bFallen ? Now().Title + TEXT(", fallen") : Now().Title; }, 17.f, FArt::Dim)]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 12.f, 0.f, 26.f)
					[
						SNew(SOverlay)
						+ SOverlay::Slot()[SNew(SWarBar).Height(24.f).Part([Now] { return Now().Part; }).Colour([](float) { return FArt::Brass; })]
						+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Bold([Now] { return Now().Experience; }, 15.f, Pale)]
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot()[Title([] { return FString(TEXT("Attributes")); }, 22.f, Pale)]
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Bold([Now] { return Now().Points ? FString::Printf(TEXT("%d points"), Now().Points) : FString(); }, 16.f, [] { return FArt::Gold; })]
					]
					+ SVerticalBox::Slot().AutoHeight()[Attributes]
					+ SVerticalBox::Slot().AutoHeight()[ShownWhen([Now] { return Now().Points > 0; }, Words(TEXT("Points are spent after the match"), 15.f, FArt::Dim))]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 12.f, 0.f, 4.f)[Title([] { return FString(TEXT("Skills")); }, 22.f, Pale)]
					+ SVerticalBox::Slot().AutoHeight()[Skills]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 10.f, 0.f, 0.f)[ShownWhen([Now] { return !Now().Abilities.IsEmpty(); }, Words([Now] { return FString::Join(Now().Abilities, TEXT(", ")); }, 16.f, FArt::Gold, true))]
				]
			]
			+ SHorizontalBox::Slot().Padding(24.f, 0.f, 0.f, 0.f)
			[
				SNew(SOverlay)
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom)
				[
					ShownWhen([this, Now] { return Art->IsHero(Now().Type); }, SNew(SBox).HeightOverride(690.f)[SNew(SScaleBox).Stretch(EStretch::ScaleToFit)[SNew(SImage).Image(Art->Picture(TEXT("body")))]])
				]
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
				[
					ShownWhen([this, Now] { return !Art->IsHero(Now().Type); }, SNew(SBox).WidthOverride(420.f).HeightOverride(420.f)[Face([Now] { return Now().Type; }, [Now] { return Now().Name; }, 120.f)])
				]
				+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top)
				[
					Named(TEXT("close-sheet"), SNew(SButton).ButtonStyle(&Art->Bare).IsFocusable(false).ContentPadding(4.f)
					.OnClicked_Lambda([this] { Screen->OpenSheet(false); return FReply::Handled(); })[Words(TEXT("I or Esc closes"), 16.f, FArt::Dim)])
				]
			]));
}

TSharedRef<SWidget> SWarScreen::SelectionPicture()
{
	const auto Panel = [this]() -> const FWarPanel& { return Screen->Panel(); };
	const auto Type = [this, Panel]
	{
		const TArray<TWeakObjectPtr<UWarBody>>& Chosen = Screen->Player()->Selection();
		const UWarMine* Mine = Panel().Kind != FWarPanel::EKind::Mine || Chosen.IsEmpty() ? nullptr : Cast<UWarMine>(Chosen[0].Get());
		return Mine ? FName(FString(TEXT("mine-")) + War::Name(Mine->Kind)) : Panel().Type;
	};
	return SNew(SBox).WidthOverride(106.f)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SBox).HeightOverride(100.f)
			[
				SNew(SOverlay)
				+ SOverlay::Slot()[SNew(SImage).Image(Art->Picture(TEXT("card_back")))]
				+ SOverlay::Slot().Padding(4.f)[Face(Type, [Panel] { return Panel().Title; }, 40.f)]
				+ SOverlay::Slot()[SNew(SImage).Image(Art->Box(TEXT("card")))]
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
		[
			SNew(SOverlay)
			+ SOverlay::Slot()[SNew(SWarBar).Height(20.f).Part([Panel] { return Panel().MaxHits > 0.f ? Panel().Hits / Panel().MaxHits : -1.f; }).Colour(OfHits)]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Bold([Panel] { return FString::Printf(TEXT("%d / %d"), FMath::CeilToInt32(Panel().Hits), FMath::CeilToInt32(Panel().MaxHits)); }, 15.f, [] { return FArt::Pale; })]
		]
	];
}

TSharedRef<SWidget> SWarScreen::QueueRow(const FString& Name, int32 Slots, float Size)
{
	const TSharedRef<SHorizontalBox> All = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < Slots; ++Index)
	{
		const auto Slot = [this, Index]() -> const FWarSlot* { return Screen->Panel().Queue.IsValidIndex(Index) ? &Screen->Panel().Queue[Index] : nullptr; };
		const auto Type = [this, Slot] { return Slot() ? Slot()->Face() : FName(); };
		All->AddSlot().AutoWidth().Padding(0.f, 0.f, 5.f, 0.f)
		[
			Named(FName(FString::Printf(TEXT("%s-%d"), *Name, Index + 1)), SNew(SBox).WidthOverride(Size).HeightOverride(Size)
			[
				SNew(SOverlay)
				+ SOverlay::Slot()[SNew(SImage).Image(Art->Box(TEXT("command_none")))]
				+ SOverlay::Slot()
				[
					ShownWhen([Slot] { return Slot() != nullptr; },
						SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush"))).Padding(0.f)
						.OnMouseButtonDown_Lambda([this, Index](const FGeometry&, const FPointerEvent&) { Screen->CancelQueued(Index); return FReply::Handled(); }) // the right button too
						[
							Tile(Size, Type, [Slot] { return Slot() ? Slot()->Name : FString(); }, [] { return FString(); }, [Slot, Index] { return Slot() && Index == 0 ? Slot()->Part : -1.f; }, [Index] { return Index == 0; }, [this, Index] { Screen->CancelQueued(Index); }, true)
						])
				]
			])
		];
	}
	All->AddSlot().AutoWidth().VAlign(VAlign_Center)
	[
		Words([this, Slots] { const int32 More = Screen->Panel().Queue.Num() - Slots; return More > 0 ? FString::Printf(TEXT("+%d "), More) : FString(); }, 16.f, FArt::Pale)
	];
	return All;
}

TSharedRef<SWidget> SWarScreen::CrewRow()
{
	const TSharedRef<SHorizontalBox> All = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < CrewShown; ++Index)
	{
		const auto Slot = [this, Index]() -> const FWarSlot* { return Screen->Panel().Crew.IsValidIndex(Index) ? &Screen->Panel().Crew[Index] : nullptr; };
		All->AddSlot().AutoWidth().Padding(0.f, 0.f, 5.f, 0.f)
		[
			ShownWhen([Slot] { return Slot() != nullptr; },
				Tile(56.f, [Slot] { return Slot() ? Slot()->What : FName(); }, [Slot] { return Slot() ? Slot()->Name : FString(); }, [] { return FString(); }, [Slot] { return Slot() ? Slot()->Part : -1.f; }, nullptr, [this, Index] { Screen->LetOut(Index); }))
		];
	}
	return All;
}

TSharedRef<SWidget> SWarScreen::GroupTiles()
{
	// Large while five types or fewer fit in one row, else two rows of six.
	const auto Rows = [this](int32 Columns, float Size)
	{
		const TSharedRef<SGridPanel> Grid = SNew(SGridPanel);
		for (int32 Index = 0; Index < (Columns == 5 ? 5 : TilesShown); ++Index)
		{
			const auto Now = [this, Index]() -> const FWarTile* { return Screen->Panel().Tiles.IsValidIndex(Index) ? &Screen->Panel().Tiles[Index] : nullptr; };
			Grid->AddSlot(Index % Columns, Index / Columns).Padding(0.f, 0.f, 5.f, 5.f)
			[
				ShownWhen([Now] { return Now() != nullptr; },
					Named(FName(FString::Printf(TEXT("tile-%d-%d"), Columns, Index + 1)), Tile(Size, [Now] { return Now() ? Now()->Type : FName(); }, [Now] { return Now() ? Now()->Name : FString(); }, [Now] { return Now() ? FString::FromInt(Now()->Count) : FString(); },
						[Now] { return Now() && Now()->MaxHits > 0.f ? Now()->Hits / Now()->MaxHits : -1.f; }, nullptr, [this, Now] { if (Now()) { Screen->NarrowTo(FName(Now()->Type), ShiftDown()); } })))
			];
		}
		return Grid;
	};
	const auto IsFew = [this] { return Screen->Panel().Tiles.Num() <= 5; };
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[ShownWhen(IsFew, Rows(5, 63.f))]
		+ SVerticalBox::Slot().AutoHeight()[ShownWhen([IsFew] { return !IsFew(); }, Rows(6, 52.f))];
}

TSharedRef<SWidget> SWarScreen::Selection()
{
	const auto Panel = [this]() -> const FWarPanel& { return Screen->Panel(); };
	const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox);
	for (int32 Index = 0; Index < LinesShown; ++Index)
	{
		// Looked up in one place, for all rows work out the same list.
		const TSharedRef<TPair<FString, FString>> Kept = MakeShared<TPair<FString, FString>>();
		Lines->AddSlot().AutoHeight().Padding(0.f, 1.f)
		[
			Row([Panel, Index, Kept]() -> const TPair<FString, FString>*
			{
				const TArray<TPair<FString, FString>> All = Panel().Rows();
				if (!All.IsValidIndex(Index)) { return nullptr; }
				*Kept = All[Index];
				return &*Kept;
			}, 16.f, 76.f)
		];
	}
	Lines->AddSlot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)[ShownWhen([Panel] { return !Panel().Doing.IsEmpty(); }, Words([Panel] { return Panel().Doing; }, 16.f, FArt::Gold, true))];
	Lines->AddSlot().AutoHeight().Padding(0.f, 4.f)
	[
		ShownWhen([Panel] { return Panel().Part >= 0.f; }, SNew(SWarBar).Part([Panel] { return Panel().Part; }).Colour([](float) { return FArt::Brass; }))
	];
	const auto IsShown = [this, Panel]
	{
		// The hero has his own plate, and the page of a building tells what it does.
		const bool bOwnHero = Panel().Kind == FWarPanel::EKind::Unit && Panel().bOwn && Panel().bHero;
		return Panel().Kind != FWarPanel::EKind::None && !bOwnHero && Screen->Dialog() != EWarDialog::Produce && Screen->Dialog() != EWarDialog::Trade;
	};
	return SNew(SOverlay)
		+ SOverlay::Slot().VAlign(VAlign_Bottom).Padding(0.f, -200.f, 0.f, 0.f) // it grows upwards
		[
			ShownWhen(IsShown,
				SNew(SBox).MinDesiredHeight(200.f)
				[
					Framed(TEXT("army"), 12.f,
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight()[Title([Panel] { return Panel().Title; }, 22.f, [Panel] { return Panel().bEnemy ? FArt::Red : FArt::Pale; })]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 7.f)
						[
							Words([Panel] { return Panel().Kind == FWarPanel::EKind::Group ? FString(TEXT("Click picks a type, Shift+click drops it")) : Panel().Subtitle(); }, 15.f, FArt::Dim)
						]
						+ SVerticalBox::Slot().AutoHeight()[ShownWhen([Panel] { return Panel().Kind == FWarPanel::EKind::Group; }, GroupTiles())]
						+ SVerticalBox::Slot().AutoHeight()
						[
							ShownWhen([Panel] { return Panel().Kind != FWarPanel::EKind::Group; },
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().AutoWidth().Padding(0.f, 0.f, 12.f, 0.f)[SelectionPicture()]
								+ SHorizontalBox::Slot()[Lines])
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)[ShownWhen([Panel] { return !Panel().Queue.IsEmpty(); }, QueueRow(TEXT("queue"), QueueShown, 48.f))]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)[ShownWhen([Panel] { return !Panel().Crew.IsEmpty(); }, CrewRow())])
				])
		];
}

const FWarButton* SWarScreen::ButtonAt(int32 Index) const
{
	return Screen->Buttons().IsValidIndex(Index) ? &Screen->Buttons()[Index] : nullptr;
}

const FWarButton* SWarScreen::CardAt(int32 Index) const
{
	return Screen->Cards().IsValidIndex(Index) ? &Screen->Cards()[Index] : nullptr;
}

TSharedRef<SWidget> SWarScreen::CommandButton(int32 Index)
{
	const auto Now = [this, Index] { return ButtonAt(Index); };
	const TSharedRef<SWidget> Button = SNew(SButton)
		.ButtonStyle(&Art->Command)
		.IsFocusable(false)
		.ContentPadding(0.f)
		.HAlign(HAlign_Fill)
		.VAlign(VAlign_Fill)
		.OnHovered_Lambda([this, Index] { OverButton = Index; })
		.OnUnhovered_Lambda([this, Index] { OverButton = OverButton == Index ? INDEX_NONE : OverButton; })
		.OnClicked_Lambda([this, Now] { if (Now()) { Screen->Press(FName(Now()->Id), ShiftDown()); } return FReply::Handled(); })
		[
			SNew(SOverlay)
			+ SOverlay::Slot()[ShownWhen([this, Now] { return Now() && Screen->IsLit(*Now()); }, SNew(SImage).Image(Art->Box(TEXT("command_on"))).Visibility(EVisibility::HitTestInvisible))]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
			[
				SNew(SBox).WidthOverride(32.f).HeightOverride(32.f)[SNew(SImage).Image_Lambda([this, Now] { return Now() ? Art->Picture(FName(TEXT("icon_") + Now()->Icon.ToString())) : nullptr; })]
			]
			+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(5.f, 0.f, 0.f, 1.f)[Bold([Now] { return Now() ? Now()->KeyText() : FString(); }, 16.f, [] { return FArt::Pale; })]
		];
	ButtonSpots.Add(Button);
	return SNew(SBox).WidthOverride(62.f).HeightOverride(56.f)
	[
		SNew(SOverlay)
		+ SOverlay::Slot()[ShownWhen([Now] { return Now() == nullptr; }, SNew(SImage).Image(Art->Box(TEXT("command_none"))))]
		+ SOverlay::Slot()
		[
			ShownWhen([Now] { return Now() != nullptr; },
				SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush"))).Padding(0.f)
				.ColorAndOpacity_Lambda([Now] { return Now() && !Now()->Why.IsEmpty() ? FLinearColor(0.42f, 0.42f, 0.42f) : FLinearColor::White; })[Button])
		]
	];
}

TSharedRef<SWidget> SWarScreen::CommandGrid()
{
	const TSharedRef<SGridPanel> Grid = SNew(SGridPanel);
	for (int32 Index = 0; Index < WarHud::GridButtons; ++Index)
	{
		Grid->AddSlot(Index % 4, Index / 4).Padding(0.f, 0.f, 5.f, 5.f)[CommandButton(Index)];
	}
	return ShownWhen([this] { return !Screen->Buttons().IsEmpty(); }, Framed(TEXT("slab"), 11.f, Grid));
}

TSharedRef<SWidget> SWarScreen::GroupColumn()
{
	const TSharedRef<SVerticalBox> Column = SNew(SVerticalBox);
	for (int32 Slot = 1; Slot <= FWarGroups::Slots; ++Slot)
	{
		const auto Now = [this, Slot]() -> const FWarGroupTile& { return Screen->Group(Slot); };
		Column->AddSlot().AutoHeight().HAlign(HAlign_Left)
		[
			ShownWhen([Now] { return Now().Count > 0; },
				SNew(SBox).Padding(FMargin(0.f, 0.f, 0.f, 8.f))
				[
					SNew(SOverlay)
					+ SOverlay::Slot()
					[
						Named(FName(FString::Printf(TEXT("group-%d"), Slot)), Tile(52.f, [Now] { return Now().Type; }, [Now] { return WarHud::NameOf(Now().Type); }, [] { return FString(); }, [Now] { return Now().Part; }, [Now] { return Now().bChosen; }, [this, Slot] { Screen->RecallGroup(Slot); }))
					]
					+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(5.f, 1.f)[Bold([Slot] { return FString::FromInt(Slot); }, 15.f, [] { return FArt::Gold; })]
					+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(4.f, 6.f)[Bold([Now] { return FString::FromInt(Now().Count); }, 16.f, [] { return FArt::Pale; })]
				])
		];
	}
	Column->AddSlot().AutoHeight().HAlign(HAlign_Left)
	[
		ShownWhen([this] { return Screen->FreeSlot() > 0; },
			SNew(SBox).WidthOverride(52.f).HeightOverride(52.f)
			[
				Named(TEXT("save-group"), SNew(SButton).ButtonStyle(&Art->Card).IsFocusable(false).ContentPadding(0.f).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
				.OnClicked_Lambda([this] { Screen->SaveGroup(Screen->FreeSlot(), false); return FReply::Handled(); })
				[
					SNew(SOverlay)
					+ SOverlay::Slot()[SNew(SImage).Image(Art->Box(TEXT("command_none")))]
					+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Ctrl"), 15.f, FArt::Pale)]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words([this] { return FString::Printf(TEXT("+ %d"), Screen->FreeSlot()); }, 15.f, FArt::Pale)]
					]
				])
			])
	];
	return Column;
}

FString SWarScreen::StatusText() const
{
	const FWarButton* Over = ButtonAt(OverButton);
	if (Screen->IsWarning() || !Over)
	{
		return Screen->Status();
	}
	TArray<FString> Parts = {FString::Printf(TEXT("%s (%s)"), *Over->Name, *Over->KeyText())};
	if (!Over->Text.IsEmpty())
	{
		Parts.Add(Over->Text);
	}
	if (!(Over->Price == FWarCost()))
	{
		Parts.Add(WarHud::PriceText(Over->Price));
	}
	if (!Over->Why.IsEmpty())
	{
		Parts.Add(Over->Why);
	}
	return FString::Join(Parts, TEXT("   "));
}

TSharedRef<SWidget> SWarScreen::StatusLine()
{
	return SNew(SBox).VAlign(VAlign_Bottom).HAlign(HAlign_Left).Visibility(EVisibility::HitTestInvisible)
	[
		ShownWhen([this] { return !StatusText().IsEmpty(); },
			SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.004f, 0.004f, 0.005f, 0.8f)).Padding(FMargin(12.f, 6.f))
			[
				SNew(SBox).MaxDesiredWidth(492.f)
				[
					Words([this] { return StatusText(); }, 16.f, [this] { return Screen->IsWarning() || (ButtonAt(OverButton) && !ButtonAt(OverButton)->Why.IsEmpty()) ? FArt::Red : FArt::Pale; }, true)
				]
			])
	];
}

TSharedRef<SWidget> SWarScreen::Menu()
{
	const auto Row = [this](FWords Text, TFunction<void()> Do) { return SNew(SBox).HeightOverride(46.f)[PlainButton(MoveTemp(Text), 21.f, MoveTemp(Do))]; };
	const TSharedRef<SHorizontalBox> Speeds = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < Screen->Speeds().Num(); ++Index)
	{
		Speeds->AddSlot().Padding(2.f, 0.f)
		[
			SNew(SBox).HeightOverride(40.f)
			[
				PlainButton([this, Index] { return Screen->Speeds()[Index].Name; }, 15.f, [this, Index] { Screen->SetSpeed(Index); }, [this, Index] { return Screen->Speed() == Index; })
			]
		];
	}
	const TSharedRef<SVerticalBox> Cheats = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 8.f, 0.f, 2.f)[Words(TEXT("Rules of your side in this test"), 17.f, FArt::Dim)];
	for (int32 Index = 0; Index < int32(EWarCheat::Count); ++Index)
	{
		Cheats->AddSlot().AutoHeight().Padding(0.f, 2.f)[CheatButton(Index, [this, Index] { return Screen->HasCheat(EWarCheat(Index)); }, [this, Index] { Screen->SwitchCheat(EWarCheat(Index)); }, 17.f)];
	}
	return ShownWhen([this] { return Screen->IsMenuOpen(); },
		SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.55f)).HAlign(HAlign_Center).VAlign(VAlign_Center)
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()[
			SNew(SBox).WidthOverride(560.f)
			[
				Framed(TEXT("menu"), 34.f,
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 14.f)[Words(TEXT("Paused"), 34.f, FArt::Gold)]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Go on (Esc)")); }, [this] { Screen->OpenMenu(false); })]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 10.f, 0.f, 4.f)[Words(TEXT("Speed"), 17.f, FArt::Dim)]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 10.f)[Speeds]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([this] { return TEXT("Camera: ") + Screen->CameraName(); }, [this] { Screen->NextCamera(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([this] { return TEXT("Blood: ") + Screen->BloodName(); }, [this] { Screen->NextBlood(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Sound (F9)")); }, [this] { Screen->OpenSound(true); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Camera, sizes, day and weather (F10)")); }, [this] { Screen->OpenTry(true); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 10.f)[ShownWhen([this] { return Screen->IsTest(); }, Cheats)]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Start again")); }, [this] { Screen->Restart(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([this] { return FString(Screen->Campaign().IsFighting() ? TEXT("Map of Etheria") : TEXT("Start menu")); }, [this] { Screen->GoToStart(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Quit")); }, [this] { Screen->Quit(); })])
			]]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
			[ShownWhen([this] { return Screen->IsTest(); }, SNew(SBox).WidthOverride(380.f)[Framed(TEXT("menu"), 32.f, TestTools())])]
		]);
}

TSharedRef<SWidget> SWarScreen::TryPanel()
{
	const auto Button = [this](FWords Text, TFunction<void()> Do, FShown Lit = nullptr) { return SNew(SBox).HeightOverride(42.f)[PlainButton(MoveTemp(Text), 19.f, MoveTemp(Do), MoveTemp(Lit))]; };
	const TSharedRef<SHorizontalBox> Angles = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < Screen->Cameras().Num(); ++Index)
	{
		Angles->AddSlot().Padding(2.f, 0.f)
		[
			Button([this, Index] { const TArray<int32> All = Screen->Cameras(); return All.IsValidIndex(Index) ? FString::Printf(TEXT("%d\u00B0"), All[Index]) : FString(); },
				[this, Index] { Screen->SetCamera(Index); }, [this, Index] { return Screen->Camera() == Index; })
		];
	}
	const TSharedRef<SHorizontalBox> Sizes = SNew(SHorizontalBox);
	for (const int32 Percent : {60, 70, 80, 90, 100})
	{
		Sizes->AddSlot().Padding(2.f, 0.f)
		[
			SNew(SBox).HeightOverride(36.f)[PlainButton([Percent] { return FString::FromInt(Percent); }, 16.f, [this, Percent] { Screen->SetBuildPercent(Percent); }, [Percent] { return War::BuildPercent() == Percent; })]
		];
	}
	const TSharedRef<SHorizontalBox> Times = SNew(SHorizontalBox), Skies = SNew(SHorizontalBox);
	for (const TPair<EWarTime, const TCHAR*>& Each : {TPair<EWarTime, const TCHAR*>(EWarTime::Cycle, TEXT("By turns")), {EWarTime::Day, TEXT("Day")}, {EWarTime::Night, TEXT("Night")}})
	{
		Times->AddSlot().Padding(2.f, 0.f)[Button([Each] { return FString(Each.Value); }, [this, Each] { Screen->SetTime(Each.Key); }, [this, Each] { return Screen->Weather().Time() == Each.Key; })];
	}
	for (const TPair<EWarSky, const TCHAR*>& Each : {TPair<EWarSky, const TCHAR*>(EWarSky::Turns, TEXT("By turns")), {EWarSky::Fine, TEXT("Fine")}, {EWarSky::Light, TEXT("Light")}, {EWarSky::Storm, TEXT("Storm")}})
	{
		Skies->AddSlot().Padding(2.f, 0.f)[Button([Each] { return FString(Each.Value); }, [this, Each] { Screen->SetSky(Each.Key); }, [this, Each] { return Screen->Weather().Sky() == Each.Key; })];
	}
	const TSharedRef<SHorizontalBox> Ranges = SNew(SHorizontalBox);
	for (const TPair<bool, const TCHAR*>& Each : {TPair<bool, const TCHAR*>(true, TEXT("On")), {false, TEXT("Off")}})
	{
		Ranges->AddSlot().Padding(2.f, 0.f)[Button([Each] { return FString(Each.Value); }, [this, Each] { Screen->ShowRanges(Each.Key); }, [this, Each] { return Screen->AreRangesOn() == Each.Key; })];
	}
	const auto Weather = [this]
	{
		const UWarWeather& Now = Screen->Weather();
		const TCHAR* Rain = Now.Rain() == EWarRain::Storm ? TEXT("storm") : Now.Rain() == EWarRain::Light ? TEXT("light rain") : TEXT("fine weather");
		return FString::Printf(TEXT("Now: %s, %s"), Now.IsNight() ? TEXT("night") : TEXT("day"), Rain);
	};
	return ShownWhen([this] { return Screen->IsTryOpen(); },
		SNew(SBox).WidthOverride(400.f)
		[
			Framed(TEXT("menu"), 24.f,
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Camera (F7)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 14.f)[Angles]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Size of buildings and mines (-  =)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().Padding(2.f, 0.f)[Button([] { return FString(TEXT("-")); }, [this] { Screen->SetBuildPercent(War::BuildPercent() - 5); })]
					+ SHorizontalBox::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Words([] { return FString::Printf(TEXT("%d%%"), War::BuildPercent()); }, 26.f, FArt::Gold)]
					+ SHorizontalBox::Slot().Padding(2.f, 0.f)[Button([] { return FString(TEXT("+")); }, [this] { Screen->SetBuildPercent(War::BuildPercent() + 5); })]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 14.f)[Sizes]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Day and night (F6)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 14.f)[Times]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Weather (F5)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Skies]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 14.f)[Words(Weather, 17.f, FArt::Pale)]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("How far they shoot (F8)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 14.f)[Ranges]
				+ SVerticalBox::Slot().AutoHeight()[Button([] { return FString(TEXT("Close (F10)")); }, [this] { Screen->OpenTry(false); })])
		]);
}

TSharedRef<SWidget> SWarScreen::LevelChoice()
{
	const TSharedRef<SVerticalBox> All = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 18.f)[Words(TEXT("How strong is the computer?"), 34.f, FArt::Gold)];
	for (int32 Index = 0; Index < Screen->Levels().Num(); ++Index)
	{
		const FWarButton& Level = Screen->Levels()[Index];
		All->AddSlot().AutoHeight().Padding(0.f, 4.f)
		[
			SNew(SBox).HeightOverride(58.f)
			[
				PlainButton([this, Index]
				{
					const FWarButton& Each = Screen->Levels()[Index];
					return FString::Printf(TEXT("%d  %s%s\n%s"), Index + 1, *Each.Name, Each.Id == Screen->LastLevel() ? TEXT(" (Enter)") : TEXT(""), *Each.Text);
				}, 17.f, [this, Id = Level.Id] { Screen->ChooseLevel(Id); }, [this, Id = Level.Id] { return Screen->LastLevel() == Id; })
			]
		];
	}
	return ShownWhen([this] { return Screen->AsksLevel(); },
		SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.55f)).HAlign(HAlign_Center).VAlign(VAlign_Center)
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SBox).WidthOverride(620.f)[Framed(TEXT("menu"), 34.f, All)]
		]);
}

TSharedRef<SWidget> SWarScreen::HeroAtTheEnd()
{
	const TSharedRef<SVerticalBox> All = SNew(SVerticalBox);
	for (int32 Index = 0; Index < 3; ++Index)
	{
		All->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 2.f)
		[
			Words([this, Index] { return Screen->Growth().Lines.IsValidIndex(Index) ? Screen->Growth().Lines[Index] : FString(); }, 19.f, Index == 1 ? FArt::Gold : FArt::Pale)
		];
	}
	const auto Block = [&](TArray<FWarButton> WarHud::FGrowth::* Which, int32 Most, int32 InRow, FVector2f Size, float Pixels)
	{
		for (int32 First = 0; First < Most; First += InRow)
		{
			const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
			for (int32 Index = First; Index < FMath::Min(First + InRow, Most); ++Index)
			{
				const auto Button = [this, Which, Index] { const TArray<FWarButton>& Now = Screen->Growth().*Which; return Now.IsValidIndex(Index) ? &Now[Index] : nullptr; };
				const auto Say = [Button]
				{
					const FWarButton* Now = Button();
					return Now ? FString::Printf(TEXT("%s  %s\n%s"), *Now->Key.GetDisplayName(false).ToString(), *Now->Name, Now->bOn || Now->Why.StartsWith(TEXT("Waits")) || Now->Why.StartsWith(TEXT("After")) ? *Now->Why : *Now->Text) : FString();
				};
				const TSharedRef<STextBlock> Text = StaticCastSharedRef<STextBlock>(Words(Say, Pixels, [Button] { return Button() && Button()->bOn ? FArt::Green : Button() && Button()->Why.IsEmpty() ? FArt::Gold : FArt::Dim; }));
				Text->SetWrapTextAt(Size.X - 16.f);
				Text->SetJustification(ETextJustify::Center);
				Row->AddSlot().AutoWidth().Padding(3.f)
				[
					ShownWhen([Button] { return Button() != nullptr; },
						SNew(SBox).WidthOverride(Size.X).HeightOverride(Size.Y)
						[
							SNew(SButton).ButtonStyle(&Art->Plain).IsFocusable(false).HAlign(HAlign_Center).VAlign(VAlign_Center).ContentPadding(FMargin(6.f, 2.f))
							.OnClicked_Lambda([this, Button] { if (Button()) { Screen->Raise(Button()->Id); } return FReply::Handled(); })
							[
								Text
							]
						])
				];
			}
			All->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, First ? 0.f : 6.f, 0.f, 0.f)[Row];
		}
	};
	Block(&WarHud::FGrowth::Buttons, WarHud::GrowthButtons, 4, {224.f, 68.f}, 15.f);
	Block(&WarHud::FGrowth::Skills, War::Skills, 5, {178.f, 46.f}, 14.f);
	Block(&WarHud::FGrowth::Abilities, WarHud::AbilityButtons, 4, {224.f, 72.f}, 14.f);
	Block(&WarHud::FGrowth::Spells, WarHud::SpellButtons, 3, {302.f, 112.f}, 14.f);
	const auto Heading = [&](TArray<FWarButton> WarHud::FGrowth::* Which, const TCHAR* Text)
	{
		All->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 8.f, 0.f, 0.f)[ShownWhen([this, Which] { return !(Screen->Growth().*Which).IsEmpty(); }, Words(Text, 19.f, FArt::Pale))];
	};
	Heading(&WarHud::FGrowth::Members, TEXT("His retinue"));
	Block(&WarHud::FGrowth::Members, WarHud::RetinueButtons, 4, {224.f, 68.f}, 14.f);
	Heading(&WarHud::FGrowth::Recruits, TEXT("Who may join"));
	Block(&WarHud::FGrowth::Recruits, WarHud::RetinueButtons, 4, {224.f, 68.f}, 14.f);
	Block(&WarHud::FGrowth::Pages, 1, 1, {302.f, 46.f}, 14.f);
	return ShownWhen([this] { return !Screen->Growth().Lines.IsEmpty(); }, All);
}

TSharedRef<SWidget> SWarScreen::EndOfMatch()
{
	const auto Won = [this] { return Screen->End() == WarHud::EEnd::Victory; };
	const auto Row = [this](const TCHAR* Text, TFunction<void()> Do) { return SNew(SBox).HeightOverride(46.f)[PlainButton([Text] { return FString(Text); }, 21.f, MoveTemp(Do))]; };
	return ShownWhen([this] { return Screen->ShowsEnd(); },
		SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.6f)).HAlign(HAlign_Center).VAlign(VAlign_Center)
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SBox).WidthOverride(1010.f)
			[
				Framed(TEXT("menu"), 40.f,
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words([Won] { return FString(Won() ? TEXT("Victory") : TEXT("Defeat")); }, 60.f, [Won] { return Won() ? FArt::Gold : FArt::Red; })]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 6.f, 0.f, 24.f)
					[
						Words([this, Won] { return (Won() ? WarHud::Rival(*Screen->Match(), Screen->Side()) + TEXT(" has nothing left to fight with") : FString(TEXT("You have nothing left to fight with"))) + TEXT(", after ") + WarHud::Clock(Screen->Match()->Seconds()); }, 19.f, FArt::Pale)
					]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[ShownWhen([this] { return Screen->Campaign().IsFighting(); }, Words([this] { return Screen->Campaign().About(); }, 26.f, FArt::Gold))]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 24.f)[HeroAtTheEnd()]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)
					[
						Named(TEXT("end-go"), SNew(SBox).HeightOverride(46.f)[PlainButton([this] { return FString(Screen->Campaign().IsFighting() ? TEXT("Back to Etheria (Enter)") : TEXT("Play again (Enter)")); }, 21.f, [this] { Screen->AfterEnd(); })])
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row(TEXT("Look at the map"), [this] { Screen->WatchOn(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[ShownWhen([this] { return !Screen->Campaign().IsFighting(); }, Row(TEXT("Start menu"), [this] { Screen->GoToStart(); }))]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row(TEXT("Quit"), [this] { Screen->Quit(); })])
			]
		]);
}
