#include "Game/Hud/SWarScreen.h"

#include "Framework/Application/SlateApplication.h"
#include "Game/Economy/WarMine.h"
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
#include "Widgets/SBoxPanel.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	constexpr int32 CardColumns = 4;
	constexpr int32 MostCards = 12;
	constexpr int32 TradeAmounts = 6;
	constexpr int32 QueueShown = 6;
	constexpr int32 CrewShown = 4;
	constexpr int32 TilesShown = 12;
	constexpr int32 LinesShown = 8;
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

	/** A bar that is filled from the left; nothing below 0. */
	class SWarBar : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SWarBar) : _Height(10.f) {}
			SLATE_ARGUMENT(float, Height)
			SLATE_ARGUMENT(TFunction<float()>, Part)
			SLATE_ARGUMENT(TFunction<FLinearColor(float)>, Colour)
		SLATE_END_ARGS()

		void Construct(const FArguments& Args)
		{
			Height = Args._Height;
			Part = Args._Part;
			Colour = Args._Colour;
			SetVisibility(EVisibility::HitTestInvisible);
		}

		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(20.0, Height); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Room, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			const float Now = Part();
			if (Now >= 0.f)
			{
				const FVector2D Size = Room.GetLocalSize();
				FSlateDrawElement::MakeBox(Out, Layer, Room.ToPaintGeometry(), White(), ESlateDrawEffect::None, FLinearColor(0.15f, 0.07f, 0.015f));
				FSlateDrawElement::MakeBox(Out, Layer + 1, Room.ToPaintGeometry(Size - FVector2D(2.0, 2.0), FSlateLayoutTransform(FVector2D(1.0, 1.0))), White(), ESlateDrawEffect::None, FLinearColor(0.006f, 0.002f, 0.001f));
				FSlateDrawElement::MakeBox(Out, Layer + 2, Room.ToPaintGeometry(FVector2D((Size.X - 2.0) * FMath::Min(Now, 1.f), Size.Y - 2.0), FSlateLayoutTransform(FVector2D(1.0, 1.0))), White(), ESlateDrawEffect::None, Colour(Now));
			}
			return Layer + 2;
		}

	private:
		float Height = 10.f;
		TFunction<float()> Part;
		TFunction<FLinearColor(float)> Colour;
	};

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
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0.f, 110.f, 16.f, 0.f)[TryPanel()]
		+ SOverlay::Slot()[StartMenu()]
		+ SOverlay::Slot()[LevelChoice()]
		+ SOverlay::Slot()[Menu()]
		+ SOverlay::Slot()[EndOfMatch()]
	];
	const auto Icon = [this](const TCHAR* Name, float Size) { return Image(Art->Picture(Name), Size); };

	Put(TEXT("army-size"), Framed(TEXT("counter"), 8.f,
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Icon(TEXT("icon_army"), 26.f)]
		+ SHorizontalBox::Slot().Padding(8.f, 0.f).VAlign(VAlign_Center)
		[
			Words([this]
			{
				const AWarSide* Side = Screen->Match()->Side(Screen->Side());
				return !Side ? FString() : Side->Has(EWarCheat::NoLimit) ? FString::Printf(TEXT("Army %d"), Side->ArmyUsed) : FString::Printf(TEXT("Army %d / %d"), Side->ArmyUsed, Side->ArmyLimit);
			}, 21.f, [this]
			{
				const AWarSide* Side = Screen->Match()->Side(Screen->Side());
				return Side && Side->ArmyLimit > 0 && Side->ArmyUsed >= Side->ArmyLimit ? FArt::Red : FArt::Pale;
			})
		]));
	Put(TEXT("idle-peasant"), PlainButton([this] { return FString::Printf(TEXT(".  Idle %d"), Screen->IdleBuilders()); }, 20.f, [this] { Screen->SelectIdleBuilder(); }));
	Put(TEXT("next-production"), PlainButton([] { return FString(TEXT("Tab")); }, 20.f, [this] { Screen->SelectProducer(); }));
	Put(TEXT("message-bar"), MessageBar());
	Put(TEXT("day-night"), Framed(TEXT("counter"), 8.f, SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
		[
			SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
			[
			Words([this]
			{
				const FString Time = WarHud::Clock(Screen->Match()->Seconds()) + (Screen->Weather().IsNight() ? TEXT("  Night") : TEXT("  Day"));
				return Screen->Speeds().IsValidIndex(Screen->Speed()) && Screen->Speeds()[Screen->Speed()].Factor != 1.f
					? FString::Printf(TEXT("%s  x%s"), *Time, *FString::SanitizeFloat(Screen->Speeds()[Screen->Speed()].Factor, 0)) : Time;
			}, 21.f, FArt::Pale)
			]
		]));
	Put(TEXT("resource-bar"), Stocks());
	Put(TEXT("card-dialog"), CardDialog());
	Put(TEXT("card-dialog"), TradeDialog());
	Put(TEXT("control-groups"), GroupRow());
	Put(TEXT("status-line"), StatusLine());

	// The block at the bottom left has one frame behind its regions.
	const FBox2D Face = Art->Region(TEXT("hero-portrait")), Orders = Art->Region(TEXT("command-grid"));
	const FBox2D Block(Face.Min - FVector2D(14.0, 14.0), Orders.Max + FVector2D(14.0, 18.0));
	Canvas->AddSlot().Offset(FMargin(Block.Min.X, Block.Min.Y, Block.GetSize().X, Block.GetSize().Y)).Alignment(FVector2D::ZeroVector)[Framed(TEXT("frame"), 0.f, SNullWidget::NullWidget)];
	Put(TEXT("hero-portrait"), Portrait());
	Put(TEXT("selection-panel"), Selection());
	Put(TEXT("stance-gems"), Gems());
	Put(TEXT("command-grid"), CommandGrid());
	Put(TEXT("minimap"), Framed(TEXT("frame"), 20.f, SNew(SWarMap).Screen(Screen)));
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

