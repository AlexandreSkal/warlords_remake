// The test bench (T710): SWarScreen::BenchPanel. The rules are in Battle/WarBench.
#include "Game/Battle/WarBench.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Hud/SWarScreen.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/WarCatalog.h"
#include "Game/WarStandIn.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"

namespace
{
	using FLook = FWarScreenArt;
	constexpr int32 MostRows = 32; // units of a race the list can show
	constexpr float RowHigh = 30.f;
	constexpr int32 NameLetters = 30; // of a saved army on its button

	/** What a research does, in the words of its building. */
	FString EffectOf(FName Race, FName Research)
	{
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			if (const FWarOffer* Offer = Each.Value.Race == Race ? FWarBuildingPlan::Of(Each.Key).Research(Research) : nullptr)
			{
				return Offer->Effect;
			}
		}
		return FString();
	}

	const TCHAR* Whose(int32 Side) { return Side == 1 ? TEXT("You") : TEXT("Enemy"); }
}

TSharedRef<SWidget> SWarScreen::BenchPanel()
{
	return ShownWhen([this] { return Screen->IsBenchShown(); },
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top)[BenchOrders()]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(8.f, 0.f, 0.f, 0.f)
		[
			ShownWhen([this] { return Screen->IsBenchOpen(); },
				Framed(TEXT("menu"), 18.f,
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth()[BenchArmy(1)]
					+ SHorizontalBox::Slot().AutoWidth().Padding(22.f, 0.f, 0.f, 0.f)[BenchArmy(2)]))
		]);
}

TSharedRef<SWidget> SWarScreen::BenchOrders()
{
	UWarBench* Bench = &Screen->Bench();
	const auto Button = [this](const FString& Id, FWords Text, TFunction<void()> Do, FShown Lit = nullptr)
	{
		return Named(FName(Id), SNew(SBox).HeightOverride(34.f)[PlainButton(MoveTemp(Text), 15.f, MoveTemp(Do), MoveTemp(Lit))]);
	};
	const TSharedRef<SVerticalBox> All = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Button(TEXT("bench-armies"), [] { return FString(TEXT("Armies (F1)")); }, [this] { Screen->OpenBench(!Screen->IsBenchOpen()); }, [this] { return Screen->IsBenchOpen(); })];
	struct FRow { int32 Side; const TCHAR* Name; const TCHAR* Key; };
	for (const FRow& Row : {FRow{2, TEXT("Enemy"), TEXT("F2")}, FRow{1, TEXT("You"), TEXT("F3")}, FRow{0, TEXT("Both"), TEXT("F4")}})
	{
		const int32 Side = Row.Side;
		All->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 10.f, 0.f, 2.f)
		[
			Words([Bench, Side, Name = Row.Name, Key = Row.Key]
			{
				return Side ? FString::Printf(TEXT("%s (%s): %d of %d"), Name, Key, Bench->Alive(Side).Num(), Bench->Army(Side).Size()) : FString::Printf(TEXT("%s (%s)"), Name, Key);
			}, 16.f, FLook::Gold)
		];
		All->AddSlot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().Padding(1.f, 0.f)[Button(FString::Printf(TEXT("bench-attack-%d"), Side), [] { return FString(TEXT("Attack")); }, [Bench, Side] { Bench->Order(Side, EWarBenchOrder::Attack); },
				[Bench, Side] { return Side ? Bench->IsAttacking(Side) : Bench->IsAttacking(1) && Bench->IsAttacking(2); })]
			+ SHorizontalBox::Slot().Padding(1.f, 0.f)[Button(FString::Printf(TEXT("bench-stop-%d"), Side), [] { return FString(TEXT("Stop")); }, [Bench, Side] { Bench->Order(Side, EWarBenchOrder::Stop); })]
			+ SHorizontalBox::Slot().Padding(1.f, 0.f)[Button(FString::Printf(TEXT("bench-back-%d"), Side), [] { return FString(TEXT("Back")); }, [Bench, Side] { Bench->Order(Side, EWarBenchOrder::Back); })]
		];
	}
	All->AddSlot().AutoHeight().HAlign(HAlign_Center)[Words(TEXT("Shift: back, Ctrl: stop"), 13.f, FLook::Dim)];
	All->AddSlot().AutoHeight().Padding(0.f, 12.f, 0.f, 2.f)[Button(TEXT("bench-place"), [] { return FString(TEXT("Place again (Backspace)")); }, [Bench] { Bench->Place(); }, [Bench] { return Bench->IsWaiting(); })];
	All->AddSlot().AutoHeight().Padding(0.f, 2.f)[Button(TEXT("bench-clear"), [] { return FString(TEXT("Clear both armies (Ctrl+Delete)")); }, [this] { Screen->ClearBench(); })];
	All->AddSlot().AutoHeight().Padding(0.f, 2.f)[Button(TEXT("bench-here"), [] { return FString(TEXT("Place where I look (Shift+Backsp.)")); }, [this] { Screen->PlaceBenchHere(); })];
	All->AddSlot().AutoHeight().Padding(0.f, 2.f)[Button(TEXT("bench-apart"), [Bench] { return FString::Printf(TEXT("%d m apart (End)"), Bench->Apart()); }, [Bench] { Bench->NextApart(); })];
	All->AddSlot().AutoHeight().Padding(0.f, 2.f)[Button(TEXT("bench-lead"), [this] { return FString::Printf(TEXT("You command: %s (Insert)"), Screen->Side() == 1 ? TEXT("your army") : TEXT("the enemy")); }, [this] { Screen->Lead(3 - Screen->Side()); })];

	const TSharedRef<SHorizontalBox> Speeds = SNew(SHorizontalBox);
	for (int32 Index = 0; Index < Screen->Speeds().Num(); ++Index)
	{
		Speeds->AddSlot().Padding(1.f, 0.f)
		[
			Button(FString::Printf(TEXT("bench-speed-%d"), Index), [this, Index] { return FString::SanitizeFloat(Screen->Speeds()[Index].Factor, 0); }, [this, Index] { Screen->SetSpeed(Index); }, [this, Index] { return Screen->Speed() == Index; })
		];
	}
	All->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 10.f, 0.f, 2.f)[Words(TEXT("Speed (Home)"), 16.f, FLook::Gold)];
	All->AddSlot().AutoHeight()[Speeds];
	All->AddSlot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
	[
		ShownWhen([Bench] { return Bench->IsWaiting() || !Bench->News().IsEmpty(); },
			Words([Bench] { return Bench->News().IsEmpty() ? FString(TEXT("The armies changed: place them again")) : Bench->News(); }, 15.f, FLook::Ember, true))
	];
	return SNew(SBox).WidthOverride(290.f)[Framed(TEXT("menu"), 16.f, All)];
}

