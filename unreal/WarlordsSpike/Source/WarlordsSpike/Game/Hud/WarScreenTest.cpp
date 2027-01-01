#include "Game/Hud/WarScreen.h"

#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Buildings/WarWallShooters.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Computer/WarComputerLevel.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Magic/WarMagic.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hero/WarItems.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/Battle/WarBench.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Voice/WarVoices.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCameraPawn.h"
#include "Materials/Material.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/ScopeExit.h"
#include "Game/WarPlayerController.h"
#include "RTSBuilding.h"
#include "Misc/ConfigCacheIni.h"
#include "Widgets/Text/STextBlock.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A player with a camera and the screen; what it commands is written down, not done. */
	struct FScreenWorld : FWarHudWorld
	{
		AWarPlayerController* Player;
		AWarCameraPawn* Eye;
		AWarScreen* Screen;
		TArray<FWarCommand> Asked;

		FScreenWorld()
		{
			Player = World->SpawnActor<AWarPlayerController>();
			Eye = World->SpawnActor<AWarCameraPawn>();
			Player->Possess(Eye);
			FActorSpawnParameters How;
			How.Owner = Player;
			Screen = World->SpawnActor<AWarScreen>(How);
			for (const TCHAR* Verb : {TEXT("place"), TEXT("train"), TEXT("research"), TEXT("upgrade"), TEXT("cancel"), TEXT("rally"), TEXT("raze"), TEXT("convert"), TEXT("repair"), TEXT("trade")})
			{
				Match->TeachCommand(Verb, [this](AWarSide&, const FWarCommand& Command) { Asked.Add(Command); return FString(); });
			}
			Match->Side(1)->Stock = {1000, 1000, 1000, 1000};
			Match->Side(1)->ArmyLimit = 50;
		}

		bool Last(FName Verb, FName What) const { return !Asked.IsEmpty() && Asked.Last().Verb == Verb && Asked.Last().What == What; }
	};
}

WAR_TEST(FWarScreenAboutTest, "Hud.Screen.About")
bool FWarScreenAboutTest::RunTest(const FString&)
{
	// As SWarScreen::Well writes them, one under the other.
	const auto High = [](const FString& Text, const FSlateFontInfo& Font, float Wrap)
	{
		const TSharedRef<STextBlock> Block = SNew(STextBlock).Font(Font).WrapTextAt(Wrap).Text(FText::FromString(Text));
		Block->SlatePrepass(1.f);
		return Text.IsEmpty() ? 0.f : float(Block->GetDesiredSize().Y);
	};
	const auto Fits = [&](const TArray<FWarButton>& Cards, const TCHAR* Page)
	{
		for (const FWarButton& Card : Cards)
		{
			float All = High(Card.Name, FWarScreenArt::Title(20.f), 0.f);
			for (const FString& Text : {Card.Text, Card.Requires.IsEmpty() ? FString() : TEXT("Requires: ") + Card.Requires, Card.Why})
			{
				All += High(Text, FWarScreenArt::Font(16.f), WarHud::PageWide - 2.f * WarHud::AboutEdge);
			}
			TestTrue(FString::Printf(TEXT("%s, %s: %.0f high, '%s' '%s' '%s'"), Page, *Card.Name, All, *Card.Text, *Card.Requires, *Card.Why), All > 20.f && All <= WarHud::AboutHigh);
		}
	};
	{
		FScreenWorld Test;
		UWarUnit* Lord = Test.Unit(TEXT("runelord"), 1, 0.f, 0.f);
		Fits(WarHud::Stances({Lord}), TEXT("attitudes"));
		Fits(WarHud::Formations(1, {Lord, Test.Unit(TEXT("runelord"), 1, 300.f, 0.f)}), TEXT("formations"));
		Fits(WarHud::Spells(*Test.Match, {Lord}), TEXT("spells"));
		for (const TCHAR* Mage : {TEXT("white-mage"), TEXT("red-mage"), TEXT("black-mage")})
		{
			Fits(WarHud::Spells(*Test.Match, {Test.Unit(Mage, 1, 600.f, 0.f)}), Mage);
		}
		FWarHero Wise; // every spell of the heroes, without the mana for most
		Wise.Class = TEXT("archmage");
		for (const FWarSpell& Each : WarMagic::Spells()) { Wise.Magic.Spells.Add(Each.Id); }
		UWarUnit* Hero = Test.Match->SpawnUnit(TEXT("human-hero"), 1, FVector(900.f, 0.f, 0.f), 0.f, &Wise);
		TSet<FName> Shown;
		for (int32 Page = 0; Page < 5; ++Page)
		{
			const TArray<FWarButton> Cards = WarHud::Spells(*Test.Match, {Hero}, Page);
			Fits(Cards, TEXT("hero"));
			for (const FWarButton& Each : Cards) { Shown.Add(Each.Id); }
			TestTrue(TEXT("a page holds 16, each with a key of its own"), Cards.Num() <= 16 && Cards.Num() <= WarHud::MostCards);
		}
		TestEqual(TEXT("all in five pages, and the card that turns them"), Shown.Num(), 71);
	}
	{
		// Every artifact, worn and in a chest; the longest ordinary items.
		const FWarTable* Table = FWarCatalog::Get().Table(TEXT("hero-items"), TEXT("artifacts"));
		for (int32 Index = 0; Index < Table->Rows.Num(); ++Index)
		{
			FScreenWorld Test;
			FWarHero Rich;
			const FWarItem Artifact = WarItems::Artifact(FName(*Table->Rows[Index][0]));
			FWarItem Long;
			Long.Kind = TEXT("necklace");
			Long.Name = TEXT("Manvalia's Adamantine Necklace of the Leviathans");
			Long.Powers[0] = TEXT("constitution");
			Long.Powers[1] = TEXT("resistance");
			Long.Powers[2] = TEXT("merchant");
			Long.Values[0] = Long.Values[1] = Long.Values[2] = 3;
			Rich.Items.Put(Rich.Items.PlaceFor(Artifact), Artifact);
			Rich.Items.Put(7, Artifact);
			Rich.Items.Put(8, Long);
			Test.Match->SpawnUnit(TEXT("human-hero"), 1, FVector::ZeroVector, 0.f, &Rich);
			UWarItems& Items = *Test.World->GetSubsystem<UWarItems>();
			Items.Lay(FVector::ZeroVector, {Artifact, Long});
			Fits(WarHud::Items(*Test.Match, 1), TEXT("items"));
			Items.Offer(1, 5, 40);
			Fits(WarHud::Items(*Test.Match, 1), TEXT("an offer"));
		}
	}
	// Nothing is there and nothing can be paid; then all is there, and still nothing can be paid.
	for (const bool bAll : {false, true})
	{
		FScreenWorld Test;
		AWarSide& Side = *Test.Match->Side(1);
		Side.Stock = {};
		if (bAll)
		{
			for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
			{
				if (Each.Value.Race == Side.Race) { Test.Building(Each.Key, 1, 9000.f, 0.f)->Level = FMath::Max(1, FWarBuildingPlan::Of(Each.Key).Levels.Num()); }
			}
		}
		Fits(WarHud::Buildings(*Test.Match, 1, false), TEXT("buildings"));
		Fits(WarHud::Buildings(*Test.Match, 1, true), TEXT("walls"));
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			UWarBuilding* House = Test.Building(Each.Key, 1, -20000.f, 0.f);
			for (int32 Level = 1; Level <= FMath::Max(1, House->Plan().Levels.Num()); ++Level)
			{
				House->Level = Level;
				Fits(WarHud::Products(*Test.Match, *House), *Each.Key.ToString());
			}
			House->GetOwner()->Destroy();
		}
	}
	return true;
}

WAR_TEST(FWarScreenSandboxTest, "Hud.Screen.Sandbox")
bool FWarScreenSandboxTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	TestNull(TEXT("regular matches reject additions"), Screen.AddTestUnit(TEXT("wisp"), 2));
	Test.Match->Side(1)->bTest = true;
	Test.Match->Side(2)->StartPoint = FVector(5000, 0, 0);
	Screen.PressKey(EKeys::Escape);
	Screen.TestUnit = TEXT("wisp");
	UWarSight& Sight = *Test.World->GetSubsystem<UWarSight>();
	Sight.Begin(EWarFog::Hidden, 8000.f);
	for (bool bKeys : {false, true})
	{
		for (int32 Team : {1, 2})
		{
			const int32 Before = Test.Match->Bodies().Num();
			if (bKeys) Screen.PressKey(Team == 1 ? EKeys::One : EKeys::Two);
			else Screen.GiveTestUnit(Team);
			if (!TestEqual(TEXT("one unit added"), Test.Match->Bodies().Num(), Before + 1)) return false;
			const UWarUnit* Added = Cast<UWarUnit>(Test.Match->Bodies().Last().Get());
			TestTrue(TEXT("a foreign unit belongs to its chosen side at its base"), Added && Added->GetSide() == Team &&
				Added->UnitType().Id == TEXT("wisp") && FVector::Dist2D(Added->Place(), Test.Match->Side(Team)->StartPoint) < 1600);
		}
		if (bKeys) Screen.PressKey(EKeys::G);
		else Screen.ToggleTestFog();
		TestEqual(TEXT("button reveals and key restores fog"), Sight.IsOn(), bKeys);
	}
	return true;
}

WAR_TEST(FWarScreenBenchTest, "Hud.Screen.Bench")
bool FWarScreenBenchTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarBench& Bench = Screen.Bench();
		TestFalse(TEXT("a match has no bench"), Screen.IsBenchShown() || Screen.PressKey(EKeys::BackSpace));
		Screen.Lead(2);
		TestEqual(TEXT("nor can its enemy be led"), Screen.Side(), 1);
		Bench.SavedFile = FPaths::ProjectIntermediateDir() / TEXT("BenchArmiesOfTheScreen.json");
		IFileManager::Get().Delete(*Bench.SavedFile);
		ON_SCOPE_EXIT { IFileManager::Get().Delete(*Bench.SavedFile); };
		Bench.Open(TEXT("?Bench=1?Army1=dwarves_dwarf-infantry.4?Army2=orcs_orc.4"), false);
		TestTrue(TEXT("it begins with its armies open"), Screen.IsBenchOpen());
		const auto Do = [&](const FKey& Key, TFunctionRef<void()> Click, bool bCtrl = false, bool bShift = false) { bKeys ? (void)Screen.PressKey(Key, bCtrl, bShift) : Click(); };

		// Saved, all away, and back as they were (T720).
		Screen.BenchName[0] = TEXT("Four");
		Do(EKeys::F5, [&] { Screen.SaveBenchArmy(1); });
		TestTrue(TEXT("saved under the written name"), Bench.Saved().Num() == 1 && Bench.SavedAs(1) == TEXT("Four") && Screen.BenchName[0].IsEmpty());
		Screen.OpenBench(false);
		Do(EKeys::Delete, [&] { Screen.ClearBench(); }, true);
		TestTrue(TEXT("both armies cleared, the lists open"), Bench.Alive(1).IsEmpty() && Bench.Alive(2).IsEmpty() && Screen.IsBenchOpen());
		Do(EKeys::F6, [&] { Screen.TakeBenchArmy(1, TEXT("Four")); });
		TestTrue(TEXT("the saved one stands again"), Bench.Alive(1).Num() == 4 && Bench.SavedAs(1) == TEXT("Four"));
		Do(EKeys::F6, [&] { Bench.Forget(1); }, true);
		TestTrue(TEXT("forgotten"), Bench.Saved().IsEmpty() && Bench.Alive(1).Num() == 4);

		// The third unit of each side, counted from the first.
		Screen.PressKey(EKeys::PageDown);
		Screen.PressKey(EKeys::PageDown);
		const FName Third = Bench.Roster(1)[2];
		const int32 Had = Bench.Army(1).Count(Third);
		Do(EKeys::Equals, [&] { Bench.Change(1, Third, 10); }, false, true);
		Do(EKeys::Hyphen, [&] { Bench.Change(1, Third, -1); });
		TestEqual(TEXT("ten more and one less"), Bench.Army(1).Count(Third), Had + 9);
		Test.Run(1.f);
		TestEqual(TEXT("they stand on the map"), Bench.Alive(1).Num(), Had ? 13 : 4 + 9);
		while (Screen.BenchSide() == 1) { Screen.PressKey(EKeys::PageDown); }
		TestEqual(TEXT("down into the other side, first its race"), Screen.BenchRow(), int32(INDEX_NONE));
		const TArray<FName> Races = WarBench::Races();
		const FName Next = Races[(Races.IndexOfByKey(FName(TEXT("orcs"))) + 1) % Races.Num()];
		Do(EKeys::Equals, [&] { Screen.SetBenchRace(2, Next); });
		TestTrue(TEXT("the enemy is of another race"), Bench.Army(2).Race == Next && Test.Match->Side(2)->Race == Next);
		Do(EKeys::Delete, [&] { Bench.Empty(2); });
		TestEqual(TEXT("without an army"), Bench.Army(2).Size(), 0);
		Screen.SetBenchRace(2, TEXT("orcs"));
		Do(EKeys::End, [&] { Bench.NextApart(); });
		TestEqual(TEXT("farther apart"), Bench.Apart(), 60);
		Do(EKeys::BackSpace, [&] { Bench.Place(); });
		TestEqual(TEXT("placed at once"), Bench.Alive(2).Num(), 10);

		// What each side has learned (T726): the same rows and keys, another list.
		Do(EKeys::F7, [&] { Screen.ShowBenchLore(true); });
		TestTrue(TEXT("the researches are shown"), Screen.IsBenchLore());
		while (Screen.BenchSide() == 2) { Screen.PressKey(EKeys::PageUp); }
		TestEqual(TEXT("up into the last research of the other side"), Screen.BenchRow(), Bench.Lore(1).Num() - 1);
		const FName Last = Bench.Lore(1).IsEmpty() ? FName() : Bench.Lore(1).Last();
		Do(EKeys::Equals, [&] { Bench.Learn(1, Last, true); });
		TestTrue(TEXT("learned"), Test.Match->Side(1)->Known.Contains(Last));
		Do(EKeys::Hyphen, [&] { Bench.Learn(1, Last, false); });
		TestTrue(TEXT("and not"), Bench.Army(1).Known.IsEmpty() && Test.Match->Side(1)->Known.IsEmpty());
		Do(EKeys::Equals, [&] { Bench.LearnAll(1, true); }, false, true);
		TestTrue(TEXT("all of them"), Bench.Lore(1).Num() > 10 && Test.Match->Side(1)->Known.Num() == Bench.Lore(1).Num());
		const int32 Units = Bench.Army(1).Size();
		Do(EKeys::Delete, [&] { Bench.LearnAll(1, false); });
		TestTrue(TEXT("none, and the army stays"), Test.Match->Side(1)->Known.IsEmpty() && Bench.Army(1).Size() == Units);
		Do(EKeys::F7, [&] { Screen.ShowBenchLore(false); });
		TestTrue(TEXT("the units again"), !Screen.IsBenchLore());
		Bench.Place();

		for (const TPair<FKey, int32>& Each : {TPair<FKey, int32>(EKeys::F2, 2), {EKeys::F3, 1}, {EKeys::F4, 0}})
		{
			const auto Is = [&](bool bOn) { return Bench.IsAttacking(1) == (bOn && Each.Value != 2) && Bench.IsAttacking(2) == (bOn && Each.Value != 1); };
			Do(Each.Key, [&] { Bench.Order(Each.Value, EWarBenchOrder::Attack); });
			TestTrue(Each.Key.ToString() + TEXT(" attacks"), Is(true));
			Do(Each.Key, [&] { Bench.Order(Each.Value, EWarBenchOrder::Stop); }, true);
			TestTrue(Each.Key.ToString() + TEXT(" with Ctrl stops"), Is(false));
			Do(Each.Key, [&] { Bench.Order(Each.Value, EWarBenchOrder::Back); }, false, true);
			const UWarUnit* Somebody = Bench.Alive(FMath::Max(Each.Value, 1))[0];
			TestTrue(Each.Key.ToString() + TEXT(" with Shift goes back"), Is(false) && Somebody->Now() && Somebody->Now()->Kind == EWarOrder::Move);
		}

		Do(EKeys::Insert, [&] { Screen.Lead(2); });
		Test.Player->Select({Bench.Alive(2)[0]});
		TestTrue(TEXT("the enemy obeys the player"), Screen.Side() == 2 && Test.Player->SelectedUnits().Num() == 1);
		Do(EKeys::Insert, [&] { Screen.Lead(1); });
		TestTrue(TEXT("and no more"), Screen.Side() == 1 && Test.Player->SelectedUnits().IsEmpty());
		const int32 Speed = Screen.Speed();
		Do(EKeys::Home, [&] { Screen.SetSpeed(Speed + 1); });
		TestEqual(TEXT("faster"), Screen.Speed(), Speed + 1);

		Test.Eye->GoTo(FVector(4000.f, 0.f, 0.f));
		Do(EKeys::BackSpace, [&] { Screen.PlaceBenchHere(); }, false, true);
		TestTrue(TEXT("placed where the camera looks"), FVector::Dist2D(Bench.Middle(), FVector(4000.f, 0.f, 0.f)) < 10.f);
		Do(EKeys::F1, [&] { Screen.OpenBench(false); });
		TestTrue(TEXT("the armies close, the orders stay"), !Screen.IsBenchOpen() && Screen.IsBenchShown());
		Do(EKeys::F1, [&] { Screen.OpenBench(true); });
		Screen.PressKey(EKeys::Escape);
		TestTrue(TEXT("Esc closes them too, without the menu"), !Screen.IsBenchOpen() && !Screen.IsMenuOpen());
	}
	return true;
}

WAR_TEST(FWarScreenBuildTest, "Hud.Screen.Build")
bool FWarScreenBuildTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	UWarUnit* Fighter = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
	Test.Player->Select({Smith, Fighter});
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		TestTrue(TEXT("B opens the buildings"), Screen.Dialog() == EWarDialog::Buildings);
		bKeys ? (void)Screen.PressKey(EKeys::C) : Screen.Pick(TEXT("citadel"));
		TestTrue(TEXT("then a Citadel is in hand"), Screen.Dialog() == EWarDialog::None && Screen.Placing().Type == TEXT("citadel") && Test.Player->HasMode());
		Test.Player->EndMode();
		TestTrue(TEXT("and put away"), Screen.Placing().Type.IsNone());
	}
	Screen.Pick(TEXT("citadel"));
	TestTrue(TEXT("without the dialog no card can be picked"), Screen.Placing().Type.IsNone());
	Test.Building(TEXT("citadel"), 1, 9000.f, 0.f);
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::W) : Screen.Press(TEXT("walls"));
		bKeys ? (void)Screen.PressKey(EKeys::T) : Screen.Pick(TEXT("tower"));
		TestTrue(TEXT("a Dwarven Tower is in hand"), Screen.Placing().Type == TEXT("tower"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? 0.f : 1000.f, 0.f), false);
		TestTrue(TEXT("and is asked for"), Test.Last(TEXT("place"), TEXT("tower")));
	}
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::A) : Screen.Pick(TEXT("armory"));
		TestTrue(TEXT("an Armory is in hand"), Screen.Placing().Type == TEXT("armory"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? -2000.f : -4000.f, 0.f), false);
		TestTrue(TEXT("and is asked for too"), Test.Last(TEXT("place"), TEXT("armory")));
	}
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::F) : Screen.Pick(TEXT("foundry"));
		TestTrue(TEXT("a Foundry is in hand"), Screen.Placing().Type == TEXT("foundry"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? -6000.f : -8000.f, 0.f), false);
		TestTrue(TEXT("and is asked for as well"), Test.Last(TEXT("place"), TEXT("foundry")));
	}
	for (UWarBody* Body : Test.Match->Bodies())
	{
		if (UWarBuilding* Base = Cast<UWarBuilding>(Body)) { Base->Level = 2; } // the Workshop needs it
	}
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::W) : Screen.Pick(TEXT("workshop"));
		TestTrue(TEXT("a Workshop is in hand"), Screen.Placing().Type == TEXT("workshop"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? -10000.f : -12000.f, 0.f), false);
		TestTrue(TEXT("and is asked for like the others"), Test.Last(TEXT("place"), TEXT("workshop")));
	}
	for (const bool bKeys : {true, false}) // the Trading Post needs level 2 as well
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::P) : Screen.Pick(TEXT("trading-post"));
		TestTrue(TEXT("a Trading Post is in hand"), Screen.Placing().Type == TEXT("trading-post"));
		Screen.Click(nullptr, FVector(-5000.f, bKeys ? -10000.f : -13000.f, 0.f), false);
		TestTrue(TEXT("and is asked for with its yard"), Test.Last(TEXT("place"), TEXT("trading-post")));
	}
	for (UWarBody* Body : Test.Match->Bodies())
	{
		if (UWarBuilding* Base = Cast<UWarBuilding>(Body)) { Base->Level = 3; } // the Eyrie needs it
	}
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::E) : Screen.Pick(TEXT("eyrie"));
		TestTrue(TEXT("an Eyrie is in hand"), Screen.Placing().Type == TEXT("eyrie"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? -14000.f : -16000.f, 0.f), false);
		TestTrue(TEXT("and is asked for at its price"), Test.Last(TEXT("place"), TEXT("eyrie")));
	}
	for (const bool bKeys : {true, false}) // the Mortar needs level 3 too, and is among the walls
	{
		bKeys ? (void)Screen.PressKey(EKeys::W) : Screen.Press(TEXT("walls"));
		bKeys ? (void)Screen.PressKey(EKeys::M) : Screen.Pick(TEXT("mortar"));
		TestTrue(TEXT("a Mortar is in hand"), Screen.Placing().Type == TEXT("mortar"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? -18000.f : -20000.f, 0.f), false);
		TestTrue(TEXT("and is asked for beside the walls"), Test.Last(TEXT("place"), TEXT("mortar")));
	}
	for (const bool bKeys : {true, false}) // the Brewery needs level 3 too
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Pick(TEXT("brewery"));
		TestTrue(TEXT("a Brewery is in hand"), Screen.Placing().Type == TEXT("brewery"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? -18000.f : -20000.f, 0.f), false);
		TestTrue(TEXT("and is asked for with its own card"), Test.Last(TEXT("place"), TEXT("brewery")));
	}
	for (UWarBody* Body : Test.Match->Bodies())
	{
		if (UWarBuilding* Base = Cast<UWarBuilding>(Body)) { Base->Level = 4; } // the College needs it
	}
	for (const bool bKeys : {true, false}) // O, because C is the Citadel
	{
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::O) : Screen.Pick(TEXT("college"));
		TestTrue(TEXT("a College is in hand"), Screen.Placing().Type == TEXT("college"));
		Screen.Click(nullptr, FVector(5000.f, bKeys ? -18000.f : -20000.f, 0.f), false);
		TestTrue(TEXT("and is asked for beside the Citadel"), Test.Last(TEXT("place"), TEXT("college")));
	}

	Screen.Press(TEXT("build"));
	Screen.Pick(TEXT("citadel"));
	Screen.PressKey(EKeys::R);
	TestTrue(TEXT("Shift goes on"), !Screen.Click(nullptr, FVector(3020.f, 20.f, 0.f), true));
	if (TestTrue(TEXT("a place command"), Test.Last(TEXT("place"), TEXT("citadel"))))
	{
		const FWarCommand& Asked = Test.Asked.Last();
		TestTrue(TEXT("with the builder alone"), Asked.Units.Num() == 1 && Asked.Units[0] == Smith);
		TestTrue(TEXT("on the grid, turned once, in the queue"), Asked.Place.Equals(FVector(3000.f, 0.f, 0.f)) && Asked.Number == 1 && Asked.bQueue);
	}
	TestTrue(TEXT("a plain click ends it"), Screen.Click(nullptr, FVector(-3000.f, 0.f, 0.f), false));

	Test.Asked.Reset();
	Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
	TestFalse(TEXT("on a building it cannot stand"), Screen.Click(nullptr, FVector(3000.f, 0.f, 0.f), false));
	TestTrue(TEXT("and the reason is told"), Test.Asked.IsEmpty() && Screen.IsWarning() && !Screen.Status().IsEmpty());
	Test.Player->EndMode();

	Test.Match->Side(1)->Stock = {};
	Screen.Press(TEXT("build"));
	Screen.PressKey(EKeys::C);
	TestTrue(TEXT("without gold nothing is in hand"), Screen.Placing().Type.IsNone() && Screen.Status() == TEXT("Needs 100 gold, 100 stone more"));
	return true;
}