TSharedRef<SWidget> SWarScreen::Framed(FName Picture, float Padding, const TSharedRef<SWidget>& Inside)
{
	const auto Stop = [](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); };
	return SNew(SBorder)
		.BorderImage(Art->Box(Picture))
		.Padding(Padding)
		.OnMouseButtonDown_Lambda(Stop)
		.OnMouseDoubleClick_Lambda(Stop)
		[Inside];
}

TSharedRef<SWidget> SWarScreen::Words(FWords Text, float Pixels, FColour Colour, bool bWrap)
{
	return SNew(STextBlock)
		.Visibility(EVisibility::HitTestInvisible)
		.Font(FArt::Font(Pixels))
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
	return SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font(FArt::Font(Pixels)).ColorAndOpacity(Colour).Text(FText::FromString(Text));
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

TSharedRef<SWidget> SWarScreen::Face(TFunction<FName()> Type, FWords Name, float Size, float Letters, FColour Colour)
{
	const auto Now = [this, Type] { return Art->Face(Type()); };
	return SNew(SBox).WidthOverride(Size).HeightOverride(Size).Visibility(EVisibility::HitTestInvisible)
	[
		SNew(SOverlay)
		+ SOverlay::Slot()[ShownWhen([Now] { return Now() != nullptr; }, SNew(SImage).Image_Lambda(Now))]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
		[
			ShownWhen([Now] { return Now() == nullptr; }, Words([Name] { return WarHud::Initials(Name()); }, Letters, Colour))
		]
	];
}

TSharedRef<SWidget> SWarScreen::MessageBar()
{
	const auto Shown = [this] { return Screen->Messages().Shown(); };
	return SNew(SBox).VAlign(VAlign_Top)
	[
		ShownWhen([Shown] { return Shown() != nullptr; },
			SNew(SButton)
			.ButtonStyle(&Art->Plain)
			.IsFocusable(false)
			.ContentPadding(FMargin(14.f, 10.f))
			.OnClicked_Lambda([this] { Screen->LastMessage(); return FReply::Handled(); })
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().VAlign(VAlign_Center)
				[
					Words([Shown] { return Shown() ? Shown()->Text : FString(); }, 21.f, [Shown] { return Shown() && Shown()->bAlarm ? FArt::Red : FArt::Pale; })
				]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
				[
					Words([this] { return FString::Printf(TEXT("%d of %d   Space"), Screen->Messages().Number(), Screen->Messages().Num()); }, 15.f, FArt::Dim)
				]
			])
	];
}

TSharedRef<SWidget> SWarScreen::Stocks()
{
	const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	for (const EWarResource Kind : {EWarResource::Gold, EWarResource::Metal, EWarResource::Stone, EWarResource::Crystal})
	{
		const FLinearColor Colour = FLinearColor(FColor::FromHex(Kind == EWarResource::Gold ? TEXT("ffcc53") : Kind == EWarResource::Metal ? TEXT("ff9972") : Kind == EWarResource::Stone ? TEXT("c9d4df") : TEXT("c5a1ff")));
		const auto Side = [this] { return Screen->Match()->Side(Screen->Side()); };
		Row->AddSlot().Padding(2.f, 0.f)
		[
			Framed(TEXT("counter"), 5.f,
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Image(Art->Picture(FName(FString(TEXT("icon_")) + War::Name(Kind))), 20.f)]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(3.f, 0.f, 0.f, 0.f)
				[
					Words([Side, Kind] { return Side() ? FString::FromInt(Side()->Stock[Kind]) : FString(); }, 18.f, Colour)
				]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(1.f, 4.f, 0.f, 0.f)
				[
					// Red when full: what the mines pay now is lost.
					Words([Side] { return Side() ? FString::Printf(TEXT("/%d"), Side()->StockLimit) : FString(); }, 11.f,
						[Side, Kind] { return Side() && Side()->Stock[Kind] >= Side()->StockLimit ? FArt::Red : FArt::Dim; })
				])
		];
	}
	return Row;
}

