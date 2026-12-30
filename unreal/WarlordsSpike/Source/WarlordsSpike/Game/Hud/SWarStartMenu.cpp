// The menu the game begins with (T330): SWarScreen::StartMenu.
#include "Framework/Application/SlateApplication.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Hud/SWarScreen.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/Start/WarStartMenu.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SNullWidget.h"

TSharedRef<SWidget> SWarScreen::CheatButton(int32 Index, TFunction<bool()> On, TFunction<void()> Do, float Pixels)
{
	const EWarCheat Cheat = EWarCheat(Index);
	// Lit says more than colour: the word is there too.
	return SNew(SBox).HeightOverride(40.f)
	[
		PlainButton([On, Cheat] { return FString::Printf(TEXT("%s: %s (%c)"), War::Words(Cheat), On() ? TEXT("yes") : TEXT("no"), War::Name(Cheat)[Cheat == EWarCheat::NoLimit ? 2 : 0]); }, Pixels, MoveTemp(Do), On)
	];
}

TSharedRef<SWidget> SWarScreen::StartMenu()
{
	using FLook = FWarScreenArt;
	UWarStartMenu* Menu = &Screen->Start();
	const auto Row = [this](FWords Text, TFunction<void()> Do, float High = 42.f, float Pixels = 18.f) { return SNew(SBox).HeightOverride(High)[PlainButton(MoveTemp(Text), Pixels, MoveTemp(Do))]; };

	const TSharedRef<SScrollBox> List = SNew(SScrollBox);
	List->AddSlot().Padding(0.f, 3.f, 8.f, 14.f)[Named(TEXT("campaign"), Row([] { return FString(TEXT("Campaign of Etheria (C)")); }, [Menu] { Menu->OpenCampaign(); }, 58.f, 22.f))];
	for (int32 Index = 0; Index < MostLayouts; ++Index)
	{
		List->AddSlot().Padding(0.f, 3.f, 8.f, 3.f)
		[
			ShownWhen([Menu, Index] { return Menu->Layouts().IsValidIndex(Index); },
				SNew(SBox).HeightOverride(48.f)
				[
					PlainButton([Menu, Index] { return Menu->Layouts().IsValidIndex(Index) ? (Index < 9 ? FString::Printf(TEXT("%d  "), Index + 1) : FString()) + Menu->Layouts()[Index].Name : FString(); }, 18.f,
						[Menu, Index] { Menu->Choose(Index); }, [Menu, Index] { return Menu->Chosen() == Index; })
				])
		];
	}

	const TSharedRef<SVerticalBox> Rules = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 3.f)[Row([Menu] { return FString::Printf(TEXT("Map: %s (M)"), *Menu->MapName()); }, [Menu] { Menu->NextMap(); })]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 3.f)[Row([Menu] { return FString::Printf(TEXT("Against: %s (O)"), *Menu->OpponentName()); }, [Menu] { Menu->NextOpponent(); })]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 10.f, 0.f, 4.f)[Words(TEXT("Rules of your side"), 17.f, FLook::Dim)];
	for (int32 Index = 0; Index < int32(EWarCheat::Count); ++Index)
	{
		Rules->AddSlot().AutoHeight().Padding(0.f, 3.f)
			[CheatButton(Index, [Menu, Index] { return Menu->Now().Has(EWarCheat(Index)); }, [Menu, Index] { Menu->Switch(EWarCheat(Index)); }, 18.f)];
	}
	Rules->AddSlot().AutoHeight().Padding(0.f, 3.f)
		[Row([Menu] { return Menu->Now().Units ? FString::Printf(TEXT("%d of every unit at the start: yes (E)"), Menu->Now().Units) : FString(TEXT("Some of every unit at the start: no (E)")); }, [Menu] { Menu->SwitchUnits(); })];

	const TSharedRef<SEditableTextBox> Name = SNew(SEditableTextBox)
		.Font(FLook::Font(17.f))
		.HintText(FText::FromString(TEXT("Name to save it under")))
		.OnTextCommitted_Lambda([](const FText&, ETextCommit::Type) { FSlateApplication::Get().SetAllUserFocusToGameViewport(); });
	const TWeakPtr<SEditableTextBox> Written = Name;
	const auto Save = [this, Written]
	{
		if (const TSharedPtr<SEditableTextBox> Box = Written.Pin())
		{
			Screen->SaveLayout(Box->GetText().ToString());
		}
		FSlateApplication::Get().SetAllUserFocusToGameViewport();
	};
	const TSharedRef<SWidget> Keep = SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().VAlign(VAlign_Center)[Name]
		+ SHorizontalBox::Slot().AutoWidth().Padding(8.f, 0.f, 0.f, 0.f)[SNew(SBox).WidthOverride(120.f)[Row([] { return FString(TEXT("Save")); }, Save)]]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			ShownWhen([Menu] { return Menu->Now().bOwn; }, SNew(SBox).WidthOverride(130.f).Padding(FMargin(8.f, 0.f, 0.f, 0.f))[Row([] { return FString(TEXT("Delete")); }, [Menu] { Menu->Forget(); })])
		];

	return ShownWhen([this, Menu] { return Menu->IsAsking() && !Screen->Campaign().IsOpen(); },
		SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"))).BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.75f)).HAlign(HAlign_Center).VAlign(VAlign_Center)
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SBox).WidthOverride(1120.f).HeightOverride(800.f)
			[
				Framed(TEXT("menu"), 36.f,
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 16.f)[Words(TEXT("What do you want to play?"), 34.f, FLook::Gold)]
					+ SVerticalBox::Slot()
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(410.f)[List]]
						+ SHorizontalBox::Slot().Padding(24.f, 0.f, 0.f, 0.f)
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().AutoHeight()[Words([Menu] { return Menu->Now().Name + (Menu->IsChanged() ? TEXT(" (changed)") : TEXT("")); }, 24.f, FLook::Gold)]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 10.f)[SNew(SBox).MinDesiredHeight(50.f)[Words([Menu] { return Menu->Now().Text; }, 17.f, FLook::Pale, true)]]
							+ SVerticalBox::Slot().AutoHeight()[ShownWhen([Menu] { return Menu->Now().Battle <= 0; }, Rules)]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 12.f, 0.f, 0.f)[ShownWhen([Menu] { return Menu->Now().Battle <= 0; }, Keep)]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f)[Words([this, Menu] { return Menu->WhyNot().IsEmpty() ? Screen->StartNews() : Menu->WhyNot(); }, 16.f, FLook::Pale)]
							+ SVerticalBox::Slot().VAlign(VAlign_Bottom)
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot()[Row([] { return FString(TEXT("Start (Enter)")); }, [Menu] { Menu->Begin(); }, 58.f, 26.f)]
								+ SHorizontalBox::Slot().AutoWidth().Padding(8.f, 0.f, 0.f, 0.f)[SNew(SBox).WidthOverride(150.f)[Row([] { return FString(TEXT("Sound (F9)")); }, [this] { Screen->OpenSound(!Screen->IsSoundOpen()); }, 58.f)]]
							]
						]
					])
			]
		]);
}