WAR_TEST(FWarScreenProduceTest, "Hud.Screen.Produce")
bool FWarScreenProduceTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
	UWarBuilding* Works = Test.Building(TEXT("foundry"), 1, 6000.f, 0.f);
	UWarBuilding* School = Test.Building(TEXT("college"), 1, 6000.f, 4000.f); // the Battering Ram needs it
	Test.Player->Select({Works});
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		TestTrue(TEXT("K opens what it makes"), Screen.Dialog() == EWarDialog::Produce);
		bKeys ? (void)Screen.PressKey(EKeys::S) : Screen.Pick(TEXT("dwarven-smith"));
		TestTrue(TEXT("a Smith"), Test.Last(TEXT("train"), TEXT("dwarven-smith")) && Test.Asked.Last().Subject == Works);
		TestTrue(TEXT("and another can follow"), Screen.Dialog() == EWarDialog::Produce);
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Pick(TEXT("ballista"));
		TestTrue(TEXT("a Ballista"), Test.Last(TEXT("train"), TEXT("ballista")) && Test.Asked.Last().Subject == Works);
		bKeys ? (void)Screen.PressKey(EKeys::R) : Screen.Pick(TEXT("battering-ram"));
		TestTrue(TEXT("a Battering Ram"), Test.Last(TEXT("train"), TEXT("battering-ram")) && Test.Asked.Last().Subject == Works);
		bKeys ? (void)Screen.PressKey(EKeys::C) : Screen.Pick(TEXT("catapult"));
		TestTrue(TEXT("a Catapult"), Test.Last(TEXT("train"), TEXT("catapult")) && Test.Asked.Last().Subject == Works);
		bKeys ? (void)Screen.PressKey(EKeys::W) : Screen.Pick(TEXT("weaponsmith-1"));
		TestTrue(TEXT("a research"), Test.Last(TEXT("research"), TEXT("weaponsmith-1")));
		Screen.PressKey(EKeys::Escape);
	}
	School->GetOwner()->Destroy();
	UWarBuilding* Eyrie = Test.Building(TEXT("eyrie"), 1, 9000.f, 0.f);
	Citadel->Level = 3;
	Test.Player->Select({Eyrie});
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		bKeys ? (void)Screen.PressKey(EKeys::E) : Screen.Pick(TEXT("eagle"));
		TestTrue(TEXT("an Eagle"), Test.Last(TEXT("train"), TEXT("eagle")) && Test.Asked.Last().Subject == Eyrie);
		Test.Asked.Reset();
		Screen.PressKey(EKeys::Escape);
	}
	Citadel->Level = 4;
	Eyrie->Level = 2;
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		bKeys ? (void)Screen.PressKey(EKeys::G) : Screen.Pick(TEXT("griffon"));
		TestTrue(TEXT("a Griffon"), Test.Last(TEXT("train"), TEXT("griffon")) && Test.Asked.Last().Subject == Eyrie);
		Test.Asked.Reset();
		Screen.PressKey(EKeys::Escape);
	}
	Citadel->Level = 5; // the Dragon needs the highest Citadel and Eyrie
	Eyrie->Level = 3;
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		bKeys ? (void)Screen.PressKey(EKeys::D) : Screen.Pick(TEXT("dragon"));
		TestTrue(TEXT("a Dragon"), Test.Last(TEXT("train"), TEXT("dragon")) && Test.Asked.Last().Subject == Eyrie);
		Test.Asked.Reset();
		Screen.PressKey(EKeys::Escape);
	}
	UWarBuilding* Armory = Test.Building(TEXT("armory"), 1, 12000.f, 0.f);
	Test.Building(TEXT("brewery"), 1, 15000.f, 0.f);
	Test.Building(TEXT("workshop"), 1, 18000.f, 0.f);
	Test.Player->Select({Armory});
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Pick(TEXT("dwarf-berserker"));
		TestTrue(TEXT("a Berserker"), Test.Last(TEXT("train"), TEXT("dwarf-berserker")) && Test.Asked.Last().Subject == Armory);
		bKeys ? (void)Screen.PressKey(EKeys::C) : Screen.Pick(TEXT("dwarf-crossbow"));
		TestTrue(TEXT("a Crossbow"), Test.Last(TEXT("train"), TEXT("dwarf-crossbow")) && Test.Asked.Last().Subject == Armory);
		Test.Asked.Reset();
		Screen.PressKey(EKeys::Escape);
	}
	Citadel->Level = 5;
	UWarBuilding* College = Test.Building(TEXT("college"), 1, 21000.f, 0.f);
	Test.Player->Select({College});
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		bKeys ? (void)Screen.PressKey(EKeys::R) : Screen.Pick(TEXT("runelord"));
		TestTrue(TEXT("a RuneLord"), Test.Last(TEXT("train"), TEXT("runelord")) && Test.Asked.Last().Subject == College);
		Test.Asked.Reset();
		Screen.PressKey(EKeys::Escape);
	}
	College->GetOwner()->Destroy();
	Test.Player->Select({Citadel});
	Test.Match->Side(1)->Stock = {5000, 5000, 5000, 5000}; // a Titan costs 1200 of each
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		bKeys ? (void)Screen.PressKey(EKeys::L) : Screen.Pick(TEXT("dwarf-lord"));
		TestTrue(TEXT("a Lord"), Test.Last(TEXT("train"), TEXT("dwarf-lord")) && Test.Asked.Last().Subject == Citadel);
		bKeys ? (void)Screen.PressKey(EKeys::T) : Screen.Pick(TEXT("titan-dwarf"));
		TestTrue(TEXT("the Titan"), Test.Last(TEXT("train"), TEXT("titan-dwarf")) && Test.Asked.Last().Subject == Citadel);
		Test.Asked.Reset();
		Screen.PressKey(EKeys::Escape);
	}
	Citadel->Level = 1;
	Test.Player->Select({Works});
	Screen.PressKey(EKeys::K);
	const int32 Before = Test.Asked.Num();
	Screen.Pick(TEXT("catapult"));
	TestTrue(TEXT("a Catapult needs the College"), Test.Asked.Num() == Before && Screen.Status() == TEXT("Needs a College"));

	Works->Queue.SetNum(3);
	Screen.CancelQueued(1);
	TestTrue(TEXT("a click takes one out"), Test.Last(TEXT("cancel"), NAME_None) && Test.Asked.Last().Number == 1);
	Screen.PressKey(EKeys::Delete);
	TestEqual(TEXT("Delete takes the last"), Test.Asked.Last().Number, 2);

	Screen.PressKey(EKeys::Delete, true);
	TestEqual(TEXT("with Ctrl all of it"), Test.Asked.Last().Number, -1);
	Screen.PressKey(EKeys::S, true);
	TestTrue(TEXT("Ctrl and a letter repeats"), Test.Last(TEXT("train"), TEXT("dwarven-smith")) && Test.Asked.Last().Number == 1);
	Screen.Pick(TEXT("dwarven-smith"), true);
	TestTrue(TEXT("so does a click"), Test.Last(TEXT("train"), TEXT("dwarven-smith")) && Test.Asked.Last().Number == 1);

	Citadel->Hurt(100.f, nullptr);
	Test.Mine(EWarResource::Gold, 1, War::Neutral, 3000.f, 1500.f);
	Test.Player->Select({Citadel});
	Screen.Refresh();
	TestTrue(TEXT("another selection closes the cards"), Screen.Dialog() == EWarDialog::None);
	for (const bool bKeys : {true, false})
	{
		Test.Asked.Reset();
		bKeys ? (void)Screen.PressKey(EKeys::U) : Screen.Press(TEXT("upgrade"));
		TestTrue(TEXT("without the page of the building nothing asks for the next level"), Test.Asked.IsEmpty());
	}
	Screen.PressKey(EKeys::X);
	Screen.Click(nullptr, FVector(2000.f, 2000.f, 0.f), false);
	TestTrue(TEXT("X and a click set the rally point"), Test.Last(TEXT("rally"), NAME_None) && Test.Asked.Last().Place.Equals(FVector(2000.f, 2000.f, 0.f)));
	for (const bool bFast : {false, true})
	{
		Screen.PressKey(EKeys::E, bFast);
		TestTrue(TEXT("E repairs, with Ctrl fast"), Test.Last(TEXT("repair"), NAME_None) && Test.Asked.Last().Number == int32(bFast));
		Screen.Press(bFast ? TEXT("repair-fast") : TEXT("repair-building"));
		TestTrue(TEXT("and by its button"), Test.Last(TEXT("repair"), NAME_None) && Test.Asked.Last().Number == int32(bFast));
	}
	Test.World->GetSubsystem<UWarBuildings>()->OnTold.Broadcast(1, TEXT("No room"));
	TestTrue(TEXT("what the buildings tell is news"), Screen.Status() == TEXT("No room") && Screen.Messages().Shown()->Text == TEXT("No room"));
	Screen.PressKey(EKeys::C, true);
	TestTrue(TEXT("Ctrl+C converts from the Citadel"), Test.Last(TEXT("convert"), NAME_None) && Test.Asked.Last().Subject == Citadel);
	Screen.PressKey(EKeys::D, true);
	TestTrue(TEXT("Ctrl+D razes"), Test.Last(TEXT("raze"), NAME_None) && Test.Asked.Last().Subject == Citadel);
	Test.Asked.Reset();
	Screen.Press(TEXT("destroy"));
	TestTrue(TEXT("so does its button"), Test.Last(TEXT("raze"), NAME_None) && Test.Asked.Last().Subject == Citadel);

	// The page of a building begins with its next level, and leaves the orders at hand.
	for (const bool bKeys : {true, false})
	{
		Test.Asked.Reset();
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		bKeys ? (void)Screen.PressKey(EKeys::U) : Screen.Pick(TEXT("upgrade"));
		TestTrue(TEXT("its first card is the next level"), Screen.Cards().Num() > 1 && Screen.Cards()[0].Id == TEXT("upgrade") && Test.Last(TEXT("upgrade"), NAME_None));
		bKeys ? (void)Screen.PressKey(EKeys::E) : Screen.Press(TEXT("repair-building"));
		TestTrue(TEXT("a letter without a card is that of an order"), Test.Last(TEXT("repair"), NAME_None));
		Test.Asked.Reset();
		Screen.PressKey(EKeys::D, true);
		TestTrue(TEXT("but nothing is torn down by a wrong letter"), Test.Asked.IsEmpty());
		bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce"));
		TestTrue(TEXT("the same again closes it"), Screen.Dialog() == EWarDialog::None);
	}
	return true;
}

namespace
{
/** From level to level by the key and by the button. Mesh: the name of the look of a level. */
bool RaiseThrough(FAutomationTestBase& Of, FName Type, int32 Top, TFunctionRef<FString(int32)> Mesh)
{
	const auto TestTrue = [&Of](const FString& What, bool bIs) { return Of.TestTrue(What, bIs); };
	const auto TestEqual = [&Of](const FString& What, const auto& Is, const auto& Want, auto... Near) { return Of.TestEqual(What, Is, Want, Near...); };
	for (const bool bKeys : {true, false})
	{
		FWarHudWorld Test; // here the orders are carried out
		AWarPlayerController* Player = Test.World->SpawnActor<AWarPlayerController>();
		Player->Possess(Test.World->SpawnActor<AWarCameraPawn>());
		FActorSpawnParameters How;
		How.Owner = Player;
		AWarScreen& Screen = *Test.World->SpawnActor<AWarScreen>(How);
		UWarBuildings* Town = Test.World->GetSubsystem<UWarBuildings>();
		if (!FWarBuildingPlan::Of(Type).bBase)
		{
			UWarBuilding* Base = Town->SpawnBuilding(TEXT("citadel"), 1, FVector(9000.f, 0.f, 0.f), 0, true);
			if (!TestTrue(TEXT("a Citadel to raise it from"), Base != nullptr)) { return false; }
			Base->Level = 5; // its higher levels need it
		}
		UWarBuilding* House = Town->SpawnBuilding(Type, 1, FVector::ZeroVector, 0, true);
		const ARTSBuilding* Model = House ? Cast<ARTSBuilding>(House->GetOwner()) : nullptr;
		if (!TestTrue(TEXT("it has its model"), Model != nullptr))
		{
			return false;
		}
		const UStaticMeshComponent* Body = CastChecked<UStaticMeshComponent>(Model->GetRootComponent());
		const auto Seen = [&] { return GetNameSafe(Body->GetStaticMesh()); };
		const auto Share = [&] { return Body->GetCustomPrimitiveData().Data[0]; };
		const auto Ask = [&] 
		{
			Screen.Refresh();
			if (Screen.Dialog() != EWarDialog::Produce) { bKeys ? (void)Screen.PressKey(EKeys::K) : Screen.Press(TEXT("produce")); }
			bKeys ? (void)Screen.PressKey(EKeys::U) : Screen.Pick(TEXT("upgrade"));
		};
		Player->Select({House});
		for (int32 Level = 2; Level <= Top; ++Level)
		{
			const FString Below = Mesh(Level - 1);
			const FString Own = Mesh(Level);
			const FString Says = FString::Printf(TEXT(" (%s to level %d)"), bKeys ? TEXT("key") : TEXT("button"), Level);
			const FWarCost Full{5000, 5000, 5000, 5000};
			Test.Match->Side(1)->Stock = Full;
			Ask();
			if (!TestTrue(TEXT("it is in work") + Says, House->Queue.Num() == 1 && House->Queue[0].What == Type))
			{
				return false;
			}
			for (const float Part : {0.1f, 0.4f, 0.7f})
			{
				House->Queue[0].Done = House->Queue[0].Seconds * Part;
				Test.Run(0.2f);
				const FWarWork& Now = House->Queue[0];
				TestEqual(TEXT("the work is seen") + Says, Seen(), Own + TEXT("Raise"));
				TestEqual(TEXT("as far as it is") + Says, Share(), Now.Done / Now.Seconds, 0.002f);
			}
			const float High = Share();
			bKeys ? (void)Screen.PressKey(EKeys::Delete) : Screen.CancelQueued(0);
			TestTrue(TEXT("cancelled and paid back") + Says, House->Queue.IsEmpty() && Test.Match->Side(1)->Stock == Full);
			Test.Run(3.f);
			TestTrue(TEXT("it goes back piece by piece") + Says, Seen() == Own + TEXT("Raise") && Share() < High - 0.04f && Share() > 0.f);
			Ask();
			const float Back = Share();
			Test.Run(1.f);
			TestTrue(TEXT("asked for again it still goes down to meet the new work") + Says, House->Queue.Num() == 1 && Share() < Back && Share() > 0.f);
			bKeys ? (void)Screen.PressKey(EKeys::Delete) : Screen.CancelQueued(0);
			TestTrue(TEXT("until the level below stands there") + Says, Test.Until([&] { return Model->Raised <= 0.f; }, 60.f) > 0.f && Seen() == Below && House->Level == Level - 1);

			Ask();
			Test.Run(1.f);
			House->Queue[0].Done = House->Queue[0].Seconds - 0.5f;
			Test.Run(1.f);
			TestTrue(TEXT("the new level stands at the end") + Says, House->Level == Level && Seen() == Own && Model->Raised == 0.f && Share() == 1.f);
		}
		Ask();
		TestTrue(TEXT("nothing above the last level"), House->Queue.IsEmpty());
	}
	return true;
}
}

WAR_TEST(FWarScreenUpgradeTest, "Hud.Screen.Upgrade")
bool FWarScreenUpgradeTest::RunTest(const FString&)
{
	return RaiseThrough(*this, TEXT("citadel"), 5, [](int32 Level) { return Level == 1 ? FString(TEXT("SM_CitadelWbc2")) : FString::Printf(TEXT("SM_Citadel%dWbc2"), Level); });
}

WAR_TEST(FWarScreenPalaceTest, "Hud.Screen.PalaceUpgrade")
bool FWarScreenPalaceTest::RunTest(const FString&)
{
	return RaiseThrough(*this, TEXT("palace"), 5, [](int32 Level) { return Level == 1 ? FString(TEXT("SM_Palace")) : FString::Printf(TEXT("SM_Palace%d"), Level); });
}

WAR_TEST(FWarScreenOrcholdTest, "Hud.Screen.OrcholdUpgrade")
bool FWarScreenOrcholdTest::RunTest(const FString&)
{
	return RaiseThrough(*this, TEXT("orchold"), 5, [](int32 Level) { return Level == 1 ? FString(TEXT("SM_Orchold")) : FString::Printf(TEXT("SM_Orchold%d"), Level); });
}

WAR_TEST(FWarScreenEyrieTest, "Hud.Screen.EyrieUpgrade")
bool FWarScreenEyrieTest::RunTest(const FString&)
{
	return RaiseThrough(*this, TEXT("eyrie"), 3, [](int32 Level) { return Level == 1 ? FString(TEXT("SM_Eyrie")) : FString::Printf(TEXT("SM_Eyrie%d"), Level); });
}