TSharedRef<SWidget> SWarScreen::Portrait()
{
	const auto Hero = [this] { return Screen->Hero(); };
	return SNew(SBorder)
		.BorderImage(Art->Box(TEXT("panel")))
		.Padding(10.f)
		.ColorAndOpacity_Lambda([Hero] { return Hero() ? FLinearColor::White : FLinearColor(0.35f, 0.35f, 0.35f); })
		.OnMouseButtonDown_Lambda([this](const FGeometry&, const FPointerEvent&) { Screen->SelectHero(); return FReply::Handled(); })
		.OnMouseDoubleClick_Lambda([this](const FGeometry&, const FPointerEvent&) { Screen->SelectHero(); return FReply::Handled(); })
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().HAlign(HAlign_Center)[SNew(SBox).WidthOverride(154.f).HeightOverride(205.f)[SNew(SImage).Image(Art->Picture(TEXT("hero")))]]
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 4.f, 0.f, 2.f)
			[
				Words([Hero] { return Hero() ? FString::Printf(TEXT("Hero (H)  %d / %d"), FMath::CeilToInt32(Hero()->Hits), FMath::CeilToInt32(Hero()->MaxHits)) : FString(TEXT("No hero")); }, 16.f, FArt::Pale)
			]
			+ SVerticalBox::Slot().AutoHeight()[SNew(SWarBar).Part([Hero] { return Hero() ? Hero()->Hits / Hero()->MaxHits : -1.f; }).Colour(OfHits)]
		];
}

TSharedRef<SWidget> SWarScreen::SelectionPicture()
{
	const auto Panel = [this]() -> const FWarPanel& { return Screen->Panel(); };
	const auto IsMine = [Panel] { return Panel().Kind == FWarPanel::EKind::Mine; };
	const auto MineIcon = [this]() -> const FSlateBrush*
	{
		const TArray<TWeakObjectPtr<UWarBody>>& Chosen = Screen->Player()->Selection();
		const UWarMine* Mine = Chosen.IsEmpty() ? nullptr : Cast<UWarMine>(Chosen[0].Get());
		return Mine ? Art->Picture(FName(FString(TEXT("icon_")) + War::Name(Mine->Kind))) : nullptr;
	};
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SBox).WidthOverride(116.f).HeightOverride(116.f)
			[
				SNew(SBorder).BorderImage(Art->Box(TEXT("panel"))).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(4.f)
				[
					SNew(SOverlay)
					+ SOverlay::Slot()[ShownWhen([Panel] { return Panel().bHero; }, SNew(SBox).WidthOverride(80.f).HeightOverride(106.f)[SNew(SImage).Image(Art->Picture(TEXT("hero")))])]
					+ SOverlay::Slot()[ShownWhen(IsMine, SNew(SBox).WidthOverride(72.f).HeightOverride(72.f)[SNew(SImage).Image_Lambda(MineIcon)])]
					+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
					[
						ShownWhen([Panel, IsMine] { return !Panel().bHero && !IsMine(); },
							Face([Panel] { return FName(Panel().Type); }, [Panel] { return Panel().Title; }, 104.f, 46.f, [Panel] { return Panel().bEnemy ? FArt::Red : FArt::OfType(Panel().Type); }))
					]
				]
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[SNew(SWarBar).Part([Panel] { return Panel().MaxHits > 0.f ? Panel().Hits / Panel().MaxHits : -1.f; }).Colour(OfHits)];
}

TSharedRef<SWidget> SWarScreen::QueueRow()
{
	const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < QueueShown; ++Index)
	{
		const auto Slot = [this, Index]() -> const FWarSlot* { return Screen->Panel().Queue.IsValidIndex(Index) ? &Screen->Panel().Queue[Index] : nullptr; };
		Row->AddSlot().AutoWidth().Padding(0.f, 0.f, 3.f, 0.f)
		[
			ShownWhen([Slot] { return Slot() != nullptr; },
				SNew(SBox).WidthOverride(40.f).HeightOverride(44.f)
				[
					SNew(SBorder)
					.BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush")))
					.Padding(0.f)
					.OnMouseButtonDown_Lambda([this, Index](const FGeometry&, const FPointerEvent&) { Screen->CancelQueued(Index); return FReply::Handled(); }) // the right button too
					[
						SNew(SButton)
						.ButtonStyle(&Art->Card)
						.IsFocusable(false)
						.HAlign(HAlign_Center)
						.VAlign(VAlign_Center)
						.ContentPadding(0.f)
						.OnClicked_Lambda([this, Index] { Screen->CancelQueued(Index); return FReply::Handled(); })
						[
							Face([Slot] { return Slot() ? Slot()->What : NAME_None; }, [Slot] { return Slot() ? Slot()->Name : FString(); }, 34.f, 15.f, [Slot] { return Slot() ? FArt::OfType(Slot()->What) : FArt::Pale; })
						]
					]
				])
		];
	}
	Row->AddSlot().AutoWidth().VAlign(VAlign_Center)
	[
		Words([this] { const int32 More = Screen->Panel().Queue.Num() - QueueShown; return More > 0 ? FString::Printf(TEXT("+%d"), More) : FString(); }, 16.f, FArt::Pale)
	];
	return Row;
}