TSharedRef<SWidget> SWarScreen::BenchArmy(int32 Side)
{
	UWarBench* Bench = &Screen->Bench();
	const auto Id = [Bench, Side](int32 Row) { return Bench->Roster(Side).IsValidIndex(Row) ? Bench->Roster(Side)[Row] : FName(); };
	const auto IsMarked = [this, Side](int32 Row) { return Screen->BenchSide() == Side && Screen->BenchRow() == Row; };
	const TSharedRef<SScrollBox> Rows = SNew(SScrollBox);
	for (int32 Row = 0; Row < MostRows; ++Row)
	{
		const TSharedRef<SHorizontalBox> Line = SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().VAlign(VAlign_Center)
			[
				Words([Id, Row]
				{
					const FWarUnitType* Type = FWarCatalog::Get().Unit(Id(Row));
					return Type ? Type->Name : FString();
				}, 15.f, [Id, Row, Bench, Side, IsMarked] { return IsMarked(Row) ? FLook::Gold : Bench->Army(Side).Count(Id(Row)) || Bench->HasModel(Id(Row)) ? FLook::Pale : FLook::Dim; })
			];
		const auto Step = [&](int32 By)
		{
			Line->AddSlot().AutoWidth().Padding(1.f, 0.f)
			[
				Named(FName(FString::Printf(TEXT("bench-%d-%d%+d"), Side, Row, By)), SNew(SBox).WidthOverride(38.f).HeightOverride(RowHigh - 2.f)
					[PlainButton([By] { return FString::Printf(TEXT("%+d"), By); }, 14.f, [Bench, Side, Id, Row, By] { Bench->Change(Side, Id(Row), By); })])
			];
		};
		Step(-10);
		Step(-1);
		Line->AddSlot().AutoWidth().VAlign(VAlign_Center)
		[
			SNew(SBox).WidthOverride(36.f).HAlign(HAlign_Center)
			[Bold([Bench, Side, Id, Row] { return FString::FromInt(Bench->Army(Side).Count(Id(Row))); }, 16.f, [Bench, Side, Id, Row] { return Bench->Army(Side).Count(Id(Row)) ? FLook::Gold : FLook::Dim; })]
		];
		Step(1);
		Step(10);
		Rows->AddSlot()[ShownWhen([Id, Row] { return !Id(Row).IsNone(); }, SNew(SBox).HeightOverride(RowHigh)[Line])];
	}
	// What the side has learned (T726), in the same place.
	const auto Lore = [Bench, Side](int32 Row) { return Bench->Lore(Side).IsValidIndex(Row) ? Bench->Lore(Side)[Row] : FName(); };
	const auto IsLore = [this] { return Screen->IsBenchLore(); };
	const TSharedRef<SScrollBox> Researches = SNew(SScrollBox);
	for (int32 Row = 0; Row < MostRows; ++Row)
	{
		const auto Knows = [Bench, Side, Lore, Row] { return Bench->Knows(Side, Lore(Row)); };
		Researches->AddSlot()
		[
			ShownWhen([Lore, Row] { return !Lore(Row).IsNone(); }, SNew(SBox).HeightOverride(RowHigh)
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().VAlign(VAlign_Center)
				[
					Words([Lore, Row] { return Lore(Row).IsNone() ? FString() : WarHud::NameOf(Lore(Row)); }, 15.f, [IsMarked, Knows, Row] { return IsMarked(Row) ? FLook::Gold : Knows() ? FLook::Pale : FLook::Dim; })
				]
				+ SHorizontalBox::Slot().AutoWidth().Padding(1.f, 0.f)
				[
					Named(FName(FString::Printf(TEXT("bench-lore-%d-%d"), Side, Row)), SNew(SBox).WidthOverride(90.f).HeightOverride(RowHigh - 2.f)
						[PlainButton([Knows] { return FString(Knows() ? TEXT("Known") : TEXT("Learn")); }, 14.f, [Bench, Side, Lore, Row, Knows] { Bench->Learn(Side, Lore(Row), !Knows()); }, Knows)])
				]
			])
		];
	}
	// The keys work on the side that is marked, so only its buttons name them.
	const auto Keyed = [this, Side](const TCHAR* Text, const TCHAR* Key) { return FString(Text) + (Screen->BenchSide() == Side ? FString::Printf(TEXT(" (%s)"), Key) : FString()); };
	const TSharedRef<SEditableTextBox> Name = NameBox(TEXT("Name (optional)"), [this, Side] { Screen->SaveBenchArmy(Side); },
		[this, Side](const FString& Text) { Screen->BenchName[Side - 1] = Text; });
	Name->SetText(TAttribute<FText>::CreateLambda([this, Side] { return FText::FromString(Screen->BenchName[Side - 1]); }));
	const TSharedRef<SWidget> Saved = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot()
			[
				Named(FName(FString::Printf(TEXT("bench-saved-%d"), Side)), Choice([Bench, Side, Keyed]
				{
					const FString& Now = Bench->SavedAs(Side);
					if (Now.IsEmpty())
					{
						return Bench->Saved().IsEmpty() ? FString(TEXT("No saved army yet")) : Keyed(TEXT("Saved armies"), TEXT("F6"));
					}
					return (Now.Len() > NameLetters ? Now.Left(NameLetters - 3) + TEXT("...") : Now) + (Bench->DiffersFromSaved(Side) ? TEXT(" *") : TEXT(""));
				}, [Bench]
				{
					TArray<FName> All;
					for (const FWarSavedArmy& Each : Bench->Saved()) { All.Add(FName(*Each.Name)); }
					return All;
				}, [this, Side](FName Id) { Screen->TakeBenchArmy(Side, Id.ToString()); }, [](FName Id) { return Id.ToString(); }))
			]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				ShownWhen([Bench, Side] { return !Bench->SavedAs(Side).IsEmpty(); }, Named(FName(FString::Printf(TEXT("bench-forget-%d"), Side)),
					SNew(SBox).WidthOverride(84.f).HeightOverride(40.f).Padding(FMargin(6.f, 0.f, 0.f, 0.f))[PlainButton([] { return FString(TEXT("Forget")); }, 15.f, [Bench, Side] { Bench->Forget(Side); })]))
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().VAlign(VAlign_Center)[Named(FName(FString::Printf(TEXT("bench-name-%d"), Side)), Name)]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				Named(FName(FString::Printf(TEXT("bench-save-%d"), Side)), SNew(SBox).WidthOverride(150.f).HeightOverride(34.f).Padding(FMargin(6.f, 0.f, 0.f, 0.f))
					[PlainButton([Keyed] { return Keyed(TEXT("Save army"), TEXT("F5")); }, 15.f, [this, Side] { Screen->SaveBenchArmy(Side); FSlateApplication::Get().SetAllUserFocusToGameViewport(); })])
			]
		];
	return SNew(SBox).WidthOverride(370.f)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Words([Bench, Side] { return FString::Printf(TEXT("%s: %d units"), Whose(Side), Bench->Army(Side).Size()); }, 22.f, FLook::Gold)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f)
		[
			Named(FName(FString::Printf(TEXT("bench-race-%d"), Side)),
				Choice([Bench, Side, IsMarked] { return FString(IsMarked(INDEX_NONE) ? TEXT("> ") : TEXT("")) + WarBench::RaceName(Bench->Army(Side).Race); }, &WarBench::Races, [this, Side](FName Race) { Screen->SetBenchRace(Side, Race); }))
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 6.f)[Saved]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 6.f)
		[
			Named(FName(FString::Printf(TEXT("bench-lores-%d"), Side)), SNew(SBox).HeightOverride(34.f)
				[PlainButton([Bench, Side] { return Bench->Lore(Side).IsEmpty() ? FString(TEXT("No researches yet (F7)")) : FString::Printf(TEXT("Researches: %d of %d (F7)"), Bench->Army(Side).Known.Num(), Bench->Lore(Side).Num()); },
					15.f, [this] { Screen->ShowBenchLore(!Screen->IsBenchLore()); }, IsLore)])
		]
		+ SVerticalBox::Slot().AutoHeight()[ShownWhen([IsLore] { return !IsLore(); }, SNew(SBox).MaxDesiredHeight(436.f)[Rows])]
		+ SVerticalBox::Slot().AutoHeight()[ShownWhen(IsLore, SNew(SBox).MaxDesiredHeight(436.f)[Researches])]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot()
			[
				ShownWhen(IsLore, Named(FName(FString::Printf(TEXT("bench-lore-all-%d"), Side)), SNew(SBox).HeightOverride(34.f).Padding(FMargin(0.f, 0.f, 4.f, 0.f))
					[PlainButton([Keyed] { return Keyed(TEXT("All"), TEXT("Shift+=")); }, 15.f, [Bench, Side] { Bench->LearnAll(Side, true); })]))
			]
			+ SHorizontalBox::Slot()
			[
				ShownWhen(IsLore, Named(FName(FString::Printf(TEXT("bench-lore-none-%d"), Side)), SNew(SBox).HeightOverride(34.f)
					[PlainButton([Keyed] { return Keyed(TEXT("None"), TEXT("Delete")); }, 15.f, [Bench, Side] { Bench->LearnAll(Side, false); })]))
			]
			+ SHorizontalBox::Slot()
			[
				ShownWhen([IsLore] { return !IsLore(); }, Named(FName(FString::Printf(TEXT("bench-empty-%d"), Side)), SNew(SBox).HeightOverride(34.f)[PlainButton([] { return FString(TEXT("Take all away (Delete)")); }, 15.f, [Bench, Side] { Bench->Empty(Side); })]))
			]
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 6.f, 0.f, 0.f)
			[
				SNew(SBox).WidthOverride(360.f)[Words([Bench, Side, IsLore, Lore, this]
				{
					const FName Marked = IsLore() && Screen->BenchSide() == Side ? Lore(Screen->BenchRow()) : FName();
					return !Marked.IsNone() ? EffectOf(Bench->Army(Side).Race, Marked)
						: FString(IsLore() ? TEXT("Page Up, Page Down, =: learn, -: take away")
							: Side == 1 ? TEXT("Grey: no model yet, a plain figure. *: changed since saved") : TEXT("Page Up, Page Down, -, = (Shift: 10). Ctrl+F6: forget"));
				}, 14.f, FLook::Dim, true)]
			]
	];
}