WAR_TEST(FWarScreenTradeTest, "Hud.Screen.Trade")
bool FWarScreenTradeTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarBuilding* Post = Test.Building(TEXT("trading-post"), 1, 3000.f, 0.f);
		FWarCost& Stock = Test.Match->Side(1)->Stock;
		Stock = {0, 500, 900, 400};
		const auto Pick = [&](const FKey& Key, FName Card) { bKeys ? (void)Screen.PressKey(Key) : Screen.Pick(Card); };
		const auto Result = [&] { return Screen.Cards().IsEmpty() ? FString() : Screen.Cards().Last().Text; };
		const auto Asked = [&](FName From, FName For, int32 Amount)
		{
			const FWarCommand* Last = Test.Asked.IsEmpty() ? nullptr : &Test.Asked.Last();
			return Last && Last->Verb == TEXT("trade") && Last->Subject == Post && Last->What == From && Last->For == For && Last->Number == Amount;
		};
		const auto Chosen = [&] { return FString::JoinBy(Screen.Cards().FilterByPredicate([](const FWarButton& Each) { return Each.bOn; }), TEXT(" "), [](const FWarButton& Each) { return Each.Id.ToString(); }); };

		Test.Player->Select({Post});
		bKeys ? (void)Screen.PressKey(EKeys::T) : Screen.Press(TEXT("trade"));
		if (!TestTrue(TEXT("T opens the trade"), Screen.Dialog() == EWarDialog::Trade))
		{
			return false;
		}
		TestEqual(TEXT("what there is most of for what there is least of, 100 at first"), Chosen(), FString(TEXT("from-crystal for-gold amount-100")));
		TestEqual(TEXT("it says what comes out"), Result(), FString(TEXT("100 crystal for 50 gold")));
		Pick(EKeys::T, TEXT("trade"));
		TestTrue(TEXT("T again trades"), Asked(TEXT("crystal"), TEXT("gold"), 100));
		TestTrue(TEXT("and more can follow"), Screen.Dialog() == EWarDialog::Trade);

		Pick(EKeys::E, TEXT("from-stone"));
		Pick(EKeys::S, TEXT("for-metal"));
		Pick(EKeys::V, TEXT("amount-300"));
		TestEqual(TEXT("both and the amount can be chosen"), Result(), FString(TEXT("300 stone for 150 metal")));
		Pick(EKeys::T, TEXT("trade"));
		TestTrue(TEXT("and are asked for"), Asked(TEXT("stone"), TEXT("metal"), 300));
		Pick(EKeys::N, TEXT("amount-500"));
		TestEqual(TEXT("no more than there is"), Result(), FString(TEXT("400 stone for 200 metal. You have no more")));
		Stock.Metal = 970;
		Screen.Refresh();
		TestEqual(TEXT("nor than there is room for"), Result(), FString(TEXT("60 stone for 30 metal. There is no room for more")));
		Pick(EKeys::D, TEXT("for-stone"));
		TestEqual(TEXT("one for itself turns them round"), Chosen(), FString(TEXT("from-metal for-stone amount-500")));
		Pick(EKeys::D, TEXT("for-stone"));
		TestEqual(TEXT("the same again changes nothing"), Chosen(), FString(TEXT("from-metal for-stone amount-500")));

		Stock.Metal = 0;
		Screen.Refresh(); // ten times a second in a match
		Test.Asked.Reset();
		Pick(EKeys::T, TEXT("trade"));
		TestTrue(TEXT("without metal nothing is asked, and it says why"), Test.Asked.IsEmpty() && Screen.IsWarning() && Screen.Status() == TEXT("Too little metal to trade"));
		Screen.PressKey(EKeys::Escape);
		TestTrue(TEXT("Esc closes it"), Screen.Dialog() == EWarDialog::None && !Screen.IsMenuOpen());
		bKeys ? (void)Screen.PressKey(EKeys::T) : Screen.Press(TEXT("trade"));
		TestEqual(TEXT("the choice is still there"), Chosen(), FString(TEXT("from-metal for-stone amount-500")));

		Test.Player->Select({Test.Building(TEXT("armory"), 1, 6000.f, 0.f)});
		Screen.Refresh();
		TestTrue(TEXT("another building closes it"), Screen.Dialog() == EWarDialog::None);
		TestFalse(TEXT("where T means nothing"), Screen.PressKey(EKeys::T));
	}
	return true;
}

WAR_TEST(FWarScreenTowerTest, "Hud.Screen.Tower")
bool FWarScreenTowerTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarBuilding* Tower = Test.Building(TEXT("tower"), 1, 0.f, 0.f);
	TArray<UWarUnit*> Bows;
	for (int32 Index = 0; Index < 3; ++Index) { Bows.Add(Test.Unit(TEXT("dwarf-crossbow"), 1, 500.f, -200.f + 200.f * Index)); }
	const auto Inside = [&] { return Bows.FilterByPredicate([&](const UWarUnit* Each) { return Each->Inside() == Tower; }).Num(); };
	for (const bool bKeys : {true, false})
	{
		Test.Match->Click(1, Bows, Tower, Tower->Place(), false);
		TestTrue(TEXT("a right click sends them in"), Test.Until([&] { return Inside() == 3; }, 15.f) >= 0.f);
		Test.Player->Select({Tower});
		bKeys ? (void)Screen.PressKey(EKeys::O) : Screen.Press(TEXT("unload"));
		TestEqual(TEXT("Unload lets all out"), Inside(), 0);
	}
	Test.Match->Click(1, Bows, Tower, Tower->Place(), false);
	Test.Until([&] { return Inside() == 3; }, 15.f);
	UWarUnit* Second = Inside() == 3 ? Tower->Crew[1].Get() : nullptr;
	Screen.LetOut(1);
	TestTrue(TEXT("a click on one lets out that one"), Second && !Second->Inside() && Inside() == 2);
	Screen.LetOut(3);
	TestEqual(TEXT("an empty place lets out nobody"), Inside(), 2);
	return true;
}

WAR_TEST(FWarScreenWallsTest, "Hud.Screen.Walls")
bool FWarScreenWallsTest::RunTest(const FString&)
{
	const auto InHand = [this](FScreenWorld& Test, FName Type, bool bKeys)
	{
		AWarScreen& Screen = *Test.Screen;
		Test.Player->EndMode();
		bKeys ? (void)Screen.PressKey(EKeys::W) : Screen.Press(TEXT("walls"));
		const FWarButton* Card = Screen.Cards().FindByPredicate([&](const FWarButton& Each) { return Each.Id == Type.ToString(); });
		if (!TestNotNull(*(TEXT("a card for ") + Type.ToString()), Card)) { return; }
		const FKey Key = Card->Key;
		bKeys ? (void)Screen.PressKey(Key) : Screen.Pick(Type);
		TestTrue(*(Type.ToString() + (bKeys ? TEXT(" is in hand by key") : TEXT(" is in hand by card"))), Screen.Placing().Type == Type);
	};
	const auto Pieces = [](const FScreenWorld& Test, FName Type)
	{
		return Test.Match->Bodies().FilterByPredicate([&](const UWarBody* Each) { return Each->Type == Type && Each->IsAlive(); }).Num();
	};
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 3000.f);
		Test.Player->Select({Smith});
		for (const TCHAR* Type : {TEXT("wall"), TEXT("rampart"), TEXT("wall-gate"), TEXT("rampart-gate")})
		{
			InHand(Test, Type, bKeys);
			Screen.Click(nullptr, FVector(6000.f, 0.f, 0.f), false);
			TestTrue(*(FString(Type) + TEXT(" is asked for")), Test.Last(TEXT("place"), Type));
		}
		for (const FName Type : {FName(TEXT("wall")), FName(TEXT("rampart"))})
		{
			Smith->Stop();
			const float Y = Type == TEXT("wall") ? 0.f : 1000.f;
			InHand(Test, Type, bKeys);
			Screen.Hover(FVector(0.f, Y, 0.f));
			TestTrue(TEXT("no line before the first click"), Screen.Placing().Line.IsEmpty());
			TestFalse(TEXT("Shift and a click begin a line"), Screen.Click(nullptr, FVector(0.f, Y, 0.f), true));
			TestTrue(TEXT("nothing is built yet"), !Smith->Now());
			Screen.Hover(FVector(1000.f, Y + 610.f, 0.f));
			TestEqual(TEXT("the line follows the mouse"), Screen.Placing().Line.Num(), 9);
			TestTrue(TEXT("along the longer way first"), Screen.Placing().Line.Num() == 9 && Screen.Placing().Line[5].At.Equals(FVector(1000.f, Y, 0.f), 1.0));
			TestTrue(*(TEXT("it says how many and what they cost: ") + Screen.Status()), Screen.Status().Contains(TEXT("9 pieces")));
			Screen.PressKey(EKeys::R);
			TestTrue(TEXT("R takes the other corner"), Screen.Placing().Line.Num() == 9 && Screen.Placing().Line[3].At.Equals(FVector(0.f, Y + 600.f, 0.f), 1.0));
			Screen.PressKey(EKeys::R);
			TestTrue(TEXT("again: aslant and then straight"), Screen.Placing().Line.Num() == 6 && Screen.Placing().Line[3].At.Equals(FVector(600.f, Y + 600.f, 0.f), 1.0));
			Screen.PressKey(EKeys::R);
			TestTrue(TEXT("again: straight and then aslant"), Screen.Placing().Line.Num() == 6 && Screen.Placing().Line[2].At.Equals(FVector(400.f, Y, 0.f), 1.0));
			Screen.PressKey(EKeys::R);
			TestTrue(TEXT("and round to the first"), Screen.Placing().Line.Num() == 9 && Screen.Placing().Line[5].At.Equals(FVector(1000.f, Y, 0.f), 1.0));
			TestFalse(TEXT("with Shift it goes on from there"), Screen.Click(nullptr, FVector(1000.f, Y, 0.f), true));
			TestEqual(TEXT("six pieces wait"), Smith->Queue().Num(), 6);
			TestTrue(TEXT("the last without it"), Screen.Click(nullptr, FVector(1000.f, Y - 400.f, 0.f), false));
			TestTrue(TEXT("all are to be built"), Smith->Doing(EWarOrder::Build) && Smith->Now()->What == Type);
			Test.Player->EndMode();
			TestTrue(TEXT("put away"), Screen.Placing().Type.IsNone() && Screen.Placing().Line.IsEmpty());
		}
		// And truly built.
		Smith->Stop();
		Test.Match->Side(1)->Cheats |= 1 << int32(EWarCheat::Instant);
		InHand(Test, TEXT("wall"), bKeys);
		Screen.Click(nullptr, FVector(0.f, -3000.f, 0.f), true);
		Screen.Click(nullptr, FVector(1400.f, -3000.f, 0.f), false);
		TestEqual(TEXT("eight pieces stand"), Pieces(Test, TEXT("wall")), 8);
		InHand(Test, TEXT("wall"), bKeys);
		Screen.Click(nullptr, FVector(0.f, -2000.f, 0.f), true);
		Screen.PressKey(EKeys::R);
		Screen.PressKey(EKeys::R);
		Screen.Click(nullptr, FVector(600.f, -1400.f, 0.f), true);
		TestEqual(TEXT("four more, aslant"), Pieces(Test, TEXT("wall")), 12);
		Screen.Click(nullptr, FVector(1000.f, -1800.f, 0.f), false);
		TestEqual(TEXT("and with Shift it goes on aslant"), Pieces(Test, TEXT("wall")), 14);
	}
	return true;
}

WAR_TEST(FWarScreenBoneWallsTest, "Hud.Screen.BoneWalls")
bool FWarScreenBoneWallsTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		Test.Match->Side(1)->Race = TEXT("orcs");
		UWarUnit* Kobold = Test.Unit(TEXT("kobold"), 1, 0.f, 3000.f);
		Test.Player->Select({Kobold});
		const auto InHand = [&](FName Type)
		{
			Test.Player->EndMode();
			bKeys ? (void)Screen.PressKey(EKeys::W) : Screen.Press(TEXT("walls"));
			const FWarButton* Card = Screen.Cards().FindByPredicate([&](const FWarButton& Each) { return Each.Id == Type.ToString(); });
			if (!TestNotNull(*(TEXT("a card for ") + Type.ToString()), Card)) { return; }
			const FKey Key = Card->Key;
			bKeys ? (void)Screen.PressKey(Key) : Screen.Pick(Type);
			TestTrue(*(Type.ToString() + (bKeys ? TEXT(" is in hand by key") : TEXT(" is in hand by card"))), Screen.Placing().Type == Type);
		};
		for (const TCHAR* Type : {TEXT("orc-wall"), TEXT("orc-wall-gate")})
		{
			InHand(Type);
			Screen.Click(nullptr, FVector(6000.f, 0.f, 0.f), false);
			TestTrue(*(FString(Type) + TEXT(" is asked for")), Test.Last(TEXT("place"), Type));
		}
		Kobold->Stop();
		Test.Match->Side(1)->Cheats |= 1 << int32(EWarCheat::Instant);
		InHand(TEXT("orc-wall"));
		Screen.Click(nullptr, FVector(0.f, 0.f, 0.f), true);
		Screen.Click(nullptr, FVector(1400.f, 0.f, 0.f), false);
		TestEqual(TEXT("eight pieces of bone stand"), Test.Match->Bodies().FilterByPredicate([&](const UWarBody* Each) { return Each->Type == TEXT("orc-wall") && Each->IsAlive(); }).Num(), 8);
	}
	return true;
}

WAR_TEST(FWarScreenWallMenTest, "Hud.Screen.WallMen")
bool FWarScreenWallMenTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarBuildings& Works = *Test.World->GetSubsystem<UWarBuildings>();
	TArray<UWarBuilding*> Wall;
	for (int32 X = 0; X < 8; ++X) { Wall.Add(Works.SpawnBuilding(TEXT("wall"), 1, FVector(X * 200.f, 0.f, 0.f), 0, true)); }
	UWarBuilding* Gate = Works.SpawnBuilding(TEXT("wall-gate"), 1, FVector(0.f, 3000.f, 0.f), 0, true);
	for (const bool bKeys : {true, false})
	{
		Test.Player->Select({Gate});
		bKeys ? (void)Screen.PressKey(EKeys::L) : Screen.Press(TEXT("lock"));
		TestTrue(TEXT("L locks the gate"), Gate->bLocked);
		bKeys ? (void)Screen.PressKey(EKeys::L) : Screen.Press(TEXT("lock"));
		TestFalse(TEXT("and opens it"), Gate->bLocked);
	}
	TArray<UWarUnit*> Bows;
	for (int32 Index = 0; Index < 2; ++Index) { Bows.Add(Test.Unit(TEXT("dwarf-crossbow"), 1, 100.f + 200.f * Index, 400.f)); }
	const auto Up = [&] { return Bows.FilterByPredicate([](const UWarUnit* Each) { return Each->Upon() != nullptr; }).Num(); };
	const auto Red = [&] { return Screen.WallPlaces().FilterByPredicate([](const FWarWallPlace& Each) { return Each.Unit != nullptr; }).Num(); };
	for (const bool bKeys : {true, false})
	{
		Test.Player->Select({Wall[3]});
		Screen.PressKey(EKeys::Q);
		TestTrue(FString::Printf(TEXT("three places are shown, none taken: %d, %d"), Screen.WallPlaces().Num(), Red()), Screen.WallPlaces().Num() == 3 && Red() == 0);
		Test.Match->Click(1, Bows, Wall[3], Wall[3]->Place(), false);
		TestTrue(TEXT("a right click sends them up"), Test.Until([&] { return Up() == 2; }, 20.f) >= 0.f);
		Test.Player->Select({Wall[3]});
		Screen.PressKey(EKeys::Q);
		TestTrue(TEXT("theirs are taken"), Screen.WallPlaces().Num() == 3 && Red() == 2);
		TestTrue(TEXT("the panel names them"), Screen.Panel().Crew.Num() == 2 && Screen.Panel().Lines.ContainsByPredicate([](const TPair<FString, FString>& Each) { return Each.Value == TEXT("2 of 3"); }));
		bKeys ? (void)Screen.PressKey(EKeys::O) : Screen.Press(TEXT("unload"));
		TestEqual(TEXT("O brings all down"), Up(), 0);
	}
	Test.Match->Click(1, Bows, Wall[3], Wall[3]->Place(), false);
	Test.Until([&] { return Up() == 2; }, 20.f);
	Test.Player->Select({Wall[3]});
	Screen.LetOut(1);
	TestEqual(TEXT("a click on one brings down that one"), Up(), 1);
	Test.Player->Select({Gate});
	Screen.PressKey(EKeys::Q);
	TestTrue(TEXT("nothing is shown for a gate alone"), Screen.WallPlaces().IsEmpty());
	return true;
}

WAR_TEST(FWarScreenOrdersTest, "Hud.Screen.Orders")
bool FWarScreenOrdersTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarUnit* Enemy = Test.Unit(TEXT("dwarf-infantry"), 2, 2000.f, 0.f);
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 1, War::Neutral, 4000.f, 0.f);
	Test.Player->Select({Hero});
	const FVector There(1000.f, 1000.f, 0.f);
	const auto Doing = [&](EWarOrder Kind, const UWarBody* Target = nullptr) { return Hero->Doing(Kind) && Hero->Now()->Target == Target; };

	Screen.PressKey(EKeys::A);
	TestTrue(TEXT("A and an enemy"), Screen.Click(Enemy, Enemy->Place(), false) && Doing(EWarOrder::Attack, Enemy));
	Screen.Press(TEXT("attack"));
	Screen.Click(Mine, Mine->Place(), false);
	TestTrue(TEXT("a mine of nobody too"), Doing(EWarOrder::Attack, Mine));
	Screen.PressKey(EKeys::A);
	Screen.Click(nullptr, There, false);
	TestTrue(TEXT("A and the ground"), Doing(EWarOrder::AttackMove));
	Screen.PressKey(EKeys::P);
	TestTrue(TEXT("with Shift it waits and P stays"), !Screen.Click(nullptr, There, true) && Hero->Queue().Num() == 2);
	Test.Player->EndMode();
	Screen.PressKey(EKeys::X);
	TestNull(TEXT("X stops"), Hero->Now());
	Screen.PressKey(EKeys::Z);
	TestTrue(TEXT("Z holds"), Doing(EWarOrder::Hold));
	for (const bool bKeys : {true, false})
	{
		bKeys ? (void)Screen.PressKey(EKeys::V) : Screen.Press(TEXT("aggressive"));
		TestTrue(TEXT("V is aggressive"), Hero->Stance == EWarStance::Aggressive);
		bKeys ? (void)Screen.PressKey(EKeys::D) : Screen.Press(TEXT("defensive"));
		TestTrue(TEXT("D is defensive"), Hero->Stance == EWarStance::Defensive);
		bKeys ? (void)Screen.PressKey(EKeys::J) : Screen.Press(TEXT("attitudes"));
		TestTrue(TEXT("J shows them all"), Screen.Dialog() == EWarDialog::Stances && Screen.Cards().Num() == 8);
		const FKey Letter = Screen.Cards().FindByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("Rampant"); })->Key;
		bKeys ? (void)Screen.PressKey(Letter) : Screen.Pick(TEXT("Rampant"));
		TestTrue(TEXT("a card sets it and closes"), Hero->Stance == EWarStance::Rampant && Screen.Dialog() == EWarDialog::None);
	}
	UWarUnit* Lord = Test.Unit(TEXT("runelord"), 1, -3000.f, 0.f);
	Test.Run(22.f);
	Screen.Order(EWarOrder::Move, nullptr, FVector(9000.f, 0.f, 0.f), false);
	for (const bool bKeys : {true, false})
	{
		Test.Player->Select({Hero, Lord});
		Lord->Stop();
		bKeys ? (void)Screen.PressKey(EKeys::S) : Screen.Press(TEXT("spells"));
		TestTrue(TEXT("S opens the spells"), Screen.Dialog() == EWarDialog::Spells);
		bKeys ? (void)Screen.PressKey(EKeys::D) : Screen.Pick(TEXT("doomstones"));
		TestTrue(TEXT("the caster casts, the others go on"), Lord->Doing(EWarOrder::Cast) && Lord->Now()->What == TEXT("doomstones") && !Hero->Doing(EWarOrder::Cast) && Screen.Dialog() == EWarDialog::None);
	}
	Test.Player->Select({Hero});
	Mine->GetOwner()->SetActorLocation(FVector(300.f, 0.f, 50.f));
	Screen.PressKey(EKeys::C, true);
	TestTrue(TEXT("Ctrl+C converts"), Doing(EWarOrder::Convert));
	Screen.Order(EWarOrder::Move, nullptr, There, false);
	Screen.PressKey(EKeys::C, true, true);
	Screen.PressKey(EKeys::Z, false, true);
	TestTrue(TEXT("with Shift they wait their turn"), Doing(EWarOrder::Move) && Hero->Queue().Num() == 3
		&& Hero->Queue()[1].Kind == EWarOrder::Convert && Hero->Queue()[2].Kind == EWarOrder::Hold);
	Test.Player->Select({Lord});
	Screen.Order(EWarOrder::Move, nullptr, There, false);
	Screen.PressKey(EKeys::S);
	Screen.PressKey(EKeys::D, false, true);
	TestTrue(TEXT("a spell too"), Lord->Doing(EWarOrder::Move) && Lord->Queue().Num() == 2 && Lord->Queue()[1].Kind == EWarOrder::Cast);
	Test.Player->Select({Hero});
	TestFalse(TEXT("a hero does not build"), Screen.PressKey(EKeys::B));
	TestTrue(TEXT("so nothing opens"), Screen.Dialog() == EWarDialog::None);
	return true;
}