TSharedRef<SWidget> SWarScreen::CrewRow()
{
	const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < CrewShown; ++Index)
	{
		const auto Slot = [this, Index]() -> const FWarSlot* { return Screen->Panel().Crew.IsValidIndex(Index) ? &Screen->Panel().Crew[Index] : nullptr; };
		Row->AddSlot().AutoWidth().Padding(0.f, 0.f, 3.f, 0.f)
		[
			ShownWhen([Slot] { return Slot() != nullptr; },
				SNew(SBox).WidthOverride(48.f).HeightOverride(56.f)
				[
					SNew(SButton)
					.ButtonStyle(&Art->Card)
					.IsFocusable(false)
					.ContentPadding(FMargin(5.f, 6.f, 5.f, 5.f))
					.OnClicked_Lambda([this, Index] { Screen->LetOut(Index); return FReply::Handled(); })
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[Face([Slot] { return Slot() ? Slot()->What : NAME_None; }, [Slot] { return Slot() ? Slot()->Name : FString(); }, 32.f, 15.f, [Slot] { return Slot() ? FArt::OfType(Slot()->What) : FArt::Pale; })]
						+ SVerticalBox::Slot().AutoHeight()[SNew(SWarBar).Height(5.f).Part([Slot] { return Slot() ? Slot()->Part : -1.f; }).Colour(OfHits)]
					]
				])
		];
	}
	return Row;
}

TSharedRef<SWidget> SWarScreen::GroupTiles()
{
	const TSharedRef<SGridPanel> Grid = SNew(SGridPanel);
	for (int32 Index = 0; Index < TilesShown; ++Index)
	{
		const auto Tile = [this, Index]() -> const FWarTile* { return Screen->Panel().Tiles.IsValidIndex(Index) ? &Screen->Panel().Tiles[Index] : nullptr; };
		Grid->AddSlot(Index % 6, Index / 6).Padding(0.f, 0.f, 4.f, 4.f)
		[
			ShownWhen([Tile] { return Tile() != nullptr; },
				SNew(SBox).WidthOverride(66.f).HeightOverride(82.f)
				[
					SNew(SButton)
					.ButtonStyle(&Art->Card)
					.IsFocusable(false)
					.ContentPadding(FMargin(7.f, 8.f, 7.f, 7.f))
					.OnClicked_Lambda([this, Tile] { if (Tile()) { Screen->NarrowTo(FName(Tile()->Type), ShiftDown()); } return FReply::Handled(); })
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().HAlign(HAlign_Center)[Face([Tile] { return Tile() ? Tile()->Type : NAME_None; }, [Tile] { return Tile() ? Tile()->Name : FString(); }, 40.f, 22.f, [Tile] { return Tile() ? FArt::OfType(Tile()->Type) : FArt::Pale; })]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words([Tile] { return Tile() ? FString::Printf(TEXT("x%d"), Tile()->Count) : FString(); }, 16.f, FArt::Pale)]
						+ SVerticalBox::Slot().AutoHeight()[SNew(SWarBar).Height(6.f).Part([Tile] { return Tile() && Tile()->MaxHits > 0.f ? Tile()->Hits / Tile()->MaxHits : -1.f; }).Colour(OfHits)]
					]
				])
		];
	}
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Grid]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Words(TEXT("Click keeps a type, Shift and click drops it"), 14.f, FArt::Dim)];
}

TSharedRef<SWidget> SWarScreen::Selection()
{
	const auto Panel = [this]() -> const FWarPanel& { return Screen->Panel(); };
	const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox);
	for (int32 Index = 0; Index < LinesShown; ++Index)
	{
		const auto Line = [Panel, Index](bool bValue) { return Panel().Lines.IsValidIndex(Index) ? (bValue ? Panel().Lines[Index].Value : Panel().Lines[Index].Key) : FString(); };
		Lines->AddSlot().AutoHeight()
		[
			ShownWhen([Panel, Index] { return Panel().Lines.IsValidIndex(Index); },
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(90.f)[Words([Line] { return Line(false); }, 18.f, FArt::Dim)]]
				+ SHorizontalBox::Slot()[Words([Line] { return Line(true); }, 18.f, FArt::Pale)])
		];
	}
	Lines->AddSlot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)[ShownWhen([Panel] { return !Panel().Doing.IsEmpty(); }, Words([Panel] { return Panel().Doing; }, 17.f, FArt::Gold, true))];
	Lines->AddSlot().AutoHeight().Padding(0.f, 4.f)
	[
		ShownWhen([Panel] { return Panel().Part >= 0.f; }, SNew(SWarBar).Part([Panel] { return Panel().Part; }).Colour([](float) { return FArt::Gold; }))
	];
	Lines->AddSlot().AutoHeight()[QueueRow()];
	Lines->AddSlot().AutoHeight()[CrewRow()];

	return Framed(TEXT("panel"), 14.f,
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 6.f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().VAlign(VAlign_Center)
			[
				Words([Panel] { return Panel().Kind == FWarPanel::EKind::None ? FString(TEXT("Nothing is selected")) : Panel().Title; }, 24.f,
					[Panel] { return Panel().Kind == FWarPanel::EKind::None ? FArt::Dim : Panel().bEnemy ? FArt::Red : FArt::Gold; })
			]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				ShownWhen([Panel] { return Panel().bCanDestroy; },
					SNew(SBox).WidthOverride(40.f).HeightOverride(40.f)
					[
						SNew(SButton).ButtonStyle(&Art->Round).IsFocusable(false).ContentPadding(9.f)
						.OnClicked_Lambda([this] { Screen->Destroy(); return FReply::Handled(); })
						[
							SNew(SOverlay)
							+ SOverlay::Slot()[SNew(SImage).Image(Art->Picture(TEXT("icon_destroy")))]
							+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, -9.f, -9.f)[Words(TEXT("^D"), 13.f, FArt::Gold)]
						]
					])
			]
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			ShownWhen([Panel] { return Panel().Kind == FWarPanel::EKind::Group; }, GroupTiles())
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			ShownWhen([Panel] { return Panel().Kind != FWarPanel::EKind::Group && Panel().Kind != FWarPanel::EKind::None; },
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth().Padding(0.f, 0.f, 12.f, 0.f)[SelectionPicture()]
				+ SHorizontalBox::Slot()[Lines])
		]);
}

