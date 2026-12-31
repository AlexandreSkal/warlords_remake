// The campaign of Etheria (T659): SWarScreen::CampaignPage, the map and what is beside it.
#include "Game/Campaign/WarCampaign.h"
#include "Game/Hud/SWarCampaignMap.h"
#include "Game/Hud/SWarScreen.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"

namespace
{
	constexpr int32 MostRealms = 12;
	constexpr float PanelWide = 480.f;
}

TSharedRef<SWidget> SWarScreen::CampaignPage()
{
	using FLook = FWarScreenArt;
	UWarCampaign* Campaign = &Screen->Campaign();
	const auto Row = [this](FName Id, FWords Text, TFunction<void()> Do, float High = 38.f, float Pixels = 17.f, FShown Lit = nullptr)
	{
		return Named(Id, SNew(SBox).HeightOverride(High)[PlainButton(MoveTemp(Text), Pixels, MoveTemp(Do), MoveTemp(Lit))]);
	};
	const TSharedRef<SWarCampaignMap> Map = SAssignNew(Etheria, SWarCampaignMap).Campaign(Campaign);
	const TWeakPtr<SWarCampaignMap> Drawn = Map;

	// A few things to show or not, out of the way until they are asked for.
	const TSharedRef<SVerticalBox> Views = SNew(SVerticalBox);
	for (int32 Index = 0; Index < int32(EWarMapView::Count); ++Index)
	{
		const EWarMapView What = EWarMapView(Index);
		Views->AddSlot().AutoHeight().Padding(0.f, 2.f)
		[
			Row(FName(FString::Printf(TEXT("view-%d"), Index + 1)), [Campaign, What, Index] { return FString::Printf(TEXT("%d  %s: %s"), Index + 1, War::Words(What), Campaign->Shows(What) ? TEXT("yes") : TEXT("no")); },
				[Campaign, What] { Campaign->Switch(What); }, 34.f, 16.f, [Campaign, What] { return Campaign->Shows(What); })
		];
	}
	const auto Small = [&](FName Id, const TCHAR* Text, float Wide, TFunction<void()> Do) { return SNew(SBox).WidthOverride(Wide).Padding(FMargin(4.f, 0.f, 0.f, 0.f))[Row(Id, [Text] { return FString(Text); }, MoveTemp(Do))]; };
	const TSharedRef<SWidget> Corner = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()[Small(TEXT("campaign-view"), TEXT("View (V)"), 120.f, [this] { Screen->OpenViews(!Screen->ShowsViews()); })]
			+ SHorizontalBox::Slot().AutoWidth()[Small(TEXT("campaign-nearer"), TEXT("+"), 46.f, [Campaign] { Campaign->Eye.Zoom(1.5); })]
			+ SHorizontalBox::Slot().AutoWidth()[Small(TEXT("campaign-farther"), TEXT("-"), 46.f, [Campaign] { Campaign->Eye.Zoom(1.0 / 1.5); })]
			+ SHorizontalBox::Slot().AutoWidth()[Small(TEXT("campaign-whole"), TEXT("Whole map (0)"), 140.f, [Campaign] { Campaign->Eye.Whole(); })]
			+ SHorizontalBox::Slot().AutoWidth()[Small(TEXT("campaign-home"), TEXT("Capital (H)"), 126.f, [Campaign] { Campaign->LookHome(); })]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				SNew(SBox).WidthOverride(150.f).Padding(FMargin(4.f, 0.f, 0.f, 0.f))
				[
					Row(TEXT("campaign-example"), [Campaign] { return FString(Campaign->ShowsExample() ? TEXT("My lands (E)") : TEXT("Example (E)")); }, [Campaign] { Campaign->SwitchExample(); }, 38.f, 17.f, [Campaign] { return Campaign->ShowsExample(); })
				]
			]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				ShownWhen([Campaign] { return Campaign->HasAtlas() || Campaign->ShowsAtlas(); }, SNew(SBox).WidthOverride(150.f).Padding(FMargin(4.f, 0.f, 0.f, 0.f))
				[
					Row(TEXT("campaign-map"), [Campaign] { return FString(Campaign->ShowsAtlas() ? TEXT("First map (M)") : TEXT("New map (M)")); }, [Campaign] { Campaign->SwitchMap(); })
				])
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(4.f, 6.f, 0.f, 0.f)
		[
			ShownWhen([this] { return Screen->ShowsViews(); }, SNew(SBox).WidthOverride(330.f)[Framed(TEXT("menu"), 16.f, Views)])
		];

	const auto Chosen = [Campaign]() -> const FWarProvince* { return Campaign->Table().Provinces().IsValidIndex(Campaign->Chosen()) ? &Campaign->Table().Provinces()[Campaign->Chosen()] : nullptr; };
	const TSharedRef<SVerticalBox> Realms = SNew(SVerticalBox);
	for (int32 Index = 0; Index < MostRealms; ++Index)
	{
		const auto Realm = [Campaign, Index]() -> const FWarRealm* { return Campaign->Table().Realms().IsValidIndex(Index) ? &Campaign->Table().Realms()[Index] : nullptr; };
		Realms->AddSlot().AutoHeight().Padding(0.f, 1.5f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 8.f, 0.f)
			[
				SNew(SBox).WidthOverride(20.f).HeightOverride(30.f)
				[
					SNew(SImage).Visibility(EVisibility::HitTestInvisible).Image_Lambda([Drawn, Realm]() -> const FSlateBrush* { const TSharedPtr<SWarCampaignMap> Now = Drawn.Pin(); return Now && Realm() ? Now->Banner(Realm()->Race) : nullptr; })
				]
			]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				SNew(SBox).WidthOverride(170.f)
				[
					Row(FName(FString::Printf(TEXT("realm-%d"), Index + 1)), [Realm] { return Realm() ? Realm()->Race : FString(); }, [Campaign, Realm] { if (Realm()) { Campaign->PointAt(Realm()->Race); } }, 30.f, 16.f,
						[Campaign, Realm] { return Realm() && (Realm()->Race == Campaign->Pointed() || (Campaign->Pointed().IsEmpty() && Realm()->Race == Campaign->Race())); })
				]
			]
			+ SHorizontalBox::Slot().VAlign(VAlign_Center).Padding(12.f, 0.f, 0.f, 0.f)
			[
				Words([Campaign, Realm]
				{
					const FWarRealm* Now = Realm();
					const int32 Crowns = Now ? Campaign->Table().Crowns(*Now) : 0;
					return Now ? FString::Printf(TEXT("%d %s, %d %s"), Now->Lands.Num(), Now->Lands.Num() == 1 ? TEXT("province") : TEXT("provinces"), Crowns, Crowns == 1 ? TEXT("crown") : TEXT("crowns")) : FString();
				}, 16.f, FLook::Pale)
			]
		];
	}

	const TSharedRef<SWidget> Panel = Framed(TEXT("menu"), 30.f,
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Etheria"), 34.f, FLook::Gold)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 10.f)
			[Row(TEXT("campaign-race"), [Campaign] { return FString::Printf(TEXT("You play the %s (R)"), *Campaign->Race()); }, [Campaign] { Campaign->NextRace(); })]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SBox).HeightOverride(192.f)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()[Words([Chosen] { return Chosen() ? Chosen()->Name : FString(TEXT("No province chosen")); }, 24.f, FLook::Gold)]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f)
				[
					Words([Campaign, Chosen]
					{
						if (!Chosen()) { return FString(TEXT("What glitters can be attacked. The wheel zooms, a drag moves the map.")); }
						const FWarRealm* Holder = Campaign->Table().Holder(Campaign->Chosen());
						return (Holder ? TEXT("Held by the ") + Holder->Race : TEXT("Held by nobody, home of the ") + Chosen()->Race)
							+ FString::Printf(TEXT(". %d %s."), Chosen()->Crowns, Chosen()->Crowns == 1 ? TEXT("crown") : TEXT("crowns"));
					}, 16.f, FLook::Number, true)
				]
				+ SVerticalBox::Slot()[Words([Chosen] { return Chosen() ? Chosen()->Text : FString(); }, 16.f, FLook::Pale, true)]
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 12.f)
		[
			SNew(SBox).HeightOverride(54.f)
			[
				SNew(SOverlay)
				+ SOverlay::Slot()[ShownWhen([Campaign] { return Campaign->WhyNot().IsEmpty(); }, Row(TEXT("campaign-attack"), [Campaign] { return FString::Printf(TEXT("Attack with the %s (Enter)"), *Campaign->Race()); }, [Campaign] { Campaign->Attack(); }, 54.f, 21.f))]
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[ShownWhen([Campaign] { return !Campaign->WhyNot().IsEmpty(); }, Words([Campaign] { return Campaign->WhyNot(); }, 17.f, FLook::Dim))]
			]
		]
		+ SVerticalBox::Slot().AutoHeight()[Realms]
		+ SVerticalBox::Slot().Padding(0.f, 10.f)[Words([Campaign] { return Campaign->News(); }, 15.f, FLook::Pale, true)]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot()[Row(TEXT("campaign-anew"), [Campaign] { return FString(Campaign->AsksAnew() ? TEXT("Really? Again (N)") : TEXT("New campaign (N)")); }, [Campaign] { Campaign->StartAnew(); }, 42.f)]
			+ SHorizontalBox::Slot().Padding(8.f, 0.f, 0.f, 0.f)[Row(TEXT("campaign-back"), [] { return FString(TEXT("Start menu (Esc)")); }, [Campaign] { Campaign->Close(); }, 42.f)]
		]);

	return ShownWhen([Campaign] { return Campaign->IsOpen(); },
		SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"))).BorderBackgroundColor(FLinearColor(FColor(18, 13, 9))).Padding(0.f)
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot()
			[
				SNew(SOverlay)
				+ SOverlay::Slot()[Map]
				+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(12.f)[Corner]
			]
			+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(PanelWide)[Panel]]
		]);
}