/** Every spell of a mage by its key and by a click on its card, and what comes of it (T662). */
WAR_TEST(FWarScreenMagesTest, "Hud.Screen.Mages")
bool FWarScreenMagesTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		const auto Casts = [&](FName Type, FName Spell, TFunctionRef<void(FScreenWorld&, UWarCombat&)> Before, TFunctionRef<bool(FScreenWorld&, UWarCombat&)> Works)
		{
			FScreenWorld Test;
			AWarScreen& Screen = *Test.Screen;
			UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
			UWarUnit* Mage = Test.Unit(Type, 1, 0.f, 0.f);
			Mage->Stance = EWarStance::StandGround;
			Combat.GiveMana(*Mage, 100.f);
			Before(Test, Combat);
			Test.Player->Select({Mage});
			const float Full = Combat.Mana(*Mage);
			const FString Name = Spell.ToString() + (bKeys ? TEXT(" by key") : TEXT(" by click"));
			bKeys ? (void)Screen.PressKey(EKeys::S) : Screen.Press(TEXT("spells"));
			const FWarButton* Card = Screen.Cards().FindByPredicate([&](const FWarButton& Each) { return Each.Id == Spell; });
			if (!TestTrue(Name + TEXT(": S opens all of his"), Screen.Dialog() == EWarDialog::Spells && Screen.Cards().Num() == (Type == TEXT("goblin-shaman") ? 3 : Type == TEXT("harpy") ? 1 : 2) && Card))
			{
				return;
			}
			const FKey Letter = Card->Key;
			bKeys ? (void)Screen.PressKey(Letter) : Screen.Pick(Spell);
			TestTrue(Name + TEXT(": he is told"), Mage->Doing(EWarOrder::Cast) && Mage->Now()->What == Spell && Screen.Dialog() == EWarDialog::None);
			Test.Run(1.5f);
			TestTrue(Name + TEXT(": he has paid"), Combat.Mana(*Mage) < Full - 15.f);
			TestTrue(Name + TEXT(": it works"), Works(Test, Combat));
		};
		UWarUnit* Other = nullptr;
		const auto Somebody = [&Other](FName Type, int32 Side, float Lacks = 0.f)
		{
			return [=, &Other](FScreenWorld& Test, UWarCombat& Combat)
			{
				Other = Test.Unit(Type, Side, 700.f, 0.f);
				Other->Stance = EWarStance::StandGround;
				Other->Hits = Other->MaxHits = 1000.f;
				Other->Hits -= Lacks;
				Combat.GiveMana(*Other, 40.f);
			};
		};
		Casts(TEXT("white-mage"), TEXT("heal-group"), Somebody(TEXT("pikeman"), 1, 300.f), [&](FScreenWorld&, UWarCombat&) { return Other->Hits >= 800.f; });
		Casts(TEXT("red-mage"), TEXT("ring-of-fire"), Somebody(TEXT("pikeman"), 2), [&](FScreenWorld&, UWarCombat&) { return Other->Hits <= 1000.f - 90.f; });
		Casts(TEXT("red-mage"), TEXT("resist-fire"), Somebody(TEXT("pikeman"), 1), [&](FScreenWorld&, UWarCombat& Combat) { return Combat.Fireproof(*Other); });
		Casts(TEXT("black-mage"), TEXT("hand-of-ice"), Somebody(TEXT("pikeman"), 2), [&](FScreenWorld&, UWarCombat&) { return Other->Hits < 1000.f; });
		Casts(TEXT("black-mage"), TEXT("drain-mana"), Somebody(TEXT("runelord"), 2), [&](FScreenWorld&, UWarCombat& Combat) { return Combat.Mana(*Other) < 15.f; });
		Casts(TEXT("goblin-shaman"), TEXT("lightning"), Somebody(TEXT("pikeman"), 2), [&](FScreenWorld&, UWarCombat&) { return Other->Hits < 1000.f; });
		Casts(TEXT("goblin-shaman"), TEXT("berserker"), Somebody(TEXT("orc"), 1), [&](FScreenWorld&, UWarCombat& Combat) { return Combat.Berserk(*Other); });
		Casts(TEXT("goblin-shaman"), TEXT("light-darkness"), Somebody(TEXT("orc"), 1), [&](FScreenWorld& Test, UWarCombat&) { return Test.World->GetSubsystem<UWarWeather>()->IsNight(); });
		Casts(TEXT("harpy"), TEXT("drain-mana"), Somebody(TEXT("runelord"), 2), [&](FScreenWorld&, UWarCombat& Combat) { return Combat.Mana(*Other) < 15.f; });
		Casts(TEXT("white-mage"), TEXT("cure"), [&](FScreenWorld& Test, UWarCombat& Combat)
		{
			Other = Test.Unit(TEXT("dwarf-infantry"), 1, -900.f, 0.f);
			Other->Hits = Other->MaxHits = 100000.f;
			UWarUnit* Beast = Test.Unit(TEXT("daemon"), 2, -2300.f, 0.f);
			Beast->Hits = Beast->MaxHits = 100000.f;
			Other->Stance = Beast->Stance = EWarStance::StandGround;
			Test.Until([&] { return !Combat.Dread(*Other).IsNone(); }, 200.f);
		}, [&](FScreenWorld&, UWarCombat& Combat) { return Combat.Dread(*Other).IsNone(); });
	}
	return true;
}

/** Every spell of a hero that works, by its key and by a click on its card: he casts it and pays for it (T730). */
WAR_TEST(FWarScreenHeroMagicTest, "Hud.Screen.HeroMagic")
bool FWarScreenHeroMagicTest::RunTest(const FString&)
{
	const struct { const TCHAR* Class; const TCHAR* Sphere; } Schools[] = {{TEXT("healer"), TEXT("healing")}, {TEXT("necromancer"), TEXT("necromancy")}, {TEXT("pyromancer"), TEXT("pyromancy")}, {TEXT("druid"), TEXT("nature")},
		{TEXT("alchemist"), TEXT("alchemy")}, {TEXT("summoner"), TEXT("summoning")}, {TEXT("illusionist"), TEXT("illusion")}, {TEXT("runemaster"), TEXT("rune")}, {TEXT("ice-mage"), TEXT("ice")}, {TEXT("shaman"), TEXT("chaos")}};
	TSet<FName> Seen;
	const auto Learned = [](FName Class, TFunctionRef<bool(const FWarSpell&)> May)
	{
		FWarHero Made;
		Made.Level = 4;
		Made.Class = Class;
		Made.Extra[int32(EWarSkill::Magery)] = 60;
		for (int32& Each : Made.Magic.Bought) { Each = 60; }
		for (const FWarSpell& Each : WarMagic::Spells()) { if (May(Each)) { Made.Magic.Spells.Add(Each.Id); } }
		return Made;
	};
	const auto Cast = [&](const FWarHero& Who, FName Spell, bool bKeys)
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
		Test.Match->Side(1)->ArmyLimit = 100;
		UWarUnit* Hero = Test.Match->SpawnUnit(TEXT("human-hero"), 1, FVector::ZeroVector, 0.f, &Who);
		Hero->Stance = EWarStance::StandGround;
		Combat.GiveMana(*Hero, 1000.f);
		Test.Player->Select({Hero});
		const float Full = Combat.Mana(*Hero);
		const FString Name = Spell.ToString() + (bKeys ? TEXT(" by key") : TEXT(" by click"));
		bKeys ? (void)Screen.PressKey(EKeys::S) : Screen.Press(TEXT("spells"));
		const auto Card = [&] { return Screen.Cards().FindByPredicate([&](const FWarButton& Each) { return Each.Id == Spell; }); };
		for (int32 Page = 0; Page < 8 && !Card(); ++Page)
		{
			const FWarButton* More = Screen.Cards().FindByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("more-spells"); });
			if (!More) { break; }
			const FKey Key = More->Key;
			bKeys ? (void)Screen.PressKey(Key) : Screen.Pick(TEXT("more-spells"));
		}
		const FWarSpell& Of = *WarMagic::Find(Spell);
		if (!TestTrue(Name + TEXT(": its card, its price and no more than 16 on a page"), Screen.Dialog() == EWarDialog::Spells && Card() && Card()->Why.IsEmpty() && Card()->OtherPrice == FString::Printf(TEXT("%d mana"), Of.Mana)
			&& Card()->Text.Contains(TEXT("in 100")) && !Card()->Text.Contains(TEXT("{")) && Screen.Cards().Num() <= 16))
		{
			return;
		}
		const FKey Letter = Card()->Key;
		bKeys ? (void)Screen.PressKey(Letter) : Screen.Pick(Spell);
		TestTrue(Name + TEXT(": he is told"), Hero->Doing(EWarOrder::Cast) && Hero->Now()->What == Spell && Screen.Dialog() == EWarDialog::None);
		Test.Run(0.1f);
		TestTrue(Name + TEXT(": he has paid just that"), FMath::IsNearlyEqual(Full - Combat.Mana(*Hero), float(Of.Mana), 0.2f));
		Seen.Add(Spell);
	};
	for (const auto& School : Schools)
	{
		const FWarHero Who = Learned(School.Class, [&](const FWarSpell& Each) { return WarMagic::SphereName(Each.Sphere) == School.Sphere; });
		for (const FWarSpell& Each : WarMagic::Spells())
		{
			if (Each.Works() && (WarMagic::SphereName(Each.Sphere) == School.Sphere || (Each.Sphere == 0 && School.Sphere == FString(TEXT("healing")))))
			{
				for (const bool bKeys : {true, false}) { Cast(Who, Each.Id, bKeys); }
			}
		}
	}
	int32 Work = 0;
	for (const FWarSpell& Each : WarMagic::Spells()) { Work += Each.Works(); }
	TestEqual(TEXT("all that work were cast"), Seen.Num(), Work);
	// One who knows all: page after page.
	const FWarHero All = Learned(TEXT("archmage"), [](const FWarSpell&) { return true; });
	for (const FName Spell : {TEXT("shield"), TEXT("doomstones"), TEXT("chaos-plague")}) { for (const bool bKeys : {true, false}) { Cast(All, Spell, bKeys); } }

	// Without the mana nothing happens, and the card says why.
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		FWarHero Poor;
		Poor.Level = 4;
		Poor.Class = TEXT("runemaster");
		UWarUnit* Hero = Test.Match->SpawnUnit(TEXT("dwarf-hero"), 1, FVector::ZeroVector, 0.f, &Poor);
		Test.Player->Select({Hero});
		bKeys ? (void)Screen.PressKey(EKeys::S) : Screen.Press(TEXT("spells"));
		const FWarButton* Card = Screen.Cards().FindByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("stoneskin"); });
		if (!TestTrue(TEXT("the card says what he lacks"), Card && Card->Why == TEXT("Needs 8 mana more"))) { continue; }
		const FKey Letter = Card->Key;
		bKeys ? (void)Screen.PressKey(Letter) : Screen.Pick(TEXT("stoneskin"));
		TestFalse(TEXT("and he does not cast"), Hero->Doing(EWarOrder::Cast));
	}
	return true;
}

WAR_TEST(FWarScreenSelectTest, "Hud.Screen.Select")
bool FWarScreenSelectTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarUnit* A = Test.Unit(TEXT("dwarf-infantry"), 1, 4000.f, 0.f);
	UWarUnit* B = Test.Unit(TEXT("dwarf-infantry"), 1, 4000.f, 400.f);
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, -4000.f, 0.f);
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, -4000.f);

	Test.Player->Select({A, B});
	Screen.PressKey(EKeys::One, true);
	Test.Player->Select({});
	Screen.PressKey(EKeys::One);
	TestEqual(TEXT("a group comes back"), Test.Player->Selection().Num(), 2);
	TestTrue(TEXT("the view stays"), FVector::Dist2D(Test.Eye->GetActorLocation(), FVector::ZeroVector) < 1.f);
	Screen.PressKey(EKeys::One);
	TestTrue(TEXT("twice: it goes there"), FVector::Dist2D(Test.Eye->GetActorLocation(), FVector(4000.f, 200.f, 0.f)) < 5.f);

	// By a click on the free number too, which then goes on to the next.
	TestTrue(TEXT("the group is seen, and is what is selected"), Screen.Group(1).Count == 2 && Screen.Group(1).bChosen && Screen.FreeSlot() == 2);
	Test.Player->Select({Smith});
	Screen.SaveGroup(Screen.FreeSlot(), false);
	TestTrue(TEXT("saved in the second"), Screen.Group(2).Count == 1 && Screen.Group(2).Type == TEXT("dwarven-smith") && Screen.FreeSlot() == 3 && !Screen.Group(1).bChosen);

	Test.Player->Select({A, B, Smith});
	Screen.NarrowTo(TEXT("dwarf-infantry"), false);
	TestEqual(TEXT("a click on a type keeps it"), Test.Player->Selection().Num(), 2);
	Test.Player->Select({A, B, Smith});
	Screen.NarrowTo(TEXT("dwarf-infantry"), true);
	TestTrue(TEXT("Shift drops it"), Test.Player->Selection().Num() == 1 && Test.Player->Selection()[0] == Smith);

	Test.Player->Select({});
	Screen.PressKey(EKeys::Period);
	TestTrue(TEXT(". finds an idle builder"), Test.Player->Selection()[0] == Smith && FVector::Dist2D(Test.Eye->GetActorLocation(), Smith->Place()) < 5.f);
	Screen.PressKey(EKeys::H);
	TestTrue(TEXT("H finds the hero"), Test.Player->Selection()[0] == Hero);
	UWarBuilding* Armory = Test.Building(TEXT("armory"), 1, 0.f, 4000.f);
	Screen.PressKey(EKeys::Tab);
	TestTrue(TEXT("Tab finds a building that makes something"), Test.Player->Selection()[0] == Armory);

	Test.Player->Select({A});
	const FVector There(-5000.f, 3000.f, 0.f);
	Screen.MapClick(Screen.MapView().ToMap(There), false, false);
	TestTrue(TEXT("a click on the map looks there"), FVector::Dist2D(Test.Eye->GetActorLocation(), There) < 5.f);
	Screen.MapClick(Screen.MapView().ToMap(FVector::ZeroVector), true, false);
	TestTrue(TEXT("a right click sends there"), A->Doing(EWarOrder::Move) && FVector::Dist2D(A->Now()->Place, FVector::ZeroVector) < 5.f);
	Screen.PressKey(EKeys::A);
	Screen.MapClick(Screen.MapView().ToMap(There), false, false);
	TestTrue(TEXT("a target can be on the map"), A->Doing(EWarOrder::AttackMove) && !Test.Player->HasMode());
	Test.Player->Select({Armory});
	Screen.MapClick(Screen.MapView().ToMap(There), true, false);
	TestTrue(TEXT("so can a rally point"), Test.Last(TEXT("rally"), NAME_None));
	return true;
}

WAR_TEST(FWarScreenMenuTest, "Hud.Screen.Menu")
bool FWarScreenMenuTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 2500.f, 0.f);
	Test.Player->Select({Smith});
	Screen.PressKey(EKeys::B);
	Screen.PressKey(EKeys::Escape);
	TestTrue(TEXT("Esc closes the cards first"), Screen.Dialog() == EWarDialog::None && !Screen.IsMenuOpen());
	Screen.PressKey(EKeys::A);
	Screen.PressKey(EKeys::Escape);
	TestTrue(TEXT("then ends a choice"), !Test.Player->HasMode() && !Screen.IsMenuOpen());
	Screen.PressKey(EKeys::Escape);
	TestTrue(TEXT("then opens the menu"), Screen.IsMenuOpen());
	TestFalse(TEXT("under it the letters rest"), Screen.PressKey(EKeys::B));
	Screen.PressKey(EKeys::Escape);
	TestFalse(TEXT("and closes it"), Screen.IsMenuOpen());

	TestTrue(TEXT("five speeds, normal at first"), Screen.Speeds().Num() == 5 && Screen.Speeds()[Screen.Speed()].Factor == 1.f);
	Screen.SetSpeed(4);
	TestEqual(TEXT("very fast is twice"), Test.World->GetWorldSettings()->TimeDilation, 2.f);

	const int32 Blood = UWarEffects::Blood();
	UWarEffects::SetBlood(1);
	TestEqual(TEXT("some blood"), Screen.BloodName(), FString(TEXT("some")));
	Screen.NextBlood();
	TestEqual(TEXT("then much"), Screen.BloodName(), FString(TEXT("much")));
	Screen.NextBlood();
	TestEqual(TEXT("then none"), Screen.BloodName(), FString(TEXT("none")));
	int32 Kept = -1;
	GConfig->GetInt(TEXT("Warlords"), TEXT("Blood"), Kept, GGameUserSettingsIni);
	TestEqual(TEXT("which the next match remembers"), Kept, 0);
	UWarEffects::SetBlood(Blood);

	Test.Run(1.f);
	Smith->Hurt(5.f, nullptr);
	Test.Run(1.f);
	TestTrue(TEXT("an attack is told"), Screen.Messages().Shown() && Screen.Messages().Shown()->bAlarm);
	Test.Eye->GoTo(FVector::ZeroVector);
	Screen.PressKey(EKeys::SpaceBar);
	TestTrue(TEXT("Space goes there"), FVector::Dist2D(Test.Eye->GetActorLocation(), Smith->Place()) < 5.f);

	TestTrue(TEXT("nobody has won"), Screen.End() == WarHud::EEnd::None);
	Test.Match->Side(1)->bLost = true;
	Test.Run(1.f);
	TestTrue(TEXT("a defeat is seen"), Screen.End() == WarHud::EEnd::Defeat);
	TestFalse(TEXT("and the keys of the match rest"), Screen.PressKey(EKeys::B));
	return true;
}

WAR_TEST(FWarScreenHeroTest, "Hud.Screen.Hero")
bool FWarScreenHeroTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		const auto Pick = [&](const FKey& Key, FName Id) { bKeys ? (void)Screen.PressKey(Key) : Screen.Raise(Id); };
		const auto Names = [&] { return FString::JoinBy(Screen.Growth().Buttons, TEXT(" "), [](const FWarButton& Each) { return Each.Id.ToString(); }); };
		Heroes.Open(1, TEXT("dwarf-hero"), FString());
		Heroes.Learn(75);
		UWarUnit* Hero = Test.Match->SpawnUnit(TEXT("dwarf-hero"), 1, FVector::ZeroVector, 0.f, Heroes.Own());
		UWarBody* Chosen[] = {Hero};
		TestTrue(TEXT("his panel shows his level"), WarHud::Panel(*Test.Match, 1, Chosen).Lines.ContainsByPredicate([](const auto& Each) { return Each.Value == TEXT("4 (75 / 80)"); }));
		Test.Run(1.f);
		TestTrue(TEXT("nothing before the end"), Screen.Growth().Lines.IsEmpty());
		Screen.Raise(TEXT("warrior"));
		TestTrue(TEXT("nor a choice"), Heroes.Own()->Profession.IsNone());

		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		TestTrue(TEXT("5 experience, 4 and 1 for Training: level 5"), Screen.Growth().Lines[0] == TEXT("Your hero earned 5 experience") && Screen.Growth().Lines[1] == TEXT("Level 5 (80 / 120), up from 4"));
		TestEqual(TEXT("three professions"), Names(), TEXT("warrior rogue priest"));
		TestEqual(TEXT("with what they give"), Screen.Growth().Buttons[0].Text, TEXT("+1 Strength"));
		Pick(EKeys::One, TEXT("warrior"));
		TestEqual(TEXT("then the class"), Names(), TEXT("fighter"));
		TestEqual(TEXT("with its armor"), Screen.Growth().Buttons[0].Text, TEXT("+1 Dexterity, armor 3/3/3/2/0"));
		Pick(EKeys::One, TEXT("fighter"));
		TestEqual(TEXT("then the attributes"), Names(), TEXT("str dex int cha"));
		TestTrue(TEXT("for 11 points"), Screen.Growth().Lines[2] == TEXT("Ability points: 11") && Screen.Growth().Buttons[0].Name == TEXT("Strength 7") && Screen.Growth().Buttons[0].Text == TEXT("+1 for 5 points"));
		Pick(EKeys::One, TEXT("str"));
		Pick(EKeys::Four, TEXT("cha"));
		TestTrue(TEXT("bought twice, 1 left"), Heroes.Own()->Bought[0] == 1 && Heroes.Own()->Bought[3] == 1 && Heroes.Own()->Points == 1);
		TestFalse(TEXT("too little for another"), Screen.Growth().Buttons[0].Why.IsEmpty());
		Pick(EKeys::One, TEXT("str"));
		TestEqual(TEXT("so nothing happens"), Heroes.Own()->Points, 1);
	}
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		const auto Pick = [&](const FKey& Key, FName Id) { bKeys ? (void)Screen.PressKey(Key) : Screen.Raise(Id); };
		Test.Match->Side(1)->Race = TEXT("humans");
		Heroes.Open(1, TEXT("human-hero"), FString());
		Heroes.Learn(75);
		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		Pick(EKeys::Four, TEXT("wizard"));
		TestEqual(TEXT("a Human Wizard has seven classes, each with its button"), Screen.Growth().Buttons.Num(), 7);
		Pick(EKeys::Seven, TEXT("ice-mage"));
		TestEqual(TEXT("the last of them"), Heroes.Own()->Class, FName(TEXT("ice-mage")));
	}
	return true;
}