const FWarButton* SWarScreen::ButtonAt(int32 Index) const
{
	return Screen->Buttons().IsValidIndex(Index) ? &Screen->Buttons()[Index] : nullptr;
}

const FWarButton* SWarScreen::CardAt(int32 Index) const
{
	return Screen->Cards().IsValidIndex(Index) ? &Screen->Cards()[Index] : nullptr;
}

TSharedRef<SWidget> SWarScreen::RoundButton(int32 Index)
{
	const auto Now = [this, Index] { return ButtonAt(Index); };
	return ShownWhen([Now] { return Now() != nullptr; },
		SNew(SBorder)
		.BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush")))
		.Padding(0.f)
		.ColorAndOpacity_Lambda([Now] { return Now() && !Now()->Why.IsEmpty() ? FLinearColor(0.45f, 0.45f, 0.45f) : FLinearColor::White; })
		[
			SNew(SBox).WidthOverride(80.f).HeightOverride(80.f)
			[
				SNew(SButton)
				.ButtonStyle(&Art->Round)
				.IsFocusable(false)
				.ContentPadding(0.f)
				.OnHovered_Lambda([this, Index] { OverButton = Index; })
				.OnUnhovered_Lambda([this, Index] { OverButton = OverButton == Index ? INDEX_NONE : OverButton; })
				.OnClicked_Lambda([this, Now] { if (Now()) { Screen->Press(FName(Now()->Id), FSlateApplication::Get().GetModifierKeys().IsShiftDown()); } return FReply::Handled(); })
				[
					SNew(SOverlay)
					+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
					[
						SNew(SBox).WidthOverride(40.f).HeightOverride(40.f)[SNew(SImage).Image_Lambda([this, Now] { return Now() ? Art->Picture(FName(TEXT("icon_") + Now()->Icon.ToString())) : nullptr; })]
					]
					+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 6.f, -2.f)[Words([Now] { return Now() ? Now()->KeyText() : FString(); }, 18.f, FArt::Gold)]
				]
			]
		]);
}

TSharedRef<SWidget> SWarScreen::Gems()
{
	const TSharedRef<SVerticalBox> Column = SNew(SVerticalBox);
	const auto Add = [&](const TCHAR* Key, const FLinearColor& Colour, const TCHAR* Tip, TOptional<EWarStance> Stance, TFunction<void()> Do)
	{
		const auto IsOn = [this, Stance] { return Stance.IsSet() && Screen->Panel().Stance == Stance; };
		Column->AddSlot().AutoHeight().Padding(2.f, 4.f)
		[
			SNew(SBox).WidthOverride(44.f).HeightOverride(44.f)
			[
				SNew(SButton).ButtonStyle(&Art->Round).IsFocusable(false).ContentPadding(0.f)
				.OnHovered_Lambda([this, Tip] { OverGem = Tip; })
				.OnUnhovered_Lambda([this, Tip] { OverGem = OverGem == Tip ? nullptr : OverGem; })
				.OnClicked_Lambda([Do] { Do(); return FReply::Handled(); })
				[
					SNew(SOverlay)
					+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
					[
						SNew(SBox).WidthOverride(16.f).HeightOverride(16.f)
						[
							SNew(SImage).Image(White()).RenderTransformPivot(FVector2D(0.5, 0.5)).RenderTransform(FSlateRenderTransform(FQuat2D(UE_PI / 4.f)))
							.ColorAndOpacity_Lambda([IsOn, Colour] { return FSlateColor(IsOn() ? Colour : Colour * 0.3f + FLinearColor(0.f, 0.f, 0.f, 0.7f)); })
						]
					]
					+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 0.f, -4.f)[Words(Key, 15.f, FArt::Gold)]
				]
			]
		];
	};
	Add(TEXT("V"), FLinearColor(1.f, 0.08f, 0.04f), TEXT("Aggressive (V)   Follows enemies and stays where the fight ends"), EWarStance::Aggressive, [this] { Screen->SetStance(EWarStance::Aggressive); });
	Add(TEXT("D"), FLinearColor(0.1f, 0.35f, 1.f), TEXT("Defensive (D)   Fights near its post and walks back"), EWarStance::Defensive, [this] { Screen->SetStance(EWarStance::Defensive); });
	Add(TEXT("J"), FLinearColor(0.9f, 0.9f, 0.9f), TEXT("All attitudes (J)"), {}, [this] { Screen->ShowStances(); });
	return ShownWhen([this] { return Screen->Panel().bHasStance; }, Column);
}

