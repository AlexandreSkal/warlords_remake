// The units bought before a match (T729): SWarScreen::SetupPage. The rules are in Start/WarSetup and UWarStartMenu.
#include "Game/Hud/SWarScreen.h"
#include "Game/Battle/WarBench.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Hud/WarRetinuePage.h"
#include "Game/Hero/WarRetinue.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/Start/WarSetup.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/WarCatalog.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"

namespace
{
	using FLook = FWarScreenArt;
	constexpr int32 MostSold = 7;
	constexpr int32 BigStep = 5; // points
}

TSharedRef<SWidget> SWarScreen::SetupAmount(FWords Text, bool bSmallSteps)
{
	UWarStartMenu* Menu = &Screen->Start();
	const FString Where = bSmallSteps ? TEXT("setup") : TEXT("start-setup");
	const TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
	const auto Step = [&](int32 By)
	{
		Row->AddSlot().AutoWidth()
		[
			Named(FName(FString::Printf(TEXT("%s%+d"), *Where, By)), SNew(SBox).WidthOverride(52.f).HeightOverride(42.f)
				[PlainButton([By] { return FString::Printf(TEXT("%+d"), By); }, 18.f, [Menu, By] { Menu->ChangeSetup(By); })])
		];
	};
	Step(-BigStep);
	if (bSmallSteps) { Step(-1); }
	Row->AddSlot().Padding(6.f, 0.f).VAlign(VAlign_Center).HAlign(bSmallSteps ? HAlign_Center : HAlign_Fill)
	[
		bSmallSteps ? Words(MoveTemp(Text), 24.f, FLook::Gold)
			: Named(TEXT("start-setup"), SNew(SBox).HeightOverride(42.f)[PlainButton([Menu]
			{
				return Menu->SetupPoints() ? FString::Printf(TEXT("Set-up points: %d, %d to spend (P)"), Menu->SetupPoints(), Menu->SetupLeft()) : FString(TEXT("Set-up points: none (P)"));
			}, 18.f, [Menu] { Menu->OpenSetup(true); })])
	];
	if (bSmallSteps) { Step(1); }
	Step(BigStep);
	return Row;
}