/** The page of his magic on the end screen: skill in his spheres and every spell, by key and by button (T730). */
WAR_TEST(FWarScreenLessonsTest, "Hud.Screen.HeroLessons")
bool FWarScreenLessonsTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		const auto Pick = [&](const FKey& Key, FName Id) { bKeys ? (void)Screen.PressKey(Key) : Screen.Raise(Id); };
		Heroes.Open(1, TEXT("dwarf-hero"), FString());
		Heroes.Learn(75);
		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		Screen.Raise(TEXT("priest"));
		Screen.Raise(TEXT("runemaster"));
		const WarHud::FGrowth& Shown = Screen.Growth();
		const int32 Points = Heroes.Own()->Points;
		if (!TestTrue(TEXT("a button for his magic"), Shown.Buttons.Num() == 5 && Shown.Buttons[4].Id == TEXT("magic") && Shown.Buttons[4].Key == EKeys::Five && Points >= 9))
		{
			return false;
		}
		Pick(EKeys::Five, TEXT("magic"));
		if (!TestTrue(TEXT("one sphere, and six spells on a page"), Shown.Abilities.IsEmpty() && Shown.Skills.Num() == 1 && Shown.Spells.Num() == 6 && Shown.Buttons.Num() == 2))
		{
			return false;
		}
		TestTrue(TEXT("the sphere with its skill and price"), Shown.Skills[0].Name == TEXT("Rune 10") && Shown.Skills[0].Text == TEXT("+1 for 1 point") && Shown.Skills[0].Key == EKeys::Q);
		TestTrue(TEXT("a spell with its price, its mana and what it does"), Shown.Spells[0].Name == TEXT("Gem of Wisdom") && Shown.Spells[0].Key == EKeys::A && Shown.Spells[0].Text.StartsWith(TEXT("Rune, 4 mana, for 1 point\n")) && Shown.Spells[0].Text.Contains(TEXT("20")));
		TestEqual(TEXT("Resist Magic comes later"), Shown.Spells[3].Why, FString(TEXT("After Gem of Wisdom")));
		Pick(EKeys::F, TEXT("lesson-resist-magic"));
		TestEqual(TEXT("so it is not sold"), Heroes.Own()->Points, Points);
		Pick(EKeys::A, TEXT("lesson-gem-of-wisdom"));
		TestTrue(TEXT("Gem of Wisdom for 1"), Heroes.Own()->Points == Points - 1 && Heroes.Own()->Magic.Spells == TArray<FName>({TEXT("gem-of-wisdom")}));
		TestTrue(TEXT("it leaves the page and opens the other"), Shown.Spells[0].Name == TEXT("Dig") && Shown.Spells[2].Name == TEXT("Resist Magic") && Shown.Spells[2].Why.IsEmpty());
		Pick(EKeys::Q, TEXT("lesson-rune"));
		Pick(EKeys::Q, TEXT("lesson-rune"));
		TestTrue(TEXT("two points of Rune for 1 and 2"), Heroes.Own()->Points == Points - 4 && Shown.Skills[0].Name == TEXT("Rune 12") && Shown.Skills[0].Text == TEXT("+1 for 3 points"));
		Pick(EKeys::One, TEXT("magic"));
		TestTrue(TEXT("and back to the attributes"), Shown.Abilities.Num() == 7 && Shown.Spells.IsEmpty() && Shown.Buttons[0].Id == TEXT("str"));
	}

	// An Archmage learns every spell that works, over all the pages; each fits its button.
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Test.Match->Side(1)->Race = TEXT("humans");
		Heroes.Open(1, TEXT("human-hero"), FString());
		Heroes.Learn(1000000);
		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		for (const TCHAR* Each : {TEXT("wizard"), TEXT("archmage"), TEXT("magic")}) { Screen.Raise(Each); }
		const WarHud::FGrowth& Shown = Screen.Growth();
		TestEqual(TEXT("ten spheres"), Shown.Skills.Num(), 10);
		for (int32 Turn = 0; Turn < 200 && !Shown.Spells.IsEmpty(); ++Turn)
		{
			const FWarButton* Open = Shown.Spells.FindByPredicate([](const FWarButton& Each) { return Each.Why.IsEmpty(); });
			if (!Open)
			{
				bKeys ? (void)Screen.PressKey(EKeys::Two) : Screen.Raise(TEXT("magic-more"));
				continue;
			}
			const TSharedRef<STextBlock> Block = SNew(STextBlock).Font(FWarScreenArt::Font(14.f)).WrapTextAt(286.f).Text(FText::FromString(Open->Name + TEXT("\n") + Open->Text));
			Block->SlatePrepass(1.f);
			TestTrue(FString::Printf(TEXT("%s fits: %.0f high"), *Open->Name, Block->GetDesiredSize().Y), Block->GetDesiredSize().Y <= 108.f);
			bKeys ? (void)Screen.PressKey(Open->Key) : Screen.Raise(Open->Id);
		}
		int32 Works = 0, Has = 0;
		for (const FWarSpell& Each : WarMagic::Spells()) { Works += Each.Works(); Has += WarMagic::Knows(*Heroes.Own(), Each); }
		TestTrue(FString::Printf(TEXT("all of them: %d of %d"), Has, Works), Has == Works && Works == 70);
	}
	return true;
}

/** Abilities and single skills beside the attributes, by key and by button (T728). */
WAR_TEST(FWarScreenAbilitiesTest, "Hud.Screen.HeroAbilities")
bool FWarScreenAbilitiesTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		const auto Pick = [&](const FKey& Key, FName Id) { bKeys ? (void)Screen.PressKey(Key) : Screen.Raise(Id); };
		Heroes.Open(1, TEXT("dwarf-hero"), FString());
		Heroes.Learn(75);
		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		TestTrue(TEXT("nothing to buy before he has a class"), Screen.Growth().Abilities.IsEmpty() && Screen.Growth().Skills.IsEmpty());
		Pick(EKeys::One, TEXT("warrior"));
		Pick(EKeys::One, TEXT("fighter"));
		const WarHud::FGrowth& Shown = Screen.Growth();
		if (!TestTrue(TEXT("ten skills and seven abilities"), Shown.Skills.Num() == 10 && Shown.Abilities.Num() == 7))
		{
			return false;
		}
		TestTrue(TEXT("a skill with its price"), Shown.Skills[0].Name == TEXT("Combat 14") && Shown.Skills[0].Text == TEXT("+1 for 1 point") && Shown.Skills[0].Key == EKeys::Q);
		TestTrue(TEXT("Magery too"), Shown.Skills[4].Name == TEXT("Magery 10") && Shown.Skills[4].Text == TEXT("+1 for 1 point") && Shown.Skills[4].Why.IsEmpty());
		TestTrue(TEXT("Rune Lore is on sale"), Shown.Abilities[0].Name == TEXT("Rune Lore") && Shown.Abilities[0].Why.IsEmpty() && Shown.Abilities[0].Key == EKeys::A);
		TestEqual(TEXT("no magic without a sphere"), Shown.Buttons.Num(), 4);
		TestTrue(TEXT("one on sale, with what it gives"), Shown.Abilities[1].Name == TEXT("Dwarven Armor") && Shown.Abilities[1].Why.IsEmpty() && Shown.Abilities[1].Text == TEXT("4 points: +1 armor against everything"));
		TestEqual(TEXT("11 points"), Heroes.Own()->Points, 11);
		Pick(EKeys::S, TEXT("ability-dwarven-armor"));
		TestTrue(TEXT("Dwarven Armor for 4"), Heroes.Own()->Points == 7 && Heroes.Own()->Abilities == TArray<FName>({TEXT("dwarven-armor")}));
		TestTrue(TEXT("which he has now"), Shown.Abilities[1].bOn && Shown.Abilities[1].Why == TEXT("He has it"));
		Pick(EKeys::S, TEXT("ability-dwarven-armor"));
		TestEqual(TEXT("not twice"), Heroes.Own()->Points, 7);
		const FKey Keys[] = {EKeys::Q, EKeys::W, EKeys::E, EKeys::R, EKeys::T, EKeys::Y, EKeys::U, EKeys::I, EKeys::O, EKeys::P};
		for (const int32 Index : {0, 9, 0})
		{
			Pick(Keys[Index], FName(FString(TEXT("skill-")) + War::Name(EWarSkill(Index))));
		}
		TestTrue(TEXT("two of Combat for 1 and 2, one of the last skill for 1"), Heroes.Own()->Points == 3 && Heroes.Own()->Extra[0] == 2 && Heroes.Own()->Extra[9] == 1);
		TestTrue(TEXT("the third costs 3"), Shown.Skills[0].Name == TEXT("Combat 16") && Shown.Skills[0].Text == TEXT("+1 for 3 points"));
		Pick(EKeys::G, TEXT("ability-arms-lore"));
		TestEqual(TEXT("nothing without the points"), Heroes.Own()->Points, 3);

		UWarUnit* Hero = Test.Match->SpawnUnit(TEXT("dwarf-hero"), 1, FVector::ZeroVector, 0.f, Heroes.Own());
		TestTrue(TEXT("his sheet tells what he has"), WarHud::Hero(*Test.Match, *Hero).Abilities == TArray<FString>({TEXT("Dwarven Armor")}));
	}

	{
		FScreenWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Test.Match->Side(1)->Race = TEXT("humans");
		Heroes.Open(1, TEXT("human-hero"), FString());
		Heroes.Learn(75);
		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		Test.Screen->Raise(TEXT("warrior"));
		Test.Screen->Raise(TEXT("fighter"));
		const int32 Points = Heroes.Own()->Points;
		const FWarButton& Research = Test.Screen->Growth().Abilities[1];
		TestTrue(TEXT("Research is sold since there are items"), Research.Name == TEXT("Research") && Research.Why.IsEmpty() && Research.Key == EKeys::S);
		Test.Screen->PressKey(EKeys::S);
		TestTrue(TEXT("for 5, with Lesser Item"), Heroes.Own()->Points == Points - 5 && WarMagic::Knows(*Heroes.Own(), *WarMagic::Find(TEXT("lesser-item"))));
	}

	// Every ability of every class of the three races, by its key and by its button.
	struct FRace { const TCHAR* Race; const TCHAR* Type; };
	int32 Sold = 0;
	for (const FRace& Each : {FRace{TEXT("dwarves"), TEXT("dwarf-hero")}, FRace{TEXT("humans"), TEXT("human-hero")}, FRace{TEXT("orcs"), TEXT("orc-hero")}})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Test.Match->Side(1)->Race = Each.Race;
		Heroes.Open(1, Each.Type, FString());
		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		FWarHero Any;
		Any.Level = 3;
		for (const FName Profession : Any.Choices(Each.Race))
		{
			FWarHero Called = Any;
			Called.Choose(Each.Race, Profession);
			for (const FName Class : Called.Choices(Each.Race))
			{
				for (const bool bKeys : {true, false})
				{
					Heroes.Forget();
					Heroes.Learn(1000000);
					Screen.Raise(Profession);
					Screen.Raise(Class);
					for (int32 Index = 0; Index < Screen.Growth().Abilities.Num(); ++Index)
					{
						const FWarButton Button = Screen.Growth().Abilities[Index]; // as it is now: a Mastery opens the next one
						bKeys ? (void)Screen.PressKey(Button.Key) : Screen.Raise(Button.Id);
						const FName Ability(*Button.Id.ToString().RightChop(8));
						TestEqual(FString::Printf(TEXT("%s, %s: %s"), Each.Race, *Class.ToString(), *Button.Name), Heroes.Own()->Abilities.Contains(Ability), Button.Why.IsEmpty());
						Sold += Button.Why.IsEmpty();
					}
				}
			}
		}
	}
	TestTrue(FString::Printf(TEXT("all were bought: %d"), Sold), Sold > 2 * 40);
	return true;
}

WAR_TEST(FWarScreenSheetTest, "Hud.Screen.HeroSheet")
bool FWarScreenSheetTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		const auto Turn = [&] { bKeys ? (void)Screen.PressKey(EKeys::I) : Screen.OpenSheet(!Screen.IsSheetOpen()); };
		Turn();
		TestFalse(TEXT("without a hero there is no sheet"), Screen.IsSheetOpen());
		UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
		UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 500.f, 0.f);
		Turn();
		TestTrue(TEXT("it opens, whatever is selected, and the match goes on"), Screen.IsSheetOpen() && !Test.World->IsPaused());
		Test.Player->Select({Hero});
		TestTrue(TEXT("orders work beside it"), Screen.PressKey(EKeys::Z) && Hero->Doing(EWarOrder::Hold) && Screen.IsSheetOpen());
		Turn();
		TestFalse(TEXT("the same again closes it"), Screen.IsSheetOpen());
		Turn();
		Screen.PressKey(EKeys::Escape);
		TestTrue(TEXT("so does Esc, before the menu"), !Screen.IsSheetOpen() && !Screen.IsMenuOpen());
		Test.Player->Select({Smith});
		Turn();
		Screen.Press(TEXT("build"));
		TestTrue(TEXT("a page takes its place"), !Screen.IsSheetOpen() && Screen.Dialog() == EWarDialog::Buildings);
		Turn();
		TestTrue(TEXT("and it that of the page"), Screen.IsSheetOpen() && Screen.Dialog() == EWarDialog::None);
		Hero->Hurt(100000.f, nullptr);
		Screen.Refresh();
		TestTrue(TEXT("he can be read after his fall"), Screen.IsSheetOpen() && Screen.HeroPanel().bFallen && Screen.HeroPanel().Hits == 0.f && Screen.HeroPanel().Name == TEXT("Dwarf Hero"));
	}
	FScreenWorld Test;
	Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
	Test.Building(TEXT("foundry"), 1, 9000.f, 0.f); // the Infantry needs it
	Test.Player->Select({Test.Building(TEXT("armory"), 1, 6000.f, 0.f)});
	Test.Screen->PressKey(EKeys::K);
	Test.Screen->PressKey(EKeys::I);
	TestTrue(TEXT("in the Armory I is the Infantry"), Test.Last(TEXT("train"), TEXT("dwarf-infantry")) && !Test.Screen->IsSheetOpen());
	return true;
}

WAR_TEST(FWarScreenItemsTest, "Hud.Screen.Items")
bool FWarScreenItemsTest::RunTest(const FString&)
{
	const auto Plain = [](const TCHAR* Kind)
	{
		FWarItem Made;
		Made.Kind = Kind;
		Made.Name = FString(TEXT("Plain ")) + Kind;
		Made.Powers[0] = TEXT("combat");
		Made.Values[0] = 2;
		return Made;
	};
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarItems& Items = *Test.World->GetSubsystem<UWarItems>();
		const auto Turn = [&] { bKeys ? (void)Screen.PressKey(EKeys::O) : Screen.OpenItems(!Screen.IsItemsOpen()); };
		const auto Card = [&](FName Id) { const FWarButton* Found = Screen.Cards().FindByPredicate([&](const FWarButton& Each) { return Each.Id == Id; }); return Found ? *Found : FWarButton(); };
		const auto Pick = [&](FName Id, bool bCtrl = false) { const FKey Key = Card(Id).Key; bKeys ? (void)Screen.PressKey(Key, bCtrl) : Screen.Pick(Id, bCtrl); };
		Turn();
		TestFalse(TEXT("without a hero there are no items"), Screen.IsItemsOpen());
		TWeakObjectPtr<UWarUnit> Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
		UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 500.f, 0.f);
		const auto At = [&](int32 Place) { return Hero->Learned().Items.At(Place).Kind; };
		Test.Player->Select({Smith});
		Turn();
		TestTrue(TEXT("the page opens, whoever is selected"), Screen.IsItemsOpen() && Screen.Cards().Num() == 11 && !Test.World->IsPaused());
		TestTrue(TEXT("its tab stands alone"), Screen.Tabs().Num() == 1 && Screen.Tabs()[0].Name == TEXT("Items") && Screen.Tabs()[0].Key == TEXT("O"));
		TestTrue(TEXT("an empty place says whose it is"), Card(TEXT("place-2")).Name == TEXT("Weapon") && Card(TEXT("place-2")).Why == TEXT("Empty") && Card(TEXT("place-10")).Name == TEXT("Backpack"));
		const FKey Weapon = Card(TEXT("place-2")).Key;
		TSet<FKey> Keys;
		for (const FWarButton& Each : Screen.Cards()) { Keys.Add(Each.Key); }
		TestTrue(TEXT("each card has its own key, and none that of the page or of Convert"), Keys.Num() == 11 && !Keys.Contains(EKeys::O) && !Keys.Contains(EKeys::C));
		Pick(TEXT("place-2"));
		TestTrue(TEXT("nothing comes of it"), Screen.IsItemsOpen() && Screen.Status() == TEXT("Empty"));
		Turn();
		TestFalse(TEXT("the same again closes it"), Screen.IsItemsOpen());
		Turn();
		Screen.PressKey(EKeys::Escape);
		TestTrue(TEXT("so does Esc"), !Screen.IsItemsOpen() && !Screen.IsMenuOpen());

		Items.Lay(Hero->Place(), {Plain(TEXT("sword")), Plain(TEXT("staff")), Plain(TEXT("ring"))});
		const int32 Heard = Screen.Messages().Num();
		Test.Run(0.5f);
		Screen.Refresh();
		TestTrue(TEXT("with others in hand a chest is only news"), !Screen.IsItemsOpen() && Screen.Messages().Num() == Heard + 1);
		UWarBuilding* Tower = Test.Building(TEXT("tower"), 1, 1500.f, 0.f);
		Test.Player->Select({Tower});
		Screen.OpenItems(true);
		Screen.PressKey(EKeys::O);
		TestFalse(TEXT("O closes the page, whatever O is for the tower"), Screen.IsItemsOpen());
		Test.Player->Select({Smith});
		Screen.OpenItems(true);
		TestTrue(TEXT("the page shows the chest"), Screen.IsItemsOpen() && Screen.Cards().Num() == 14);
		TestTrue(TEXT("with what lies there"), Card(TEXT("chest-0")).Name == TEXT("Plain sword") && Card(TEXT("chest-0")).OtherPrice == TEXT("In the chest") && Card(TEXT("chest-0")).Text.Contains(TEXT("Combat +2")));
		Pick(TEXT("chest-0"));
		TestTrue(TEXT("taken and worn"), At(2) == TEXT("sword") && Screen.Cards().Num() == 13 && Card(TEXT("place-2")).Name == TEXT("Plain sword") && Card(TEXT("place-2")).OtherPrice == TEXT("Weapon"));
		TestTrue(TEXT("the place keeps its key with something in it"), Card(TEXT("place-2")).Name != TEXT("Weapon") && Card(TEXT("place-2")).Key == Weapon);
		TestTrue(TEXT("his sheet shows it"), Screen.HeroPanel().Skills[0].Value.Contains(TEXT("+2")));
		Pick(TEXT("chest-0"));
		TestTrue(TEXT("taken into the backpack"), At(7) == TEXT("staff") && Card(TEXT("place-7")).OtherPrice == TEXT("Backpack"));
		Pick(TEXT("place-7"));
		TestTrue(TEXT("worn for the sword"), At(2) == TEXT("staff") && At(7) == TEXT("sword"));
		Pick(TEXT("place-2"));
		TestTrue(TEXT("taken off"), At(2).IsNone() && At(8) == TEXT("staff"));
		Pick(TEXT("place-8"), true);
		TestTrue(TEXT("dropped into the chest"), At(8).IsNone() && Card(TEXT("chest-1")).Name == TEXT("Plain staff"));
		Pick(TEXT("place-7"), true);
		TestTrue(TEXT("and the other"), At(7).IsNone() && Hero->Learned().Items.IsEmpty() && Screen.Cards().Num() == 14);

		Items.Offer(1, 3, 12);
		TestTrue(TEXT("what a spell offers comes first"), Screen.IsItemsOpen() && Screen.Cards().Num() == 5 && Card(TEXT("refuse")).Name == TEXT("None of them"));
		const FString Second = Card(TEXT("offer-1")).Name;
		Pick(TEXT("offer-1"));
		TestTrue(TEXT("chosen, it lies in the chest"), !Items.Offered(1) && Card(TEXT("chest-3")).Name == Second);
		Screen.CloseDialog();
		Items.Offer(1, 3, 12);
		TestTrue(TEXT("it opens for an offer"), Screen.IsItemsOpen());
		Pick(TEXT("refuse"));
		TestTrue(TEXT("none of them"), !Items.Offered(1) && Screen.Cards().Num() == 15);

		FWarOrder Go;
		Go.Kind = EWarOrder::Move;
		Go.Place = FVector(-4000.f, 0.f, 0.f);
		Screen.CloseDialog();
		Hero->Give(Go);
		Test.Run(4.f);
		Test.Player->Select({Hero.Get()});
		Go.Place = FVector::ZeroVector;
		Hero->Give(Go);
		TestTrue(TEXT("with him in hand it opens by itself when he comes to it"), Test.Until([&] { Screen.Refresh(); return Screen.IsItemsOpen(); }, 20.f) >= 0.f);
		Go.Place = FVector(-4000.f, 0.f, 0.f);
		Hero->Give(Go);
		TestTrue(TEXT("and closes when he goes on"), Test.Until([&] { Screen.Refresh(); return !Screen.IsItemsOpen(); }, 20.f) >= 0.f);

		Test.Player->Select({Smith});
		Screen.Refresh();
		Screen.Press(TEXT("build"));
		const int32 News = Screen.Messages().Num();
		Items.Offer(1, 3, 12);
		TestTrue(TEXT("another page is not taken away; the news tell"), Screen.Dialog() == EWarDialog::Buildings && Screen.Messages().Num() == News + 1);
		Screen.CloseDialog();
		Turn();
		TestTrue(TEXT("and it waits"), Screen.Cards().Num() == 5);
		Hero->Hurt(100000.f, nullptr);
		Screen.Refresh();
		TestFalse(TEXT("his fall closes it"), Screen.IsItemsOpen());
	}
	return true;
}