TSharedRef<SWidget> SWarScreen::CommandGrid()
{
	const TSharedRef<SGridPanel> Grid = SNew(SGridPanel);
	for (int32 Index = 0; Index < WarHud::GridButtons; ++Index)
	{
		Grid->AddSlot(Index % 3, Index / 3).Padding(3.f)[RoundButton(Index)];
	}
	return Grid;
}

static FString CountText(const FWarButton* Card)
{
	return Card && Card->bOn ? FString(TEXT("now")) : Card && Card->bRepeats ? (Card->Count ? FString::Printf(TEXT("x%d \x221E"), Card->Count) : FString(TEXT("\x221E"))) : Card && Card->Count ? FString::Printf(TEXT("x%d"), Card->Count) : FString();
}

TSharedRef<SWidget> SWarScreen::Card(int32 Index)
{
	const auto Now = [this, Index] { return CardAt(Index); };
	return ShownWhen([Now] { return Now() != nullptr; },
		SNew(SBorder)
		.BorderImage(FCoreStyle::Get().GetBrush(TEXT("NoBrush")))
		.Padding(0.f)
		.ColorAndOpacity_Lambda([Now] { return Now() && !Now()->Why.IsEmpty() ? FLinearColor(0.5f, 0.5f, 0.5f) : FLinearColor::White; })
		[
			SNew(SBox).WidthOverride(204.f).HeightOverride(78.f)
			[
				SNew(SButton)
				.ButtonStyle(&Art->Card)
				.IsFocusable(false)
				.ContentPadding(FMargin(8.f, 8.f, 8.f, 6.f))
				.OnHovered_Lambda([this, Index] { OverCard = Index; })
				.OnClicked_Lambda([this, Now] { if (Now()) { Screen->Pick(FName(Now()->Id), FSlateApplication::Get().GetModifierKeys().IsControlDown(), FSlateApplication::Get().GetModifierKeys().IsShiftDown()); } return FReply::Handled(); })
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
					[
						SNew(SBorder).BorderImage(Art->Box(TEXT("panel"))).Padding(4.f)
						[
							Face([Now] { return Now() ? Now()->Id : NAME_None; }, [Now] { return Now() ? Now()->Name : FString(); }, 56.f, 20.f, [Now] { return Now() ? FArt::OfType(Now()->Id) : FArt::Pale; })
						]
					]
					+ SHorizontalBox::Slot().Padding(6.f, 0.f, 0.f, 0.f)
					[
						SNew(SOverlay)
						+ SOverlay::Slot()
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().AutoHeight()[Words([Now] { return Now() ? Now()->Name : FString(); }, 14.f, FArt::Pale)]
							+ SVerticalBox::Slot().AutoHeight()[Words([Now] { return Now() ? Now()->PriceText(TEXT("\n")) : FString(); }, 13.f, FArt::Gold)]
						]
						+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom)
						[
							SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 6.f, 0.f)[Words([Now] { return CountText(Now()); }, 14.f, FArt::Pale)]
							+ SHorizontalBox::Slot().AutoWidth()[Words([Now] { return Now() ? Now()->KeyText() : FString(); }, 17.f, FArt::Gold)]
						]
					]
				]
			]
		]);
}

TSharedRef<SWidget> SWarScreen::DialogHead()
{
	return SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().VAlign(VAlign_Center)[Words([this] { return Screen->DialogTitle(); }, 26.f, FArt::Gold)]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SButton).ButtonStyle(&Art->Bare).IsFocusable(false).ContentPadding(0.f)
			.OnClicked_Lambda([this] { Screen->CloseDialog(); return FReply::Handled(); })
			[Image(Art->Picture(TEXT("close")), 34.f)]
		];
}

TSharedRef<SWidget> SWarScreen::TradeCard(int32 Index, float Wide)
{
	const auto Now = [this, Index] { return CardAt(Index); };
	const auto IsOn = [Now] { return Now() && Now()->bOn; };
	return ShownWhen([Now] { return Now() != nullptr; },
		SNew(SBox).WidthOverride(Wide).HeightOverride(58.f)
		[
			SNew(SButton)
			.ButtonStyle(&Art->Card)
			.IsFocusable(false)
			.ContentPadding(FMargin(9.f, 8.f, 9.f, 6.f))
			.OnClicked_Lambda([this, Now] { if (Now()) { Screen->Pick(FName(Now()->Id)); } return FReply::Handled(); })
			[
				SNew(SOverlay)
				+ SOverlay::Slot().VAlign(VAlign_Center)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
					[
						ShownWhen([Now] { return Now() && !Now()->Icon.IsNone(); },
							SNew(SBox).WidthOverride(30.f).HeightOverride(26.f).Padding(FMargin(0.f, 0.f, 4.f, 0.f))
							[
								SNew(SImage).Image_Lambda([this, Now] { return Now() ? Art->Picture(FName(TEXT("icon_") + Now()->Icon.ToString())) : nullptr; })
							])
					]
					+ SHorizontalBox::Slot().VAlign(VAlign_Center)[Words([Now] { return Now() ? Now()->Name : FString(); }, 18.f, [IsOn] { return IsOn() ? FArt::Gold : FArt::Dim; })]
				]
				+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Center)[Words([Now] { return Now() ? Now()->KeyText() : FString(); }, 17.f, FArt::Gold)]
				+ SOverlay::Slot().VAlign(VAlign_Bottom)
				[
					ShownWhen(IsOn, SNew(SBox).HeightOverride(4.f)[SNew(SImage).Image(White()).ColorAndOpacity(FArt::Gold)])
				]
			]
		]);
}