TSharedRef<SWidget> SWarScreen::SetupPage()
{
	UWarStartMenu* Menu = &Screen->Start();
	const auto Sheet = [Menu](int32 Index) -> const FWarUnitType*
	{
		const TArray<FName> Roster = WarSetup::Roster(Menu->RaceNow());
		return Roster.IsValidIndex(Index) ? FWarCatalog::Get().Unit(Roster[Index]) : nullptr;
	};
	const TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	for (int32 Index = 0; Index < MostSold; ++Index)
	{
		const auto Count = [Menu, Sheet, Index] { const FWarUnitType* Type = Sheet(Index); return Type ? Menu->SetupArmy().Count(Type->Id) : 0; };
		const auto Pays = [Menu, Sheet, Index] { const FWarUnitType* Type = Sheet(Index); return Type && Type->SetupPoints <= Menu->SetupLeft(); };
		const auto Name = [Sheet, Index] { const FWarUnitType* Type = Sheet(Index); return Type ? Type->Name : FString(); };
		const auto Step = [&](int32 By)
		{
			return Named(FName(FString::Printf(TEXT("setup-%d%+d"), Index + 1, By)), SNew(SBox).WidthOverride(56.f).HeightOverride(44.f)
				[PlainButton([By] { return FString::Printf(TEXT("%+d"), By); }, 20.f, [Menu, Sheet, Index, By] { if (const FWarUnitType* Type = Sheet(Index)) { Menu->ChangeTroop(Type->Id, By); } })]);
		};
		Rows->AddSlot().AutoHeight().Padding(0.f, 3.f)
		[
			ShownWhen([Sheet, Index] { return Sheet(Index) != nullptr; }, SNew(SBox).HeightOverride(60.f)
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(34.f)[Words([Index] { return FString::FromInt(Index + 1); }, 18.f, FLook::Dim)]]
				+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(60.f)[Face([Sheet, Index] { const FWarUnitType* Type = Sheet(Index); return Type ? Type->Id : FName(); }, Name, 20.f)]]
				+ SHorizontalBox::Slot().VAlign(VAlign_Center).Padding(16.f, 0.f)[Words(Name, 21.f, [Count, Pays] { return Count() ? FLook::Gold : Pays() ? FLook::Pale : FLook::Dim; })]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
				[
					SNew(SBox).WidthOverride(110.f)[Words([Sheet, Index]
					{
						const FWarUnitType* Type = Sheet(Index);
						return Type ? FString::Printf(TEXT("%d %s"), Type->SetupPoints, Type->SetupPoints == 1 ? TEXT("point") : TEXT("points")) : FString();
					}, 18.f, [Pays] { return Pays() ? FLook::Pale : FLook::Dim; })]
				]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Step(-1)]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(54.f).HAlign(HAlign_Center)[Bold([Count] { return FString::FromInt(Count()); }, 22.f, [Count] { return Count() ? FLook::Gold : FLook::Dim; })]]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Step(1)]
			])
		];
	}
	const TSharedRef<SVerticalBox> Members = SNew(SVerticalBox);
	for (int32 Index = 0; Index < WarHud::RetinueButtons; ++Index)
	{
		const auto Who = [Menu, Index] { const TArray<FWarVeteran>& All = Menu->Retinue().Members; return All.IsValidIndex(Index) ? &All[Index] : nullptr; };
		const auto Name = [Who] { return Who() ? WarHud::NameOf(*Who()) : FString(); };
		const auto Comes = [Menu, Index] { return Menu->IsCalled(Index); };
		const auto Colour = [Menu, Who, Comes] { return Comes() ? FLook::Gold : Who() && WarRetinue::Price(*Who()) <= Menu->SetupLeft() ? FLook::Pale : FLook::Dim; };
		Members->AddSlot().AutoHeight().Padding(0.f, 3.f)
		[
			ShownWhen([Who] { return Who() != nullptr; }, SNew(SBox).HeightOverride(60.f)
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[SNew(SBox).WidthOverride(28.f)[Words([Index] { return WarHud::MemberKeys[Index].GetDisplayName(false).ToString(); }, 18.f, FLook::Dim)]]
				+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(60.f)[Face([Who] { return Who() ? Who()->Type : FName(); }, Name, 20.f)]]
				+ SHorizontalBox::Slot().VAlign(VAlign_Center).Padding(12.f, 0.f)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight()[Words(Name, 18.f, Colour)]
					+ SVerticalBox::Slot().AutoHeight()[Words([Who] { return Who() ? WarHud::About(*Who()) : FString(); }, 15.f, Colour)]
				]
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
				[
					Named(FName(FString::Printf(TEXT("setup-member-%d"), Index + 1)), SNew(SBox).WidthOverride(96.f).HeightOverride(44.f)
						[PlainButton([Comes] { return FString(Comes() ? TEXT("Comes") : TEXT("At home")); }, 17.f, [Menu, Index] { Menu->Call(Index); }, Comes)])
				]
			])
		];
	}
	const auto Button = [this](const TCHAR* Id, const TCHAR* Text, TFunction<void()> Do, float Pixels)
	{
		return Named(Id, SNew(SBox).HeightOverride(54.f)[PlainButton([Text] { return FString(Text); }, Pixels, MoveTemp(Do))]);
	};
	return ShownWhen([this, Menu] { return Menu->ShowsSetup() && !Screen->Campaign().IsOpen(); },
		SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"))).BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.75f)).HAlign(HAlign_Center).VAlign(VAlign_Center)
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(860.f).HeightOverride(864.f)
			[
				Framed(TEXT("menu"), 36.f,
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Units at your hero's side"), 34.f, FLook::Gold)]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 4.f, 0.f, 14.f)
					[
						Words([Menu] { return Menu->WhyNot().IsEmpty() ? WarBench::RaceName(Menu->RaceNow()) + TEXT(". The enemy has the same points. Points you do not spend are lost.") : Menu->WhyNot(); }, 17.f, FLook::Pale)
					]
					+ SVerticalBox::Slot().AutoHeight()[SetupAmount([Menu] { return FString::Printf(TEXT("%d of %d points to spend"), Menu->SetupLeft(), Menu->SetupPoints()); }, true)]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 4.f, 0.f, 12.f)
						[Words(TEXT("Left and Right: 5 points.  - and =: 1 point.  1 to 7: one more.  Shift: one less."), 15.f, FLook::Dim)]
					+ SVerticalBox::Slot()[Rows]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot()[Button(TEXT("setup-back"), TEXT("Back (Esc)"), [Menu] { Menu->OpenSetup(false); }, 19.f)]
						+ SHorizontalBox::Slot().Padding(8.f, 0.f)[Button(TEXT("setup-empty"), TEXT("None (Delete)"), [Menu] { Menu->EmptySetup(); }, 19.f)]
						+ SHorizontalBox::Slot()[Button(TEXT("setup-start"), TEXT("Start (Enter)"), [Menu] { Menu->Begin(); }, 24.f)]
					])
			]]
			+ SHorizontalBox::Slot().AutoWidth().Padding(12.f, 0.f, 0.f, 0.f)
			[
				ShownWhen([Menu] { return !Menu->Retinue().Members.IsEmpty(); }, SNew(SBox).WidthOverride(560.f).HeightOverride(864.f)
				[
					Framed(TEXT("menu"), 36.f,
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("His retinue"), 34.f, FLook::Gold)]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 4.f, 0.f, 14.f)[Words(TEXT("Who stays at home is safe. Who falls is lost."), 17.f, FLook::Pale)]
						+ SVerticalBox::Slot()[Members])
				])
			]
		]);
}