WAR_TEST(FWarScreenRadiusTest, "Hud.Screen.Radius")
bool FWarScreenRadiusTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		const auto Turn = [&] { bKeys ? (void)Screen.PressKey(EKeys::R) : Screen.ShowRadius(!Screen.IsRadiusOn()); };
		TestTrue(TEXT("it is off at first"), !Screen.IsRadiusOn());
		UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
		UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 500.f, 0.f);
		UWarUnit* Lord = Test.Unit(TEXT("dwarf-lord"), 1, 0.f, 3000.f);
		UWarUnit* Other = Test.Unit(TEXT("dwarf-hero"), 2, 9000.f, 0.f);
		UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 0.f, -9000.f);
		UWarBuilding* Armory = Test.Building(TEXT("armory"), 1, -9000.f, 0.f);
		Test.Player->Select({Smith});
		Turn();
		const UWarEconomy& Rules = *Test.World->GetSubsystem<UWarEconomy>();
		TestTrue(TEXT("shown whatever is selected, as far as he converts"), Screen.IsRadiusOn() && Screen.ShownRadius(*Hero) > 0.f && Screen.ShownRadius(*Hero) == Rules.Reach(*Hero));
		TestTrue(TEXT("a general and the Citadel have theirs"), Screen.ShownRadius(*Lord) > 0.f && Screen.ShownRadius(*Lord) == Rules.Reach(*Lord)
			&& Screen.ShownRadius(*Citadel) > Screen.ShownRadius(*Hero) && Screen.ShownRadius(*Citadel) == Rules.Reach(*Citadel));
		TestTrue(TEXT("nobody else, and no enemy"), Screen.ShownRadius(*Smith) == 0.f && Screen.ShownRadius(*Armory) == 0.f && Screen.ShownRadius(*Other) == 0.f);
		// The ring tells the truth: a mine is taken as soon as its edge is inside.
		UWarMine* Mine = Test.Mine(EWarResource::Gold, 1, War::Neutral, 4000.f, 0.f);
		Mine->GetOwner()->SetActorLocation(FVector(Screen.ShownRadius(*Hero) + Mine->Radius() - 10.f, 0.f, 0.f));
		TestTrue(TEXT("what its edge touches can be taken"), Rules.InReach(*Hero).Contains(Mine));
		Mine->GetOwner()->SetActorLocation(FVector(Screen.ShownRadius(*Hero) + Mine->Radius() + 10.f, 0.f, 0.f));
		TestFalse(TEXT("what lies outside cannot"), Rules.InReach(*Hero).Contains(Mine));
		Turn();
		TestTrue(TEXT("the same again hides them"), !Screen.IsRadiusOn() && Screen.ShownRadius(*Hero) == 0.f && Screen.ShownRadius(*Lord) == 0.f && Screen.ShownRadius(*Citadel) == 0.f);
		Turn();
		Hero->Hurt(100000.f, nullptr);
		Screen.Refresh();
		TestTrue(TEXT("a fallen hero has none, the others keep theirs"), Screen.ShownRadius(*Hero) == 0.f && Screen.ShownRadius(*Lord) > 0.f);
	}
	FScreenWorld Test;
	Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	Test.Player->Select({Test.Unit(TEXT("dwarven-smith"), 1, 500.f, 0.f)});
	Test.Screen->PressKey(EKeys::B);
	Test.Screen->PressKey(EKeys::C);
	Test.Screen->PressKey(EKeys::R);
	TestTrue(TEXT("with a building in hand R turns it"), Test.Screen->Placing().Turns == 1 && !Test.Screen->IsRadiusOn());
	for (int32 Turn = 2; Turn < 8; ++Turn) { Test.Screen->PressKey(EKeys::R); }
	TestEqual(TEXT("by 45 degrees each time"), Test.Screen->Placing().Turns, 7);
	Test.Screen->PressKey(EKeys::R);
	TestEqual(TEXT("eight are all the way round"), Test.Screen->Placing().Turns, 0);
	return true;
}

WAR_TEST(FWarScreenInHandTest, "Hud.Screen.InHand")
bool FWarScreenInHandTest::RunTest(const FString&)
{
	// T569: the building in hand is seen on the grid, by key and by card.
	if (!LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Buildings/M_Placing.M_Placing"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		AddWarning(TEXT("no M_Placing in Content: the building in hand is not tested"));
		return true;
	}
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		Test.Player->Select({Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f)});
		bKeys ? (void)Screen.PressKey(EKeys::B) : Screen.Press(TEXT("build"));
		bKeys ? (void)Screen.PressKey(EKeys::C) : Screen.Pick(TEXT("citadel"));
		TestNull(TEXT("nothing before the mouse is over the land"), Screen.PlacingModel());
		const int32 Bodies = Test.Match->Bodies().Num();
		Screen.Hover(FVector(3000.f, 0.f, 0.f));
		const AActor* Model = Screen.PlacingModel();
		if (!TestNotNull(TEXT("then its model"), Model))
		{
			return false;
		}
		TestTrue(TEXT("where it would stand"), Model->GetActorLocation().Equals(Screen.Placing().At, 0.1) && FVector2D(Model->GetActorLocation()).Equals(FVector2D(3000.0, 0.0), 0.1));
		TestEqual(TEXT("it is no body of the match"), Test.Match->Bodies().Num(), Bodies);
		int32 Solid = 0, Other = 0;
		Model->ForEachComponent<UPrimitiveComponent>(false, [&](const UPrimitiveComponent* Each)
		{
			Solid += Each->GetCollisionEnabled() != ECollisionEnabled::NoCollision;
			for (int32 Slot = 0; Slot < Each->GetNumMaterials(); ++Slot) { Other += Each->GetMaterial(Slot)->GetMaterial()->GetName() != TEXT("M_Placing"); }
		});
		TestTrue(TEXT("see-through, and in nobody's way"), Solid == 0 && Other == 0);
		Screen.PressKey(EKeys::R);
		TestTrue(TEXT("it turns by 45 degrees"), Screen.PlacingModel() == Model && FMath::IsNearlyEqual(Model->GetActorRotation().Yaw, 45.0, 0.01));
		Screen.Hover(FVector(5000.f, 1000.f, 0.f));
		TestTrue(TEXT("and follows the mouse"), Screen.PlacingModel() == Model && FVector2D(Model->GetActorLocation()).Equals(FVector2D(5000.0, 1000.0), 0.1));
		Test.Player->EndMode();
		TestNull(TEXT("put away, it is gone"), Screen.PlacingModel());
	}
	return true;
}

WAR_TEST(FWarScreenFormationTest, "Hud.Screen.Formation")
bool FWarScreenFormationTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		TArray<UWarUnit*> Group;
		for (int32 Index = 0; Index < 9; ++Index)
		{
			Group.Add(Test.Unit(TEXT("dwarf-infantry"), 1, (Index % 3) * 150.f, (Index / 3) * 150.f));
		}
		Test.Player->Select({Group[0]});
		Screen.PressKey(EKeys::F);
		TestTrue(TEXT("one alone has no formation"), Screen.Dialog() == EWarDialog::None);
		if (bKeys)
		{
			// With more to offer than the twelve places the button goes, not its key.
			Test.Match->Side(1)->Known = {TEXT("dwarven-brew")};
			TArray<UWarBody*> Mixed;
			for (const TCHAR* Type : {TEXT("dwarven-smith"), TEXT("dwarf-lord"), TEXT("runelord")}) { Mixed.Add(Test.Unit(Type, 1, 3000.f + 300.f * Mixed.Num(), 0.f)); }
			Test.Player->Select(Mixed);
			Screen.PressKey(EKeys::F);
			TestTrue(TEXT("F for a mixed group that can brew"), Screen.Dialog() == EWarDialog::Formations);
			Screen.CloseDialog();
		}
		const UEnum& Names = *StaticEnum<EWarFormation>();
		for (int32 Index = int32(EWarFormation::TwoFlanks); Index >= 0; --Index) // the block, which they have, last
		{
			const FName Id(Names.GetNameStringByValue(Index));
			Test.Player->Select(TArray<UWarBody*>(Group));
			bKeys ? (void)Screen.PressKey(EKeys::F) : Screen.Press(TEXT("formation"));
			TestTrue(TEXT("F shows them all"), Screen.Dialog() == EWarDialog::Formations && Screen.Cards().Num() == 9);
			const FWarButton* Card = Screen.Cards().FindByPredicate([&](const FWarButton& Each) { return Each.Id == Id; });
			if (!TestNotNull(*Id.ToString(), Card)) { return false; }
			const FKey Letter = Card->Key;
			bKeys ? (void)Screen.PressKey(Letter) : Screen.Pick(Id);
			TestTrue(Id.ToString() + TEXT(" is taken by all and closes the page"), Screen.Dialog() == EWarDialog::None
				&& !Group.ContainsByPredicate([&](const UWarUnit* Each) { return Each->Formation != EWarFormation(Index); }));
			Test.Run(0.3f);
			TestTrue(Id.ToString() + TEXT(": they go to their places"), Group.ContainsByPredicate([](const UWarUnit* Each) { return Each->Doing(EWarOrder::Move); }));
			bKeys ? (void)Screen.PressKey(EKeys::F) : Screen.Press(TEXT("formation"));
			TestTrue(TEXT("the present one is marked"), Screen.Cards().FindByPredicate([&](const FWarButton& Each) { return Each.Id == Id; })->bOn);
			bKeys ? (void)Screen.PressKey(EKeys::F) : Screen.Press(TEXT("formation"));
			TestTrue(TEXT("a second time closes the page and changes nothing"), Screen.Dialog() == EWarDialog::None && Group[0]->Formation == EWarFormation(Index));
			Screen.CloseDialog();
		}
	}
	return true;
}

WAR_TEST(FWarScreenTabsTest, "Hud.Screen.Tabs")
bool FWarScreenTabsTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		const auto Go = [&](const FKey& Key, FName Button) { bKeys ? (void)Screen.PressKey(Key) : Screen.Press(Button); };
		const auto Says = [&] { return FString::JoinBy(Screen.Tabs(), TEXT(" | "), [](const FWarTab& Each) { return (Each.bOpen ? TEXT("*") : TEXT("")) + Each.Name + TEXT(" ") + Each.Key; }); };
		const auto Lit = [&] { return FString::JoinBy(Screen.Buttons().FilterByPredicate([&](const FWarButton& Each) { return Screen.IsLit(Each); }), TEXT(" "), [](const FWarButton& Each) { return Each.Id.ToString(); }); };
		UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
		UWarUnit* Lord = Test.Unit(TEXT("runelord"), 1, 500.f, 0.f);
		Test.Player->Select({Smith, Lord});
		TestTrue(TEXT("no page, no tabs"), Screen.Tabs().IsEmpty());
		Go(EKeys::B, TEXT("build"));
		TestEqual(TEXT("the pages of a builder and a caster"), Says(), FString(TEXT("*Build B | Walls W | Magic S")));
		TestEqual(TEXT("its button is lit"), Lit(), FString(TEXT("build")));
		Go(EKeys::J, TEXT("attitudes"));
		TestEqual(TEXT("J is that of no card, so it opens the attitudes, alone"), Says(), FString(TEXT("*Attitude J")));
		Screen.CloseDialog();
		Go(EKeys::A, TEXT("attack"));
		TestEqual(TEXT("what is being aimed is lit"), Lit(), FString(TEXT("attack")));
		Test.Player->EndMode();
		Test.Player->Select({Smith});
		Go(EKeys::V, TEXT("aggressive"));
		TestEqual(TEXT("so is the present attitude"), Lit(), FString(TEXT("aggressive")));
		UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
		Citadel->Level = 3;
		Test.Player->Select({Citadel});
		Go(EKeys::K, TEXT("produce"));
		TestEqual(TEXT("a building has its own page"), Says(), FString(TEXT("*Citadel, level 3 K")));
		Test.Player->Select({Test.Building(TEXT("trading-post"), 1, 6000.f, 0.f)});
		Go(EKeys::T, TEXT("trade"));
		TestTrue(TEXT("and trade is another"), Says().Contains(TEXT("| *Trade T")));
	}
	return true;
}

WAR_TEST(FWarScreenLevelTest, "Hud.Screen.Level")
bool FWarScreenLevelTest::RunTest(const FString&)
{
	struct FTry { FKey Key; const TCHAR* Level; const TCHAR* Got; };
	for (const bool bKeys : {true, false})
	{
		for (const FTry& Try : {FTry{EKeys::One, TEXT("squire"), TEXT("squire")}, {EKeys::Six, TEXT("emperor"), TEXT("emperor")}, {EKeys::Enter, TEXT("knight"), TEXT("knight")}})
		{
			FScreenWorld Test;
			AWarScreen& Screen = *Test.Screen;
			TestTrue(TEXT("no question by itself"), !Screen.AsksLevel());
			FName Got;
			Test.World->GetSubsystem<UWarLevelChoice>()->Ask(false, [&](FName Level) { Got = Level; });
			TestTrue(TEXT("six levels to choose from"), Screen.AsksLevel() && Screen.Levels().Num() == 6);
			if (Screen.Levels().Num() != 6)
			{
				return false;
			}
			TestEqual(TEXT("with what they mean"), Screen.Levels()[0].Name + TEXT(": ") + Screen.Levels()[0].Text, TEXT("Squire: prices 150%, army +3, its hero at 33% of your level"));
			TestEqual(TEXT("and the strongest"), Screen.Levels()[5].Name + TEXT(": ") + Screen.Levels()[5].Text, TEXT("Emperor: prices 78%, army +18, its hero at your level"));
			TestFalse(TEXT("the keys of the match rest"), Screen.PressKey(EKeys::H));
			TestTrue(TEXT("Esc opens the menu over it"), Screen.PressKey(EKeys::Escape) && Screen.IsMenuOpen());
			TestFalse(TEXT("where no level is chosen"), Screen.PressKey(EKeys::One));
			Screen.PressKey(EKeys::Escape);
			TestTrue(TEXT("and closes it again"), Got.IsNone() && !Screen.IsMenuOpen() && Screen.AsksLevel());
			bKeys ? (void)Screen.PressKey(Try.Key) : Screen.ChooseLevel(Try.Level);
			TestEqual(TEXT("chosen"), Got, FName(Try.Got));
			TestFalse(TEXT("and the question goes"), Screen.AsksLevel());
		}
	}
	return true;
}

WAR_TEST(FWarScreenTakenTest, "Hud.Screen.Taken")
bool FWarScreenTakenTest::RunTest(const FString&)
{
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarMine* Near = Test.Mine(EWarResource::Gold, 1, War::Neutral, 1200.f, 0.f);
	UWarBuilding* Armory = Test.Building(TEXT("armory"), 2, -1200.f, 0.f);
	UWarMine* Far = Test.Mine(EWarResource::Metal, 1, War::Neutral, 30000.f, 0.f);
	UWarMine* Own = Test.Mine(EWarResource::Stone, 1, 1, 0.f, 1200.f);
	Screen.Refresh();
	TestTrue(TEXT("nothing before it begins"), Screen.TakenPart(*Near) < 0.f && Screen.TakenPart(*Armory) < 0.f);
	Hero->Converting = 0.f;
	Screen.Refresh();
	TestTrue(TEXT("as soon as it begins, whatever R says"), !Screen.IsRadiusOn() && Screen.TakenPart(*Near) == 0.f);
	TestTrue(TEXT("all he takes, and only that"), Screen.TakenPart(*Armory) == (Armory->CanBeConverted() ? 0.f : -1.f) && Screen.TakenPart(*Far) < 0.f && Screen.TakenPart(*Own) < 0.f && Screen.TakenPart(*Hero) < 0.f);
	Hero->Converting = 0.4f;
	TestEqual(TEXT("it fills with the work"), Screen.TakenPart(*Near), 0.4f);

	// A rival who takes what is mine; both at one mine show the one who is farther on.
	UWarUnit* Rival = Test.Unit(TEXT("dwarf-hero"), 2, 1200.f, 1200.f);
	Rival->Converting = 0.7f;
	Screen.Refresh();
	TestTrue(TEXT("mine that a rival takes"), Screen.TakenPart(*Own) == 0.7f && Screen.TakenPart(*Near) == 0.7f);
	Rival->Converting = -1.f;
	Hero->Converting = -1.f;
	TestTrue(TEXT("it goes when they stop"), Screen.TakenPart(*Near) < 0.f && Screen.TakenPart(*Own) < 0.f);
	return true;
}

WAR_TEST(FWarScreenConvertingTest, "Hud.Screen.Converting")
bool FWarScreenConvertingTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		const auto Convert = [&] { bKeys ? (void)Screen.PressKey(EKeys::C, true) : Screen.Press(TEXT("convert")); };
		UWarUnit* Lord = Test.Unit(TEXT("dwarf-lord"), 1, 0.f, -9000.f);
		UWarUnit* Soldier = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f);
		UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
		Test.Mine(EWarResource::Gold, 1, War::Neutral, 1200.f, 0.f);
		FWarOrder Walk;
		Walk.Place = FVector(0.f, 9000.f, 0.f);
		Test.Match->Order(1, {Soldier}, Walk, false);

		// The Lord, first of the group, has nothing around him: the hero has.
		Test.Player->Select({Lord, Soldier, Hero});
		TestTrue(TEXT("nothing over his head before"), Screen.ConvertingText(*Hero).IsEmpty());
		Convert();
		TestTrue(TEXT("who has something in reach converts"), Hero->Doing(EWarOrder::Convert));
		TestTrue(TEXT("the others go on"), Soldier->Doing(EWarOrder::Move) && !Lord->Doing(EWarOrder::Convert));
		Test.Run(8.f);
		const float Part = Hero->Converting;
		TestTrue(TEXT("it is on its way"), Part > 0.2f && Part < 0.3f);
		TestEqual(TEXT("and says how far"), Screen.ConvertingText(*Hero), FString::Printf(TEXT("%d%%"), FMath::FloorToInt32(Part * 100.f)));

		Convert();
		Test.Run(0.2f);
		TestTrue(TEXT("asked again, it does not begin anew"), Hero->Converting >= Part);

		Hero->Converting = 0.f;
		TestEqual(TEXT("from the first moment"), Screen.ConvertingText(*Hero), FString(TEXT("0%")));
		Hero->Converting = 0.999f;
		TestEqual(TEXT("100 only when it is done"), Screen.ConvertingText(*Hero), FString(TEXT("99%")));
		Hero->Hurt(1.f, nullptr);
		TestTrue(TEXT("it goes when a blow breaks it off"), Screen.ConvertingText(*Hero).IsEmpty());
		TestTrue(TEXT("nothing over the others"), Screen.ConvertingText(*Lord).IsEmpty() && Screen.ConvertingText(*Soldier).IsEmpty());
	}
	return true;
}

WAR_TEST(FWarScreenRangesTest, "Hud.Screen.Ranges")
bool FWarScreenRangesTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		const auto Turn = [&] { bKeys ? (void)Screen.PressKey(EKeys::F8) : Screen.ShowRanges(!Screen.AreRangesOn()); };
		UWarUnit* Archer = Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 0.f);
		UWarUnit* Fighter = Test.Unit(TEXT("dwarf-infantry"), 1, 500.f, 0.f);
		UWarUnit* Ballista = Test.Unit(TEXT("ballista"), 1, 0.f, 3000.f);
		UWarUnit* Other = Test.Unit(TEXT("dwarf-crossbow"), 2, 1000.f, 0.f);
		UWarBuilding* Tower = Test.Building(TEXT("tower"), 1, 0.f, -9000.f);
		UWarBuilding* Rising = Test.Building(TEXT("tower"), 1, 5000.f, -9000.f, 0.5f);
		Screen.Refresh();
		TestTrue(TEXT("off at first"), !Screen.AreRangesOn() && Screen.ShownRange(*Archer) == 0.f);
		Turn();
		TestTrue(TEXT("all that shoot, a rival too"), Screen.AreRangesOn() && Screen.ShownRange(*Archer) > 0.f && Screen.ShownRange(*Ballista) > 0.f && Screen.ShownRange(*Other) > 0.f && Screen.ShownRange(*Tower) > 0.f);
		TestTrue(TEXT("not who strikes by hand, nor a tower that is not finished"), Screen.ShownRange(*Fighter) == 0.f && Screen.ShownRange(*Rising) == 0.f);
		const UWarCombat& Rules = *Test.World->GetSubsystem<UWarCombat>();
		for (UWarBody* Each : TArray<UWarBody*>{Archer, Ballista, Tower})
		{
			// The ring tells the truth: who touches it can be shot.
			const FVector From = Each->Place();
			Other->GetOwner()->SetActorLocation(From + FVector(Screen.ShownRange(*Each) + Other->Radius() - 5.f, 0.f, 0.f));
			TestTrue(TEXT("what its edge touches is in reach"), Rules.InReach(*Each, *Other));
			Other->GetOwner()->SetActorLocation(From + FVector(Screen.ShownRange(*Each) + Other->Radius() + 5.f, 0.f, 0.f));
			TestFalse(TEXT("what lies outside is not"), Rules.InReach(*Each, *Other));
		}
		// Too near for a siege weapon.
		const float Least = Rules.ShotReach(*Ballista).X;
		TestTrue(TEXT("a siege weapon has a least range, an archer none"), Least > Ballista->Radius() && Rules.ShotReach(*Archer).X == 0.f);
		Other->GetOwner()->SetActorLocation(Ballista->Place() + FVector(Least + Other->Radius() - 5.f, 0.f, 0.f));
		TestFalse(TEXT("inside it nothing is shot"), Rules.InReach(*Ballista, *Other));
		Other->GetOwner()->SetActorLocation(Ballista->Place() + FVector(Least + Other->Radius() + 5.f, 0.f, 0.f));
		TestTrue(TEXT("outside it is"), Rules.InReach(*Ballista, *Other));

		Test.Player->Select({Archer, Fighter});
		Screen.Refresh();
		TestTrue(TEXT("of a selection that shoots only its own"), Screen.ShownRange(*Archer) > 0.f && Screen.ShownRange(*Tower) == 0.f && Screen.ShownRange(*Other) == 0.f);
		Test.Player->Select({Fighter});
		Screen.Refresh();
		TestTrue(TEXT("else all of them"), Screen.ShownRange(*Archer) > 0.f && Screen.ShownRange(*Tower) > 0.f);
		Turn();
		TestTrue(TEXT("the same again hides them"), !Screen.AreRangesOn() && Screen.ShownRange(*Archer) == 0.f && Screen.ShownRange(*Tower) == 0.f);
		Screen.PressKey(EKeys::F10);
		Turn();
		TestTrue(TEXT("with the panel open too"), Screen.IsTryOpen() && Screen.AreRangesOn());
	}
	return true;
}