TSharedRef<SWidget> SWarScreen::TradeDialog()
{
	const auto Last = [this]() -> const FWarButton* { return Screen->Cards().IsEmpty() ? nullptr : &Screen->Cards().Last(); };
	const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	const auto AddRow = [&](const TCHAR* Asks, int32 First, int32 Count, float Wide)
	{
		const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(88.f)[Words(Asks, 20.f, FArt::Pale)]];
		for (int32 Index = First; Index < First + Count; ++Index)
		{
			Row->AddSlot().AutoWidth().Padding(2.f)[TradeCard(Index, Wide)];
		}
		Rows->AddSlot().AutoHeight().Padding(0.f, 2.f)[Row];
	};
	AddRow(TEXT("Give"), 0, War::Resources, 150.f);
	AddRow(TEXT("For"), War::Resources, War::Resources, 150.f);
	AddRow(TEXT("Amount"), 2 * War::Resources, TradeAmounts, 98.f);
	return SNew(SBox).VAlign(VAlign_Bottom)
	[
		ShownWhen([this] { return Screen->Dialog() == EWarDialog::Trade; },
			Framed(TEXT("frame"), 20.f,
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 6.f)[DialogHead()]
				+ SVerticalBox::Slot().AutoHeight()[Rows]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
				[
					SNew(SBorder).BorderImage(Art->Box(TEXT("panel"))).Padding(12.f)
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot().VAlign(VAlign_Center)
						[
							Words([Last] { return !Last() ? FString() : Last()->Why.IsEmpty() ? Last()->Text : Last()->Why; }, 20.f, [Last] { return Last() && !Last()->Why.IsEmpty() ? FArt::Red : FArt::Gold; }, true)
						]
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
						[
							SNew(SBox).WidthOverride(150.f).HeightOverride(48.f)[PlainButton([] { return FString(TEXT("Trade  (T)")); }, 20.f, [this] { Screen->Pick(TEXT("trade")); })]
						]
					]
				]))
	];
}

TSharedRef<SWidget> SWarScreen::CardDialog()
{
	const TSharedRef<SGridPanel> Grid = SNew(SGridPanel);
	for (int32 Index = 0; Index < MostCards; ++Index)
	{
		Grid->AddSlot(Index % CardColumns, Index / CardColumns).Padding(2.f)[Card(Index)];
	}
	const auto Over = [this] { return CardAt(CardAt(OverCard) ? OverCard : 0); };
	return SNew(SBox).VAlign(VAlign_Bottom)
	[
		ShownWhen([this] { return Screen->Dialog() != EWarDialog::None && Screen->Dialog() != EWarDialog::Trade; },
			Framed(TEXT("frame"), 20.f,
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 6.f)
				[
					DialogHead()
				]
				+ SVerticalBox::Slot().AutoHeight()[Grid]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)
				[
					SNew(SBox).MinDesiredHeight(124.f)
					[
						SNew(SBorder).BorderImage(Art->Box(TEXT("panel"))).Padding(12.f)
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().AutoHeight()[Words([Over] { return Over() ? FString::Printf(TEXT("%s (%s)   %s"), *Over()->Name, *Over()->KeyText(), *Over()->PriceText()) : FString(); }, 19.f, FArt::Gold)]
							+ SVerticalBox::Slot().AutoHeight()[Words([Over] { return Over() ? Over()->Text : FString(); }, 16.f, FArt::Pale, true)]
							+ SVerticalBox::Slot().AutoHeight()[Words([Over] { return Over() && !Over()->Requires.IsEmpty() ? TEXT("Requires: ") + Over()->Requires : FString(); }, 16.f, FArt::Dim)]
							+ SVerticalBox::Slot().AutoHeight()[Words([Over] { return Over() ? Over()->Why : FString(); }, 16.f, FArt::Red)]
						]
					]
				]))
	];
}

TSharedRef<SWidget> SWarScreen::GroupRow()
{
	const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	for (int32 Slot = 1; Slot <= FWarGroups::Slots; ++Slot)
	{
		Row->AddSlot().AutoWidth().Padding(0.f, 0.f, 5.f, 0.f)
		[
			ShownWhen([this, Slot] { return !Screen->Groups().Living(Slot).IsEmpty(); },
				PlainButton([this, Slot] { return FString::Printf(TEXT("%d   x%d"), Slot, Screen->Groups().Living(Slot).Num()); }, 17.f, [this, Slot] { Screen->RecallGroup(Slot); }))
		];
	}
	return Row;
}