WAR_TEST(FWarScreenStartTest, "Hud.Screen.Start")
bool FWarScreenStartTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarStartMenu& Menu = Screen.Start();
		TestFalse(TEXT("no menu by itself"), Menu.IsAsking());
		FString Went;
		Menu.Ask(TEXT("L_Match"), false, [&](const FString&, const FString& Options) { Went = Options; });
		const auto Do = [&](const FKey& Key, TFunctionRef<void()> Click) { bKeys ? (void)Screen.PressKey(Key) : Click(); };
		Do(EKeys::Two, [&] { Menu.Choose(1); });
		TestEqual(TEXT("the second layout"), Menu.Now().Name, TEXT("Build freely"));
		Do(EKeys::Down, [&] { Menu.Choose(2); });
		Do(EKeys::Up, [&] { Menu.Choose(1); });
		TestEqual(TEXT("down and up again"), Menu.Chosen(), 1);
		Do(EKeys::F, [&] { Menu.Switch(EWarCheat::Free); });
		Do(EKeys::O, [&] { Menu.NextOpponent(); });
		Do(EKeys::M, [&] { Menu.NextMap(); });
		Do(EKeys::E, [&] { Menu.SwitchUnits(); });
		TestTrue(TEXT("each key does its part"), !Menu.Now().Has(EWarCheat::Free) && Menu.Now().Has(EWarCheat::Instant) && Menu.Now().Opponent == TEXT("squire") && Menu.Now().Map == TEXT("L_Westeros") && Menu.Now().Units == 5);
		TestFalse(TEXT("the keys of the match rest"), Screen.PressKey(EKeys::H));
		Do(EKeys::One, [&] { Menu.Choose(0); });
		Do(EKeys::Enter, [&] { Menu.Begin(); });
		TestTrue(TEXT("it begins"), !Went.IsEmpty() && !Menu.IsAsking());

		// While a test runs its rules are in the pause menu.
		Screen.PressKey(EKeys::Escape);
		Do(EKeys::I, [&] { Screen.IsTest() ? Screen.SwitchCheat(EWarCheat::Instant) : (void)0; });
		TestTrue(TEXT("not in a match"), !Screen.IsTest() && !Screen.HasCheat(EWarCheat::Instant));
		Test.Match->Side(1)->bTest = true;
		Do(EKeys::I, [&] { Screen.SwitchCheat(EWarCheat::Instant); });
		TestTrue(TEXT("off"), Screen.HasCheat(EWarCheat::Instant));
		Do(EKeys::I, [&] { Screen.SwitchCheat(EWarCheat::Instant); });
		TestFalse(TEXT("and on again"), Screen.HasCheat(EWarCheat::Instant));
		Screen.PressKey(EKeys::Escape);
	}
	return true;
}

WAR_TEST(FWarScreenSetupTest, "Hud.Screen.Setup")
bool FWarScreenSetupTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarStartMenu& Menu = Screen.Start();
		FString Went;
		Menu.Ask(TEXT("L_Match"), false, [&](const FString&, const FString& Options) { Went = Options; });
		const auto Do = [&](const FKey& Key, TFunctionRef<void()> Click, bool bShift = false) { bKeys ? (void)Screen.PressKey(Key, false, bShift) : Click(); };
		Do(EKeys::Right, [&] { Menu.ChangeSetup(5); });
		Do(EKeys::Right, [&] { Menu.ChangeSetup(5); });
		Do(EKeys::Left, [&] { Menu.ChangeSetup(-5); });
		Do(EKeys::Equals, [&] { Menu.ChangeSetup(1); });
		Do(EKeys::Equals, [&] { Menu.ChangeSetup(1); });
		Do(EKeys::Hyphen, [&] { Menu.ChangeSetup(-1); });
		TestEqual(TEXT("the amount"), Menu.SetupPoints(), 6);
		Do(EKeys::P, [&] { Menu.OpenSetup(true); });
		TestTrue(TEXT("the page opens"), Menu.ShowsSetup());
		Do(EKeys::Escape, [&] { Menu.OpenSetup(false); });
		TestTrue(TEXT("and closes, to the menu"), !Menu.ShowsSetup() && Menu.IsAsking() && !Screen.IsMenuOpen());
		Do(EKeys::P, [&] { Menu.OpenSetup(true); });
		const FKey Digits[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven};
		const TCHAR* Dwarves[] = {TEXT("dwarven-smith"), TEXT("dwarf-runner"), TEXT("dwarf-infantry"), TEXT("dwarf-crossbow"), TEXT("dwarf-berserker"), TEXT("ballista"), TEXT("runelord")};
		for (int32 Index = 0; Index < 7; ++Index)
		{
			const FName Type(Dwarves[Index]);
			Do(Digits[Index], [&] { Menu.ChangeTroop(Type, 1); });
			TestTrue(Type.ToString() + TEXT(" is bought"), Menu.SetupArmy().Count(Type) == 1 && Menu.SetupArmy().Size() == 1);
			Do(Digits[Index], [&] { Menu.ChangeTroop(Type, -1); }, true);
			TestEqual(Type.ToString() + TEXT(" goes again"), Menu.SetupArmy().Size(), 0);
		}
		Do(EKeys::Three, [&] { Menu.ChangeTroop(TEXT("dwarf-infantry"), 1); });
		Do(EKeys::Delete, [&] { Menu.EmptySetup(); });
		TestEqual(TEXT("all go"), Menu.SetupArmy().Size(), 0);
		Do(EKeys::Three, [&] { Menu.ChangeTroop(TEXT("dwarf-infantry"), 1); });
		TestTrue(TEXT("the menu behind rests"), Menu.Chosen() == 0 && !Screen.PressKey(EKeys::M));
		Do(EKeys::Enter, [&] { Menu.Begin(); });
		TestTrue(TEXT("the match begins with it: ") + Went, Went.EndsWith(TEXT("?Setup=6?SetupArmy=dwarves_dwarf-infantry.1")));

		Menu.Ask(TEXT("L_Match"), false, [&](const FString&, const FString& Options) { Went = Options; });
		Menu.Choose(Menu.Layouts().IndexOfByPredicate([](const FWarLayout& Each) { return Each.bBench; }));
		Do(EKeys::P, [&] { Menu.OpenSetup(true); });
		TestFalse(TEXT("two armies without bases have none"), Menu.ShowsSetup());
	}
	return true;
}

/** The retinue (T732): who joins, goes and changes places at the end of a match, and who is brought to the next. */
WAR_TEST(FWarScreenRetinueTest, "Hud.Screen.Retinue")
bool FWarScreenRetinueTest::RunTest(const FString&)
{
	const auto Kept = [](const TCHAR* Name, FName Type, int32 Level, int32 Experience, int32 Combat)
	{
		FWarVeteran Made;
		Made.Name = Name;
		Made.Type = Type;
		Made.Level = Level;
		Made.Experience = Experience;
		Made.Combat = Combat;
		return Made;
	};
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		const auto Pick = [&](const FKey& Key, FName Id) { bKeys ? (void)Screen.PressKey(Key) : Screen.Raise(Id); };
		Heroes.Open(1, TEXT("dwarf-hero"), FString());
		Heroes.Learn(75);
		const int32 Places = Test.World->GetSubsystem<UWarVeterans>()->Places();
		Heroes.Change([&](FWarHero& Hero)
		{
			Hero.Retinue.Members.Add(Kept(TEXT("Khor"), TEXT("dwarf-infantry"), 5, 40, 11));
			while (Hero.Retinue.Members.Num() < Places) { Hero.Retinue.Members.Add(Kept(TEXT("Dhul"), TEXT("dwarf-infantry"), 3, 10, 9)); }
		});
		for (const int32 Experience : {10, 20}) { Test.World->GetSubsystem<UWarExperience>()->Give(*Test.Unit(TEXT("dwarf-infantry"), 1, 500.f * Experience, 0.f), Experience); }
		Test.World->GetSubsystem<UWarVictory>()->Defeat(*Test.Match->Side(1));
		Test.Run(1.f);
		const WarHud::FGrowth& Shown = Screen.Growth();
		if (!TestTrue(TEXT("a button for it beside his professions"), Shown.Buttons.Num() == 3 && Shown.Pages.Num() == 1 && Shown.Pages[0].Key == EKeys::Eight && Shown.Pages[0].Name == TEXT("Retinue") && Shown.Pages[0].Text == TEXT("2 may join") && Shown.Members.IsEmpty()))
		{
			return false;
		}
		Pick(EKeys::Eight, TEXT("retinue"));
		if (!TestTrue(TEXT("the page: who belongs to it and who may join"), Shown.Buttons.IsEmpty() && Shown.Members.Num() == Places && Shown.Recruits.Num() == 2 && Shown.Pages.Num() == 1))
		{
			return false;
		}
		TestTrue(TEXT("a member: ") + Shown.Members[0].Name + TEXT(" ") + Shown.Members[0].Text, Shown.Members[0].Key == EKeys::Q && Shown.Members[0].Name == TEXT("Khor, Dwarf Infantry") && Shown.Members[0].Text == TEXT("level 5, Combat 11, 2 points"));
		TestTrue(TEXT("a recruit"), Shown.Recruits[1].Key == EKeys::S && Shown.Recruits[1].Name.EndsWith(TEXT(", Dwarf Infantry")) && Shown.Recruits[1].Text == TEXT("level 4, Combat 10, 1 point"));
		TestEqual(TEXT("the places"), Shown.Lines[0], FString::Printf(TEXT("Retinue: %d of %d places"), Places, Places));
		const FString New = Shown.Recruits[1].Name;
		Pick(EKeys::S, TEXT("recruit-1"));
		TestTrue(TEXT("no free place: he waits for one"), Shown.Recruits[1].bOn && Shown.Members[0].Name.StartsWith(TEXT("Khor")));
		Pick(EKeys::S, TEXT("recruit-1"));
		TestFalse(TEXT("or not"), Shown.Recruits[1].bOn);
		Pick(EKeys::S, TEXT("recruit-1"));
		Pick(EKeys::Q, TEXT("member-0"));
		TestTrue(TEXT("he takes that of another"), Shown.Members[0].Name == New && Shown.Recruits[1].Name.StartsWith(TEXT("Khor")) && !Shown.Recruits[1].bOn && Heroes.Own()->Retinue.Members[0].Experience == 20);
		Pick(EKeys::Q, TEXT("member-0"));
		TestTrue(TEXT("sent away"), Shown.Members.Num() == Places - 1 && Shown.Recruits.Num() == 3);
		Pick(EKeys::S, TEXT("recruit-1"));
		TestTrue(TEXT("into the free place"), Shown.Recruits.Num() == 2 && Shown.Members.Last().Name.StartsWith(TEXT("Khor")) && Heroes.Own()->Retinue.Members.Last().Experience == 40);
		Pick(EKeys::Eight, TEXT("retinue"));
		TestTrue(TEXT("and back"), Shown.Members.IsEmpty() && Shown.Recruits.IsEmpty() && Shown.Buttons.Num() == 3);
		Pick(EKeys::Two, Shown.Buttons[1].Id);
		TestFalse(TEXT("the rest of the screen works as before"), Heroes.Own()->Profession.IsNone());
	}

	const FString Slot(TEXT("WarlordsScreenRetinueTest"));
	UWarHeroSave* Save = NewObject<UWarHeroSave>();
	FWarHero Hero;
	for (int32 Index = 0; Index < 8; ++Index) { Hero.Retinue.Members.Add(Kept(TEXT("Khor"), TEXT("dwarf-infantry"), 5, 40, 11)); }
	Save->Heroes.Add(TEXT("dwarf-hero"), Hero);
	UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarStartMenu& Menu = Screen.Start();
		Menu.HeroSlot = Slot;
		Menu.Ask(TEXT("L_Match"), false, [](const FString&, const FString&) {});
		Menu.ChangeSetup(20);
		Menu.OpenSetup(true);
		const FKey Keys[] = {EKeys::Q, EKeys::W, EKeys::E, EKeys::R, EKeys::T, EKeys::Y, EKeys::U, EKeys::I};
		for (int32 Index = 0; Index < 8; ++Index)
		{
			bKeys ? (void)Screen.PressKey(Keys[Index]) : (void)Menu.Call(Index);
			TestTrue(FString::Printf(TEXT("member %d comes"), Index), Menu.IsCalled(Index) && Menu.SetupLeft() == 20 - 2 * (Index + 1));
		}
		bKeys ? (void)Screen.PressKey(EKeys::I) : (void)Menu.Call(7);
		TestTrue(TEXT("and stays"), !Menu.IsCalled(7) && Menu.SetupLeft() == 6);
		bKeys ? (void)Screen.PressKey(EKeys::Delete) : Menu.EmptySetup();
		TestEqual(TEXT("all at home"), Menu.SetupLeft(), 20);
	}
	UGameplayStatics::DeleteGameInSlot(Slot, 0);

	FScreenWorld Test;
	UWarUnit* One = Test.Unit(TEXT("dwarf-infantry"), 1, 500.f, 0.f);
	One->OwnName = TEXT("Khor");
	TestEqual(TEXT("his own name on the panel"), WarHud::NameOf(*One), FString(TEXT("Khor, Dwarf Infantry")));
	return true;
}

WAR_TEST(FWarScreenCampaignTest, "Hud.Screen.Campaign")
bool FWarScreenCampaignTest::RunTest(const FString&)
{
	for (const bool bKeys : {true, false})
	{
		FScreenWorld Test;
		AWarScreen& Screen = *Test.Screen;
		UWarCampaign& Now = Screen.Campaign();
		Now.File = FPaths::ProjectIntermediateDir() / TEXT("CampaignOfTheScreenTest.json");
		IFileManager::Get().Delete(*Now.File);
		FString Went;
		Screen.Start().Ask(TEXT("L_Match"), false, [&](const FString&, const FString& Options) { Went = Options; });
		const auto Do = [&](const FKey& Key, TFunctionRef<void()> Click) { bKeys ? (void)Screen.PressKey(Key) : Click(); };
		Do(EKeys::C, [&] { Screen.Start().OpenCampaign(); });
		TestTrue(TEXT("the map opens over the menu"), Now.IsOpen() && Screen.Start().IsAsking());
		Do(EKeys::Escape, [&] { Now.Close(); });
		TestTrue(TEXT("and closes again, to the menu"), !Now.IsOpen() && !Screen.IsMenuOpen() && Screen.Start().IsAsking());
		Do(EKeys::C, [&] { Screen.Start().OpenCampaign(); });
		Do(EKeys::R, [&] { Now.NextRace(); });
		TestEqual(TEXT("the other race"), Now.Race(), TEXT("Humans"));
		Do(EKeys::R, [&] { Now.NextRace(); });
		for (int32 Index = 0; Index < int32(EWarMapView::Count); ++Index)
		{
			const EWarMapView What = EWarMapView(Index);
			const bool bWas = Now.Shows(What);
			const FKey Keys[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six};
			Do(Keys[Index], [&] { Now.Switch(What); });
			TestTrue(FString(War::Words(What)) + TEXT(" can be switched"), Now.Shows(What) != bWas);
		}
		Do(EKeys::V, [&] { Screen.OpenViews(true); });
		TestTrue(TEXT("the small menu"), Screen.ShowsViews());
		Do(EKeys::Tab, [&] { Now.PointAt(Now.Table().Realms()[0].Race); });
		TestEqual(TEXT("the lands of a race"), Now.Pointed(), Now.Table().Realms()[0].Race);
		Do(EKeys::Equals, [&] { Now.Eye.Zoom(1.5); });
		TestTrue(TEXT("nearer"), Now.Eye.Near > 1.4);
		Do(EKeys::Zero, [&] { Now.Eye.Whole(); });
		TestTrue(TEXT("the whole map"), Now.Eye.Near == 1.0);
		TestFalse(TEXT("the keys of the menu and the match rest"), Screen.PressKey(EKeys::O) || Screen.PressKey(EKeys::B));
		Do(EKeys::H, [&] { Now.LookHome(); });
		TestTrue(TEXT("back to the capital"), Now.Eye.Near > 1.4 && Now.Eye.ToRoom(Now.Table().Provinces()[Now.Table().Realm(Now.Race())->Capital].At).ComponentwiseAllGreaterThan(FVector2D::ZeroVector));
		Do(EKeys::E, [&] { Now.SwitchExample(); });
		TestTrue(TEXT("the example"), Now.ShowsExample());
		Do(EKeys::E, [&] { Now.SwitchExample(); });
		TestFalse(TEXT("and one's own campaign"), Now.ShowsExample());
		// A map of tiles with nothing in it is enough to change to it.
		Now.AtlasFolder = FPaths::ProjectIntermediateDir() / TEXT("AtlasOfTheScreenTest");
		FFileHelper::SaveStringToFile(TEXT("{\"format\":\"warlords-atlas\",\"version\":1,\"tile\":512,\"levels\":[1]}"), *(Now.AtlasFolder / TEXT("atlas.json")));
		FFileHelper::SaveStringToFile(TEXT("x"), *(Now.AtlasFolder / TEXT("level-0/0_0.jpg")));
		Do(EKeys::M, [&] { Now.SwitchMap(); });
		TestTrue(TEXT("the new map"), Now.ShowsAtlas());
		Do(EKeys::M, [&] { Now.SwitchMap(); });
		TestFalse(TEXT("and the first again"), Now.ShowsAtlas());
		IFileManager::Get().DeleteDirectory(*Now.AtlasFolder, false, true);
		Do(EKeys::Enter, [&] { Now.Attack(); });
		TestTrue(TEXT("nothing to attack yet"), Now.IsOpen() && Went.IsEmpty());
		Do(EKeys::Period, [&] { Now.Choose(Now.Targets()[0]); });
		TestTrue(TEXT("a province to attack"), Now.WhyNot().IsEmpty());
		const FString Id = Now.Table().Provinces()[Now.Chosen()].Id;
		Do(EKeys::N, [&] { Now.StartAnew(); });
		TestTrue(TEXT("a new campaign asks first"), Now.AsksAnew());
		Do(EKeys::Enter, [&] { Now.Attack(); });
		TestTrue(TEXT("the battle for it begins"), Went.Contains(TEXT("Province=") + Id) && !Now.IsOpen() && !Screen.Start().IsAsking());
		IFileManager::Get().Delete(*Now.File);
	}
	return true;
}

WAR_TEST(FWarScreenFacesTest, "Hud.Screen.Faces")
bool FWarScreenFacesTest::RunTest(const FString&)
{
	TArray<TObjectPtr<UTexture2D>> Kept;
	const TSharedRef<FWarScreenArt> Art = FWarScreenArt::Load(Kept);
	for (const TCHAR* Type : {TEXT("ballista"), TEXT("dragon"), TEXT("dwarf-lord"), TEXT("citadel"), TEXT("trading-post")})
	{
		const FSlateBrush* Face = Art->Face(Type);
		const UTexture2D* Texture = Face ? Cast<UTexture2D>(Face->GetResourceObject()) : nullptr;
		TestNotNull(FString::Printf(TEXT("%s has a picture"), Type), Texture);
		TestTrue(TEXT("with smaller versions, for the small places"), Texture && Texture->GetNumMips() > 3);
		TestTrue(TEXT("that nobody throws away"), Kept.Contains(Texture));
	}
	const FWarTable* Artifacts = FWarCatalog::Get().Table(TEXT("hero-items"), TEXT("artifacts"));
	for (const TArray<FString>& Row : Artifacts->Rows) { TestNotNull(FString::Printf(TEXT("%s has a picture"), *Row[1]), Art->Face(FName(TEXT("items/") + Row[0]))); }
	TestTrue(TEXT("paintings cover their card"), Art->Covers(Art->Face(TEXT("citadel"))) && Art->Covers(Art->Face(TEXT("dwarf-lord"))) && Art->Covers(Art->Face(TEXT("dwarves/mithril"))));
	TestFalse(TEXT("a 3D model is seen whole"), Art->Covers(Art->Face(TEXT("daemon"))));
	// What is drawn for the upgrades of a race is found by the name its cards ask for (T553). The Hub says what is missing.
	TSet<FName> Asked;
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		if (Each.Value.Race != TEXT("dwarves")) { continue; }
		const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Each.Key);
		for (const FWarOffer& Offer : Plan.Researches) { Asked.Add(WarHud::LookOfUpgrade(TEXT("dwarves"), Offer.Id)); }
		for (int32 Level = 2; Level <= Plan.Levels.Num(); ++Level) { Asked.Add(WarHud::LookOfLevel(TEXT("dwarves"), Each.Key, Level)); }
	}
	TestEqual(TEXT("the Dwarves have 26 upgrades"), Asked.Num(), 26);
	TArray<FString> Drawn;
	IFileManager::Get().FindFiles(Drawn, *(FWarCatalog::ContentFolder() / TEXT("ui/pictures/dwarves/*.png")), true, false);
	for (const FString& File : Drawn)
	{
		const FName Look = WarHud::LookOfUpgrade(TEXT("dwarves"), FName(*FPaths::GetBaseFilename(File)));
		TestTrue(FString::Printf(TEXT("%s is on a card"), *File), Asked.Contains(Look) && Art->Face(Look));
	}
	TestNull(TEXT("a drawing belongs to a race"), Art->Face(TEXT("mithril")));
	TestNull(TEXT("nor has nothing"), Art->Face(NAME_None));
	for (const TCHAR* Name : {TEXT("hero"), TEXT("body"), TEXT("card_back"), TEXT("fade"), TEXT("toast"), TEXT("level"), TEXT("tab_on"), TEXT("frame-box"), TEXT("tabs-box"), TEXT("panel-box"), TEXT("counter-box"),
		TEXT("command-box"), TEXT("command_on-box"), TEXT("command_none-box"), TEXT("card-box"), TEXT("card_hover-box"), TEXT("icon_sheet"), TEXT("icon_items"), TEXT("icon_day"), TEXT("icon_night"), TEXT("icon_army")})
	{
		TestNotNull(FString::Printf(TEXT("the screen has its %s"), Name), Art->Picture(Name)->GetResourceObject());
	}
	FWarHudWorld Test;
	TArray<UWarBody*> Everyone = {Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f), Test.Unit(TEXT("dwarven-smith"), 1, 300.f, 0.f), Test.Unit(TEXT("runelord"), 1, 600.f, 0.f)};
	TArray<FWarButton> Orders = WarHud::Grid(*Test.Match, 1, Everyone);
	Orders.Append(WarHud::Grid(*Test.Match, 1, {Everyone[1]}));
	UWarBody* House = Test.Building(TEXT("trading-post"), 1, 3000.f, 0.f);
	Orders.Append(WarHud::Grid(*Test.Match, 1, {House}));
	for (const FWarButton& Each : Orders)
	{
		TestNotNull(FString::Printf(TEXT("%s has its sign"), *Each.Name), Art->Picture(FName(TEXT("icon_") + Each.Icon.ToString()))->GetResourceObject());
	}
	TestTrue(TEXT("a picture of the screen is no face"), Art->Face(TEXT("panel")) == nullptr && Art->Picture(TEXT("panel")) != nullptr);
	return true;
}