FString SWarScreen::StatusText() const
{
	const FWarButton* Over = ButtonAt(OverButton);
	if (OverGem && !Screen->IsWarning() && Screen->Panel().bHasStance)
	{
		return OverGem;
	}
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
	return SNew(SHorizontalBox)
		.Visibility(EVisibility::HitTestInvisible)
		+ SHorizontalBox::Slot().AutoWidth()
		[
			ShownWhen([this] { return !StatusText().IsEmpty(); },
				SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.012f, 0.005f, 0.002f, 0.82f)).Padding(FMargin(12.f, 5.f)).VAlign(VAlign_Center)
				[
					Words([this] { return StatusText(); }, 18.f, [this] { return Screen->IsWarning() || (ButtonAt(OverButton) && !ButtonAt(OverButton)->Why.IsEmpty()) ? FArt::Red : FArt::Pale; })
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
			SNew(SBox).WidthOverride(560.f)
			[
				Framed(TEXT("frame"), 34.f,
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 14.f)[Words(TEXT("Paused"), 34.f, FArt::Gold)]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Go on (Esc)")); }, [this] { Screen->OpenMenu(false); })]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 10.f, 0.f, 4.f)[Words(TEXT("Speed"), 17.f, FArt::Dim)]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 10.f)[Speeds]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([this] { return TEXT("Camera: ") + Screen->CameraName(); }, [this] { Screen->NextCamera(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([this] { return TEXT("Blood: ") + Screen->BloodName(); }, [this] { Screen->NextBlood(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Camera, bases, day and weather (F10)")); }, [this] { Screen->OpenTry(true); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 10.f)[ShownWhen([this] { return Screen->IsTest(); }, Cheats)]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Start again")); }, [this] { Screen->Restart(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Start menu")); }, [this] { Screen->GoToStart(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row([] { return FString(TEXT("Quit")); }, [this] { Screen->Quit(); })])
			]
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
	for (const TPair<EWarSky, const TCHAR*>& Each : {TPair<EWarSky, const TCHAR*>(EWarSky::Fine, TEXT("Fine")), {EWarSky::Rainy, TEXT("Rainy")}, {EWarSky::Light, TEXT("Light")}, {EWarSky::Storm, TEXT("Storm")}})
	{
		Skies->AddSlot().Padding(2.f, 0.f)[Button([Each] { return FString(Each.Value); }, [this, Each] { Screen->SetSky(Each.Key); }, [this, Each] { return Screen->Weather().Sky() == Each.Key; })];
	}
	const TSharedRef<SHorizontalBox> Sounds = SNew(SHorizontalBox);
	for (const TPair<EWarWeatherSound, const TCHAR*>& Each : {TPair<EWarWeatherSound, const TCHAR*>(EWarWeatherSound::Ours, TEXT("Ours")), {EWarWeatherSound::Wbc2, TEXT("WBC2")}, {EWarWeatherSound::None, TEXT("Off")}})
	{
		Sounds->AddSlot().Padding(2.f, 0.f)[Button([Each] { return FString(Each.Value); }, [this, Each] { Screen->SetWeatherSound(Each.Key); }, [this, Each] { return Screen->Weather().Sound() == Each.Key; })];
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
			Framed(TEXT("frame"), 24.f,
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
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Sound of rain and thunder (F4)"), 17.f, FArt::Dim)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 14.f)[Sounds]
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
			SNew(SBox).WidthOverride(620.f)[Framed(TEXT("frame"), 34.f, All)]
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
	const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < WarHud::GrowthButtons; ++Index)
	{
		const auto Button = [this, Index] { return Screen->Growth().Buttons.IsValidIndex(Index) ? &Screen->Growth().Buttons[Index] : nullptr; };
		Row->AddSlot().AutoWidth().Padding(3.f, 0.f)
		[
			ShownWhen([Button] { return Button() != nullptr; },
				SNew(SBox).WidthOverride(200.f).HeightOverride(64.f)
				[
					PlainButton([Button, Index] { return Button() ? FString::Printf(TEXT("%d  %s\n%s"), Index + 1, *Button()->Name, *Button()->Text) : FString(); }, 15.f,
						[this, Button] { if (Button()) { Screen->Raise(Button()->Id); } }, [Button] { return Button() && Button()->Why.IsEmpty(); })
				])
		];
	}
	All->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 8.f, 0.f, 0.f)[Row];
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
			SNew(SBox).WidthOverride(940.f)
			[
				Framed(TEXT("frame"), 40.f,
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words([Won] { return FString(Won() ? TEXT("Victory") : TEXT("Defeat")); }, 60.f, [Won] { return Won() ? FArt::Gold : FArt::Red; })]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 6.f, 0.f, 24.f)
					[
						Words([this, Won] { return (Won() ? WarHud::Rival(*Screen->Match(), Screen->Side()) + TEXT(" has nothing left to fight with") : FString(TEXT("You have nothing left to fight with"))) + TEXT(", after ") + WarHud::Clock(Screen->Match()->Seconds()); }, 19.f, FArt::Pale)
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 24.f)[HeroAtTheEnd()]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row(TEXT("Play again (Enter)"), [this] { Screen->Restart(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row(TEXT("Look at the map"), [this] { Screen->WatchOn(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row(TEXT("Start menu"), [this] { Screen->GoToStart(); })]
					+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)[Row(TEXT("Quit"), [this] { Screen->Quit(); })])
			]
		]);
}