WAR_TEST(FWarScreenPanelsTest, "Hud.Screen.Panels")
bool FWarScreenPanelsTest::RunTest(const FString&)
{
	TArray<TObjectPtr<UTexture2D>> Kept;
	const TSharedRef<FWarScreenArt> Art = FWarScreenArt::Load(Kept);
	const TCHAR* const Panels[] = {TEXT("top"), TEXT("hero_plate"), TEXT("sheet"), TEXT("army"), TEXT("slab"), TEXT("menu"), TEXT("well"), TEXT("frieze")};
	const FSlateBrush* Rim = Art->Picture(TEXT("rim"));
	const FSlateBrush* Order = &Art->Command.Normal;
	UObject* PlainOrder = Order->GetResourceObject();
	TMap<FString, const FSlateBrush*> Brushes;
	for (const TCHAR* Name : Panels)
	{
		const FSlateBrush* Brush = Brushes.Add(Name, Art->Picture(Name));
		TestTrue(FString::Printf(TEXT("%s is plain at first"), Name), Brush->GetResourceObject() && Brush->GetDrawType() == ESlateBrushDrawType::Box);
	}
	TestTrue(TEXT("with no rim over it"), Rim->GetDrawType() == ESlateBrushDrawType::NoDrawType && !Art->HasFrieze());

	Art->Wear(TEXT("dwarves"), Kept);
	TestEqual(TEXT("the Dwarves"), Art->Wears(), FName(TEXT("dwarves")));
	TSet<UObject*> Shown;
	for (const TCHAR* Name : Panels)
	{
		const FSlateBrush* Brush = Brushes[Name];
		const UTexture2D* Texture = Cast<UTexture2D>(Brush->GetResourceObject());
		TestTrue(FString::Printf(TEXT("%s has their picture, in the brush the widgets hold"), Name), Brush->GetDrawType() == ESlateBrushDrawType::Image && Art->Picture(Name) == Brush);
		TestTrue(TEXT("that nobody throws away, with smaller versions"), Texture && Kept.Contains(Texture) && Texture->GetNumMips() > 3);
		Shown.Add(Brush->GetResourceObject());
	}
	TestEqual(TEXT("each panel its own"), Shown.Num(), int32(UE_ARRAY_COUNT(Panels)));
	for (const TPair<const TCHAR*, const TCHAR*>& Each : {TPair<const TCHAR*, const TCHAR*>(TEXT("hero_plate"), TEXT("hero-portrait")), {TEXT("sheet"), TEXT("hero-sheet")}, {TEXT("army"), TEXT("selection-panel")}})
	{
		TestTrue(FString::Printf(TEXT("%s is as large as its place"), Each.Key), Brushes[Each.Key]->GetImageSize().Equals(FVector2f(Art->Region(Each.Value).GetSize()), 1.f));
	}
	TestTrue(TEXT("a rim over the edge, and a frieze over the pages"), Rim->GetDrawType() == ESlateBrushDrawType::Box && Rim->GetResourceObject() && Art->HasFrieze());
	TestTrue(TEXT("its corners are 30 wide"), FMath::IsNearlyEqual(Rim->GetMargin().Left * Rim->GetImageSize().X, 30.f, 0.5f));
	TestTrue(TEXT("the orders are of the same iron"), Order->GetResourceObject() && Order->GetResourceObject() != PlainOrder && Order->GetResourceObject() == Art->Box(TEXT("command"))->GetResourceObject());
	TestTrue(TEXT("the signs stay"), Art->Picture(TEXT("icon_gold"))->GetResourceObject() != nullptr);
	const int32 Read = Kept.Num();
	Art->Wear(TEXT("dwarves"), Kept);
	TestEqual(TEXT("nothing is read twice"), Kept.Num(), Read);

	// The Humans have panels and a hero of their own; the Dwarves keep theirs.
	TestTrue(TEXT("the Dwarf in the panels of the Dwarves"), Art->IsHero(TEXT("dwarf-hero")) && !Art->IsHero(TEXT("human-hero")));
	UObject* DwarfBody = Art->Picture(TEXT("body"))->GetResourceObject();
	Art->Wear(TEXT("humans"), Kept);
	for (const TCHAR* Name : Panels)
	{
		TestTrue(FString::Printf(TEXT("%s of the Humans"), Name), Brushes[Name]->GetDrawType() == ESlateBrushDrawType::Image && !Shown.Contains(Brushes[Name]->GetResourceObject()));
	}
	TestTrue(TEXT("and their hero stands in the sheet"), Art->IsHero(TEXT("human-hero")) && !Art->IsHero(TEXT("dwarf-hero")) && Art->Picture(TEXT("body"))->GetResourceObject() != DwarfBody);

	// And so have the Orcs (T693): none of their pictures is that of another race.
	UObject* HumanBody = Art->Picture(TEXT("body"))->GetResourceObject();
	for (const TCHAR* Name : Panels)
	{
		Shown.Add(Brushes[Name]->GetResourceObject());
	}
	Art->Wear(TEXT("orcs"), Kept);
	for (const TCHAR* Name : Panels)
	{
		TestTrue(FString::Printf(TEXT("%s of the Orcs"), Name), Brushes[Name]->GetDrawType() == ESlateBrushDrawType::Image && !Shown.Contains(Brushes[Name]->GetResourceObject()));
	}
	TestTrue(TEXT("their rim and frieze"), Rim->GetDrawType() == ESlateBrushDrawType::Box && Art->HasFrieze());
	UObject* OrcBody = Art->Picture(TEXT("body"))->GetResourceObject();
	TestTrue(TEXT("and their hero stands in the sheet"), Art->IsHero(TEXT("orc-hero")) && !Art->IsHero(TEXT("human-hero")) && OrcBody != DwarfBody && OrcBody != HumanBody);

	Art->Wear(TEXT("minotaurs"), Kept); // none yet
	TestTrue(TEXT("a race without pictures has the Dwarf"), Art->IsHero(TEXT("dwarf-hero")) && Art->Picture(TEXT("body"))->GetResourceObject() == DwarfBody);
	for (const TCHAR* Name : Panels)
	{
		TestTrue(FString::Printf(TEXT("%s is plain again for a race without pictures"), Name), Brushes[Name]->GetDrawType() == ESlateBrushDrawType::Box && !Shown.Contains(Brushes[Name]->GetResourceObject()));
	}
	TestTrue(TEXT("and all else with it"), Rim->GetDrawType() == ESlateBrushDrawType::NoDrawType && !Art->HasFrieze() && Order->GetResourceObject() == PlainOrder);

	// A panel that grows shows more of the wall, or a larger one; it is never squeezed.
	const auto IsCut = [&](const TCHAR* What, FVector2D Room, FBox2D Wanted)
	{
		const FBox2D Cut = FWarScreenArt::Cover(FVector2D(400.0, 200.0), Room);
		TestTrue(What, Cut.Min.Equals(Wanted.Min, 0.001) && Cut.Max.Equals(Wanted.Max, 0.001));
	};
	IsCut(TEXT("as large as the picture"), FVector2D(400.0, 200.0), FBox2D(FVector2D(0.0, 0.0), FVector2D(1.0, 1.0)));
	IsCut(TEXT("smaller: its top right"), FVector2D(200.0, 100.0), FBox2D(FVector2D(0.5, 0.0), FVector2D(1.0, 0.5)));
	IsCut(TEXT("higher: larger, and cut at the left"), FVector2D(400.0, 400.0), FBox2D(FVector2D(0.5, 0.0), FVector2D(1.0, 1.0)));
	IsCut(TEXT("wider: larger, and cut below"), FVector2D(800.0, 200.0), FBox2D(FVector2D(0.0, 0.0), FVector2D(1.0, 0.5)));
	return true;
}

WAR_TEST(FWarScreenTryTest, "Hud.Screen.Try")
bool FWarScreenTryTest::RunTest(const FString&)
{
	ON_SCOPE_EXIT { War::SetBuildPercent(100); };
	War::SetBuildPercent(100);
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
	const double Wide = Citadel->GetOwner()->GetActorScale3D().X;
	TestTrue(TEXT("two cameras, 32 and 38 degrees"), Screen.Cameras() == TArray<int32>({32, 38}) && Screen.Camera() == 1);
	TestFalse(TEXT("closed, its keys rest"), Screen.PressKey(EKeys::Hyphen) || Screen.PressKey(EKeys::F7));
	for (const bool bKeys : {true, false})
	{
		const auto Do = [&](const FKey& Key, TFunctionRef<void()> Click) { bKeys ? (void)Screen.PressKey(Key) : Click(); };
		Do(EKeys::F10, [&] { Screen.OpenMenu(true); Screen.OpenTry(true); });
		TestTrue(TEXT("it opens, and the match goes on"), Screen.IsTryOpen() && !Screen.IsMenuOpen() && !Test.World->IsPaused());
		Do(EKeys::F7, [&] { Screen.SetCamera(0); });
		TestEqual(TEXT("the lower camera"), Screen.Camera(), 0);
		Do(EKeys::F7, [&] { Screen.SetCamera(1); });
		TestEqual(TEXT("and the higher"), Screen.Camera(), 1);
		Do(EKeys::Hyphen, [&] { Screen.SetBuildPercent(War::BuildPercent() - 5); });
		Do(EKeys::Hyphen, [&] { Screen.SetBuildPercent(War::BuildPercent() - 5); });
		TestTrue(TEXT("two steps smaller, and the Citadel with it"), War::BuildPercent() == 90 && FMath::IsNearlyEqual(Citadel->GetOwner()->GetActorScale3D().X, Wide * 0.9, 0.001));
		Do(EKeys::Equals, [&] { Screen.SetBuildPercent(War::BuildPercent() + 5); });
		TestEqual(TEXT("one larger"), War::BuildPercent(), 95);
		Do(EKeys::Zero, [&] { Screen.SetBuildPercent(100); });
		TestTrue(TEXT("as it was"), War::BuildPercent() == 100 && FMath::IsNearlyEqual(Citadel->GetOwner()->GetActorScale3D().X, Wide, 0.001));
		const auto Time = [&](EWarTime Next) { Do(EKeys::F6, [&] { Screen.SetTime(Next); }); return Screen.Weather().Time() == Next; };
		TestTrue(TEXT("always day, always night, by turns again"), Time(EWarTime::Day) && Time(EWarTime::Night) && Screen.Weather().IsNight() && Time(EWarTime::Cycle));
		const auto Sky = [&](EWarSky Next) { Do(EKeys::F5, [&] { Screen.SetSky(Next); }); return Screen.Weather().Sky() == Next; };
		TestTrue(TEXT("light rain, a storm"), Sky(EWarSky::Light) && Screen.Weather().Rain() == EWarRain::Light && Sky(EWarSky::Storm)
			&& Screen.Weather().Rain() == EWarRain::Storm);
		TestTrue(TEXT("by itself, always fine"), Sky(EWarSky::Turns) && Sky(EWarSky::Fine) && Screen.Weather().Rain() == EWarRain::None);
		Do(EKeys::F10, [&] { Screen.OpenTry(false); });
		TestFalse(TEXT("it closes"), Screen.IsTryOpen());
	}
	Screen.PressKey(EKeys::F10);
	Screen.PressKey(EKeys::Escape);
	TestTrue(TEXT("Esc closes it before it opens the menu"), !Screen.IsTryOpen() && !Screen.IsMenuOpen());

	// A building in the hand keeps to the grid of the new size.
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	Test.Player->Select({Smith});
	Screen.PressKey(EKeys::F10);
	Screen.PressKey(EKeys::B);
	TestTrue(TEXT("the other keys work beside it"), Screen.Dialog() == EWarDialog::Buildings);
	Screen.PressKey(EKeys::Escape);
	TestTrue(TEXT("Esc closes the cards first"), Screen.Dialog() == EWarDialog::None && Screen.IsTryOpen());
	return true;
}

WAR_TEST(FWarScreenSoundTest, "Hud.Screen.Sound")
bool FWarScreenSoundTest::RunTest(const FString&)
{
	ON_SCOPE_EXIT { War::ResetVolumes(); };
	War::ResetVolumes();
	FScreenWorld Test;
	AWarScreen& Screen = *Test.Screen;
	TestFalse(TEXT("closed, its keys rest"), Screen.PressKey(EKeys::Left) || Screen.PressKey(EKeys::F3));
	for (const bool bKeys : {true, false})
	{
		const auto Do = [&](const FKey& Key, TFunctionRef<void()> Click) { bKeys ? (void)Screen.PressKey(Key) : Click(); };
		Do(EKeys::F9, [&] { Screen.OpenMenu(true); Screen.OpenSound(true); });
		TestTrue(TEXT("it opens, and the match goes on"), Screen.IsSoundOpen() && !Screen.IsMenuOpen() && !Test.World->IsPaused());
		for (int32 Index = 0; Index < int32(EWarVolume::Count); ++Index)
		{
			const EWarVolume Kind = EWarVolume(Index);
			const int32 Usual = War::UsualVolume(Kind);
			if (bKeys)
			{
				TestEqual(TEXT("the arrows go from one to the next"), Screen.SoundRow(), Kind);
			}
			Do(EKeys::Left, [&] { Screen.SetVolume(Kind, War::Volume(Kind) - 5); Screen.HearVolume(Kind); });
			Do(EKeys::Left, [&] { Screen.SetVolume(Kind, War::Volume(Kind) - 5); Screen.HearVolume(Kind); });
			TestTrue(FString::Printf(TEXT("%s two steps lower"), War::Name(Kind)), War::Volume(Kind) == Usual - 10 && Screen.SoundRow() == Kind);
			Do(EKeys::Right, [&] { Screen.SetVolume(Kind, War::Volume(Kind) + 5); });
			TestEqual(FString::Printf(TEXT("%s one higher"), War::Name(Kind)), War::Volume(Kind), Usual - 5);
			if (bKeys)
			{
				Screen.PressKey(EKeys::Down);
			}
		}
		if (bKeys)
		{
			TestEqual(TEXT("from the last to the first"), Screen.SoundRow(), EWarVolume::All);
			Screen.PressKey(EKeys::Up);
			TestEqual(TEXT("and up again"), Screen.SoundRow(), EWarVolume::Thunder);
			Screen.PressKey(EKeys::Down);
		}
		Do(EKeys::Zero, [&] { Screen.ResetVolumes(); });
		TestTrue(TEXT("as the game comes"), War::Volume(EWarVolume::All) == 100 && War::Volume(EWarVolume::Thunder) == War::UsualVolume(EWarVolume::Thunder));
		const auto Sound = [&](EWarWeatherSound Next) { Do(EKeys::F4, [&] { Screen.SetWeatherSound(Next); }); return Screen.Weather().Sound() == Next; };
		TestTrue(TEXT("its sound as in WBC2, none, ours again"), Sound(EWarWeatherSound::Wbc2) && Sound(EWarWeatherSound::None) && Sound(EWarWeatherSound::Ours));
		const auto Music = [&](bool Next) { Do(EKeys::F3, [&] { Screen.SetMusic(Next); }); return Screen.Music().IsOn() == Next; };
		TestTrue(TEXT("no music, and music again"), Music(false) && Music(true));
		Screen.Music().Teach(TEXT("ambient-1"), 60.f);
		Screen.Music().Teach(TEXT("ambient-2"), 60.f);
		Screen.Music().Teach(TEXT("ambient-3"), 60.f);
		Screen.Music().Teach(TEXT("ambient-4"), 60.f);
		Test.Run(6.f);
		const FName Piece = Screen.Music().Playing();
		Do(EKeys::F2, [&] { Screen.Music().Next(); });
		TestTrue(TEXT("another piece"), !Piece.IsNone() && !Screen.Music().Playing().IsNone() && Screen.Music().Playing() != Piece);
		Do(EKeys::F9, [&] { Screen.OpenSound(false); });
		TestFalse(TEXT("it closes"), Screen.IsSoundOpen());
	}

	Screen.PressKey(EKeys::F9);
	Screen.PressKey(EKeys::F10);
	TestTrue(TEXT("one panel at a time"), Screen.IsTryOpen() && !Screen.IsSoundOpen());
	Screen.PressKey(EKeys::F9);
	TestTrue(TEXT("either way"), !Screen.IsTryOpen() && Screen.IsSoundOpen());
	Screen.PressKey(EKeys::Escape);
	TestTrue(TEXT("Esc closes it before it opens the menu"), !Screen.IsSoundOpen() && !Screen.IsMenuOpen());
	Screen.OpenMenu(true);
	Screen.PressKey(EKeys::F9);
	TestTrue(TEXT("by its key from the menu"), Screen.IsSoundOpen() && !Screen.IsMenuOpen());
	Screen.PressKey(EKeys::Escape);

	Screen.Start().Ask(TEXT("L_Match"), false, [](const FString&, const FString&) {});
	const int32 Chosen = Screen.Start().Chosen();
	Screen.PressKey(EKeys::F9);
	Screen.PressKey(EKeys::Down);
	TestTrue(TEXT("over the start menu too, and the arrows are its own"), Screen.IsSoundOpen() && Screen.SoundRow() == EWarVolume::Music && Screen.Start().Chosen() == Chosen);
	Screen.PressKey(EKeys::Escape);
	TestTrue(TEXT("Esc leaves the start menu"), !Screen.IsSoundOpen() && !Screen.IsMenuOpen() && Screen.Start().IsAsking());

	FScreenWorld Other;
	UWarVoices& Voices = *Other.World->GetSubsystem<UWarVoices>();
	Voices.Teach(TEXT("dwarf-infantry"), TEXT("select-1"), 1.f);
	int32 Said = 0;
	Voices.OnSaid.AddLambda([&](FName, FName) { ++Said; });
	Other.Screen->HearVolume(EWarVolume::Voices);
	TestEqual(TEXT("nobody there to speak"), Said, 0);
	Other.Unit(TEXT("dwarf-infantry"), 2, 0.f, 0.f);
	Other.Screen->HearVolume(EWarVolume::Voices);
	TestEqual(TEXT("not a rival"), Said, 0);
	Other.Unit(TEXT("dwarf-infantry"), 1, 500.f, 0.f);
	Other.Screen->HearVolume(EWarVolume::Voices);
	TestEqual(TEXT("one of ours lets the voices be heard"), Said, 1);
	return true;
}

WAR_TEST(FWarScreenLayoutTest, "Hud.Screen.Layout")
bool FWarScreenLayoutTest::RunTest(const FString&)
{
	const TMap<FName, FBox2D> Regions = FWarScreenArt::ReadLayout(FWarCatalog::ContentFolder() / TEXT("ui/layout.json"));
	const TCHAR* const Names[] = {TEXT("army-size"), TEXT("idle-peasant"), TEXT("next-production"), TEXT("message-bar"), TEXT("day-night"), TEXT("resource-bar"), TEXT("card-dialog"),
		TEXT("control-groups"), TEXT("status-line"), TEXT("hero-portrait"), TEXT("hero-sheet"), TEXT("selection-panel"), TEXT("command-grid"), TEXT("minimap")};
	for (const TCHAR* Name : Names)
	{
		TestTrue(FString::Printf(TEXT("%s has a place"), Name), Regions.Contains(Name));
	}
	const auto Side = [&](const TCHAR* Name) { return FWarScreenArt::Anchor(Regions.FindRef(Name)); };
	TestTrue(TEXT("on a wide screen the hero stays at the left"), Side(TEXT("hero-portrait")) == 0.0 && Side(TEXT("control-groups")) == 0.0);
	TestTrue(TEXT("the news and his sheet in the middle"), Side(TEXT("message-bar")) == 0.5 && Side(TEXT("hero-sheet")) == 0.5);
	TestTrue(TEXT("the selection, the orders, the pages, the map and the stocks at the right"), Side(TEXT("selection-panel")) == 1.0 && Side(TEXT("command-grid")) == 1.0
		&& Side(TEXT("card-dialog")) == 1.0 && Side(TEXT("minimap")) == 1.0 && Side(TEXT("resource-bar")) == 1.0);
	TestTrue(TEXT("a page ends over the map"), Regions.FindRef(TEXT("card-dialog")).Max.Y < Regions.FindRef(TEXT("minimap")).Min.Y);
	return true;
}

#endif
