#include "Game/Hud/WarHudModel.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/WarUnit.h"
#include "Game/Economy/WarMine.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarSide.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Hero/WarHeroes.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	const FWarButton* Find(const TArray<FWarButton>& Buttons, FName Id)
	{
		return Buttons.FindByPredicate([&](const FWarButton& Each) { return Each.Id == Id; });
	}

	FString Value(const FWarPanel& Panel, const TCHAR* Line)
	{
		const TPair<FString, FString>* Found = Panel.Lines.FindByPredicate([&](const auto& Each) { return Each.Key == Line; });
		return Found ? Found->Value : TEXT("(no such line)");
	}

	FString Keys(const TArray<FWarButton>& Buttons)
	{
		FString All;
		for (const FWarButton& Each : Buttons) { All += Each.KeyText() + TEXT(" "); }
		return All.TrimEnd();
	}
}

WAR_TEST(FWarHudWordsTest, "Hud.Words")
bool FWarHudWordsTest::RunTest(const FString&)
{
	TestEqual(TEXT("a clock"), WarHud::Clock(125.9), FString(TEXT("2:05")));
	TestEqual(TEXT("with hours"), WarHud::Clock(3725.0), FString(TEXT("1:02:05")));
	TestEqual(TEXT("a price"), WarHud::PriceText({100, 0, 0, 50}), FString(TEXT("100 gold + 50 stone")));
	TestEqual(TEXT("no price"), WarHud::PriceText({}), FString(TEXT("Free")));
	const auto Rows = [](const FWarCost& Price, int32 Cards)
	{
		FString All;
		for (const EWarResource Kind : WarHud::PriceOrder) { const int32 Row = WarHud::PriceRow(Price, Kind, Cards); All += Row == INDEX_NONE ? TEXT("-") : FString::FromInt(Row); }
		return All; // gold, metal, stone, crystal
	};
	TestEqual(TEXT("two prices stand in one row of a narrow card"), Rows({300, 0, 0, 100}, 4), FString(TEXT("0-0-")));
	TestEqual(TEXT("three of a Siegecraft do not"), Rows({300, 200, 0, 200}, 4), FString(TEXT("001-")));
	TestEqual(TEXT("but on a wide card"), Rows({300, 200, 0, 200}, 3), FString(TEXT("000-")));
	TestEqual(TEXT("four of an Income are too many for a wide one"), Rows({120, 120, 120, 120}, 1), FString(TEXT("0011")));
	TestEqual(TEXT("and those of a Titan for a narrow one"), Rows({1200, 1200, 1200, 1200}, 4), FString(TEXT("0011")));
	TestEqual(TEXT("initials of two words"), WarHud::Initials(TEXT("Dwarf Infantry")), FString(TEXT("DI")));
	TestEqual(TEXT("the race in brackets is none"), WarHud::Initials(TEXT("Titan (Dwarf)")) + WarHud::ShortName(TEXT("Titan (Dwarf)")), FString(TEXT("TiTitan")));
	TestEqual(TEXT("a level that is missing, short enough for a card"), WarHud::ShortWhy(TEXT("Needs a level 2 Citadel")), FString(TEXT("Needs Citadel 2")));
	TestEqual(TEXT("and a building"), WarHud::ShortWhy(TEXT("Needs a Workshop")), FString(TEXT("Needs Workshop")));
	TestEqual(TEXT("other reasons stay"), WarHud::ShortWhy(TEXT("Needs 100 gold more")), FString(TEXT("Needs 100 gold more")));
	TestEqual(TEXT("and of one"), WarHud::Initials(TEXT("Citadel")), FString(TEXT("Ci")));
	const TArray<TCHAR> Letters = WarHud::Letters({TEXT("Citadel"), TEXT("College"), TEXT("Dwarf Crossbow"), TEXT("Dwarf Runner"), TEXT("Dwarf")});
	TestEqual(TEXT("letters, none twice"), FString(Letters), FString(TEXT("CODRW")));
	TestEqual(TEXT("what tells them apart"), FString(WarHud::Letters({TEXT("Dwarf Runner"), TEXT("Dwarf Infantry")})), FString(TEXT("RI")));
	return true;
}

WAR_TEST(FWarHudGridTest, "Hud.Grid")
bool FWarHudGridTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	UWarBody* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarBody* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 300.f, 0.f);
	UWarBody* Fighter = Test.Unit(TEXT("dwarf-infantry"), 1, 600.f, 0.f);
	UWarBody* Enemy = Test.Unit(TEXT("dwarf-infantry"), 2, 900.f, 0.f);

	TestEqual(TEXT("a fighter fights"), Keys(WarHud::Grid(*Test.Match, 1, {Fighter})), FString(TEXT("A G P Z X V D J")));
	TestEqual(TEXT("a hero converts too"), Keys(WarHud::Grid(*Test.Match, 1, {Hero})), FString(TEXT("A G P Z X ^C V D J")));
	TestEqual(TEXT("a builder builds and repairs"), Keys(WarHud::Grid(*Test.Match, 1, {Smith})), FString(TEXT("A G P Z X B W E V D J")));
	TestEqual(TEXT("a group has a formation; what does not fit keeps its key"), Keys(WarHud::Grid(*Test.Match, 1, {Hero, Smith, Fighter})), FString(TEXT("A G P Z X B W E ^C F J")));
	TestEqual(TEXT("the enemy obeys nobody"), WarHud::Grid(*Test.Match, 1, {Enemy}).Num(), 0);
	TestEqual(TEXT("nothing selected"), WarHud::Grid(*Test.Match, 1, {}).Num(), 0);
	UWarBody* Lord = Test.Unit(TEXT("runelord"), 1, 1200.f, 0.f);
	TestEqual(TEXT("a caster has spells"), Keys(WarHud::Grid(*Test.Match, 1, {Lord})), FString(TEXT("A G P Z X S V D J")));
	TestEqual(TEXT("with little room the attitudes have one button"), Keys(WarHud::Grid(*Test.Match, 1, {Hero, Smith, Lord})), FString(TEXT("A G P Z X B W E ^C S F J")));

	UWarBuilding* Citadel = Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
	Test.Match->Side(1)->Stock = {250, 0, 0, 100};
	const TArray<FWarButton> Buttons = WarHud::Grid(*Test.Match, 1, {Citadel});
	TestNull(TEXT("its next level has no button of its own, only a card (T585)"), Find(Buttons, TEXT("upgrade")));
	const TArray<FWarButton> Page = WarHud::Products(*Test.Match, *Citadel);
	const FWarButton* Upgrade = Find(Page, TEXT("upgrade"));
	if (TestNotNull(TEXT("a Citadel has levels"), Upgrade))
	{
		TestTrue(TEXT("the second costs 300 gold and 100 stone"), Upgrade->Price == FWarCost{300, 0, 0, 100});
		TestFalse(TEXT("50 gold are missing"), Upgrade->Why.IsEmpty());
	}
	Test.Match->Side(1)->Stock.Gold = 300;
	TestTrue(TEXT("now it can"), Find(WarHud::Products(*Test.Match, *Citadel), TEXT("upgrade"))->Why.IsEmpty());
	TestNotNull(TEXT("and makes things"), Find(Buttons, TEXT("produce")));
	TestNotNull(TEXT("and converts what is around it"), Find(Buttons, TEXT("convert")));
	TestNull(TEXT("an Armory does not"), Find(WarHud::Grid(*Test.Match, 1, {Test.Building(TEXT("armory"), 1, 9000.f, 0.f)}), TEXT("convert")));
	UWarBuilding* Site = Test.Building(TEXT("armory"), 1, 6000.f, 0.f, 0.4f);
	TestEqual(TEXT("a site can be torn down"), Keys(WarHud::Grid(*Test.Match, 1, {Site})), FString(TEXT("^D")));
	Site->Builder = Cast<UWarUnit>(Smith);
	TestEqual(TEXT("but its builder can leave"), Keys(WarHud::Grid(*Test.Match, 1, {Site})), FString(TEXT("X ^D")));
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 1, 1, 20000.f, 0.f);
	TestEqual(TEXT("so can an own mine"), Keys(WarHud::Grid(*Test.Match, 1, {Mine})), FString(TEXT("^D")));
	Mine->SetSide(War::Neutral);
	TestEqual(TEXT("but not that of nobody"), WarHud::Grid(*Test.Match, 1, {Mine}).Num(), 0);

	Citadel->Hurt(Citadel->MaxHits * 0.5f, nullptr);
	const TArray<FWarButton> Damaged = WarHud::Grid(*Test.Match, 1, {Citadel});
	const FWarButton* Slow = Find(Damaged, TEXT("repair-building"));
	const FWarButton* Fast = Find(Damaged, TEXT("repair-fast"));
	TestTrue(TEXT("a damaged building can be repaired"), Slow && Slow->Why.IsEmpty() && Slow->Price.Gold > 0);
	TestTrue(TEXT("faster for more"), Fast && Slow && Fast->Price.Gold > Slow->Price.Gold);
	const auto Convert = [&] { return WarHud::Grid(*Test.Match, 1, {Citadel}).FindByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("convert") && Each.Why.IsEmpty(); }) != nullptr; };
	TestFalse(TEXT("nothing to convert"), Convert());
	Test.Mine(EWarResource::Gold, 1, War::Neutral, 3000.f, 1500.f);
	TestTrue(TEXT("a mine beside it"), Convert());
	Citadel->Converting = 0.5f;
	TestNotNull(TEXT("it can stop"), Find(WarHud::Grid(*Test.Match, 1, {Citadel}), TEXT("stop-converting")));
	return true;
}

WAR_TEST(FWarHudCardsTest, "Hud.Cards")
bool FWarHudCardsTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	AWarSide& Side = *Test.Match->Side(1);
	Side.Stock = {1000, 1000, 1000, 1000};
	Side.ArmyLimit = 10;

	TArray<FWarButton> Cards = WarHud::Buildings(*Test.Match, 1, false);
	TestEqual(TEXT("eight working buildings"), Cards.Num(), 8);
	const FWarButton* Citadel = Find(Cards, TEXT("citadel"));
	const FWarButton* Armory = Find(Cards, TEXT("armory"));
	if (!TestTrue(TEXT("with Citadel and Armory"), Citadel && Armory))
	{
		return true;
	}
	TestTrue(TEXT("100 gold and 100 stone"), Citadel->Price == FWarCost{100, 0, 0, 100});
	const FWarButton* Post = Find(Cards, TEXT("trading-post"));
	TestTrue(TEXT("a Trading Post makes three researches: the fourth does nothing for Dwarves"), Post && Post->Text.EndsWith(TEXT("Makes: 3 researches")));
	TestTrue(TEXT("on C"), Citadel->Key == EKeys::C);
	TestTrue(TEXT("a Citadel needs nothing"), Citadel->Why.IsEmpty());
	TestFalse(TEXT("an Armory needs a Citadel"), Armory->Why.IsEmpty());
	const TArray<FWarButton> Walls = WarHud::Buildings(*Test.Match, 1, true);
	TestTrue(TEXT("tower, wall, rampart, a gate for each, mortar"), Walls.Num() == 6 && Find(Walls, TEXT("wall-gate")) && Find(Walls, TEXT("rampart-gate")) && Find(Walls, TEXT("tower")) && Find(Walls, TEXT("mortar")));

	Test.Building(TEXT("citadel"), 1, 3000.f, 0.f);
	UWarBuilding* Works = Test.Building(TEXT("foundry"), 1, 6000.f, 0.f);
	TestTrue(TEXT("with one it can"), Find(WarHud::Buildings(*Test.Match, 1, false), TEXT("armory"))->Why.IsEmpty());

	FWarWork Work;
	Work.What = TEXT("dwarven-smith");
	Works->Queue = {Work, Work};
	Cards = WarHud::Products(*Test.Match, *Works);
	const FWarButton* Smith = Find(Cards, TEXT("dwarven-smith"));
	if (TestNotNull(TEXT("it makes Smiths"), Smith))
	{
		TestTrue(TEXT("for 40 metal and 40 stone"), Smith->Price == FWarCost{0, 40, 0, 40});
		TestTrue(TEXT("two are queued"), Smith->Count == 2 && Smith->Why.IsEmpty());
	}
	TestNotNull(TEXT("the first research"), Find(Cards, TEXT("weaponsmith-1")));
	UWarUnit* Hero = Test.Unit(TEXT("minatour-hero"), 1, 0.f, 6000.f); // Merchant 8: 105%
	TestTrue(TEXT("dearer under a poor merchant"), Find(WarHud::Products(*Test.Match, *Works), TEXT("dwarven-smith"))->Price == FWarCost{0, 42, 0, 42}
		&& Find(WarHud::Buildings(*Test.Match, 1, false), TEXT("citadel"))->Price == FWarCost{105, 0, 0, 105});
	Hero->Hurt(100000.f, nullptr);
	TestNull(TEXT("not yet the second"), Find(Cards, TEXT("weaponsmith-2")));
	Side.Known.Add(TEXT("weaponsmith-1"));
	Cards = WarHud::Products(*Test.Match, *Works);
	TestTrue(TEXT("what is known makes room for the next"), !Find(Cards, TEXT("weaponsmith-1")) && Find(Cards, TEXT("weaponsmith-2")));

	// Every building of the catalog has all it makes on one page, each with a key of its own.
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		UWarBuilding* House = Test.Building(Each.Key, 1, -20000.f, 0.f);
		const TArray<FWarButton> Page = WarHud::Products(*Test.Match, *House);
		TSet<FString> Letters;
		for (const FWarButton& Card : Page) { Letters.Add(Card.KeyText()); }
		TestTrue(FString::Printf(TEXT("%s: %d cards fit and no key is there twice"), *Each.Key.ToString(), Page.Num()), Page.Num() <= WarHud::MostCards && Letters.Num() == Page.Num());
		TestTrue(TEXT("and they are no higher than the room over the map"), FMath::DivideAndRoundUp(Page.Num(), WarHud::CardColumns(Page.Num())) * (WarHud::CardHeight(Page.Num()) + 5.f) <= 390.f);
		for (const FWarButton& Card : Page)
		{
			for (const int32 Row : {0, 1})
			{
				TestTrue(FString::Printf(TEXT("the price of %s fits its card"), *Card.Name), WarHud::PriceWide(Card.Price, Row, Page.Num()) <= WarHud::CardWide(Page.Num()) - WarHud::CardEdge);
			}
		}
		House->GetOwner()->Destroy();
	}
	UWarBuilding* Base = Test.Building(TEXT("citadel"), 1, -20000.f, 0.f);
	const TArray<FWarButton> Page = WarHud::Products(*Test.Match, *Base);
	TestTrue(TEXT("the next level is the first card, with a picture of its own"), Page.Num() > 1 && Page[0].Id == TEXT("upgrade") && Page[0].Name == TEXT("Level 2") && Page[0].Key == EKeys::U
		&& Page[0].Face() == TEXT("dwarves/citadel-level-2") && Page[0].Price == FWarCost{300, 0, 0, 100} && Page[1].Face() == Page[1].Id);
	const FWarButton* Messenger = Find(Page, TEXT("palace-messenger"));
	TestTrue(TEXT("a research has the picture of its race"), Messenger && Messenger->Face() == TEXT("dwarves/palace-messenger"));
	for (const FName Upgrade : {FName(TEXT("citadel")), FName(TEXT("palace-messenger"))})
	{
		Base->Queue.AddDefaulted_GetRef().What = Upgrade;
	}
	const TArray<FWarSlot> Waiting = WarHud::Panel(*Test.Match, 1, {Base}).Queue;
	TestTrue(TEXT("and the same ones in the queue"), Waiting.Num() == 2 && Waiting[0].Face() == TEXT("dwarves/citadel-level-2") && Waiting[1].Face() == TEXT("dwarves/palace-messenger"));
	Base->Queue.Reset();
	Base->Level = Base->Plan().Levels.Num();
	TestNull(TEXT("above the last there is none"), Find(WarHud::Products(*Test.Match, *Base), TEXT("upgrade")));
	TestTrue(TEXT("short names for small places"), WarHud::ShortName(TEXT("Dwarven Smith")) == TEXT("Smith") && WarHud::ShortName(TEXT("Dwarf Infantry")) == TEXT("Infantry") && WarHud::ShortName(TEXT("Dwarf")) == TEXT("Dwarf"));
	return true;
}

WAR_TEST(FWarHudHeroTest, "Hud.Hero")
bool FWarHudHeroTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
	Heroes.Open(1, TEXT("dwarf-hero"), FString());
	Heroes.Learn(80); // the first experience of level 5; level 6 begins at 120
	UWarUnit* Unit = Test.Match->SpawnUnit(TEXT("dwarf-hero"), 1, FVector::ZeroVector, 0.f, Heroes.Own());
	Unit->Hurt(10.f, nullptr);
	FWarHeroPanel Hero = WarHud::Hero(*Test.Match, *Unit);
	TestTrue(TEXT("who he is"), Hero.Name == TEXT("Dwarf Hero") && Hero.Level == 5 && Hero.Title == TEXT("Level 5") && !Hero.bFallen);
	TestTrue(TEXT("his hits"), Hero.Hits == Unit->Hits && Hero.MaxHits == Unit->MaxHits && Hero.Hits < Hero.MaxHits);
	TestTrue(TEXT("a level just begun"), Hero.Experience == TEXT("80 / 120 experience") && Hero.Part == 0.f);
	TestTrue(TEXT("his points"), Hero.Points == Heroes.Own()->Points && Hero.Points > 0);
	TestTrue(TEXT("four values, four attributes and ten skills"), Hero.Lines.Num() == 4 && Hero.Attributes.Num() == 4 && Hero.Skills.Num() == 10);
	TestTrue(TEXT("those of his sheet"), Hero.Attributes[0].Key == TEXT("Strength") && Hero.Attributes[0].Value == FString::FromInt(Unit->UnitType().Attributes[0])
		&& Hero.Skills[5].Key == TEXT("Command") && Hero.Skills[5].Value == FString::FromInt(Unit->UnitType().Skill(EWarSkill::Command)));
	TestTrue(TEXT("his mana: 20 at most with Magery 10, and a point for each level to begin with"), Hero.MaxMana == 20.f && FMath::FloorToInt32(Hero.Mana) == 5);
	Heroes.Choose(TEXT("warrior"));
	Unit->SetLearned(*Heroes.Own());
	TestEqual(TEXT("with a profession"), WarHud::Hero(*Test.Match, *Unit).Title, FString(TEXT("Warrior, level 5")));
	return true;
}

WAR_TEST(FWarHudResearchTest, "Hud.Research")
bool FWarHudResearchTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	UWarUnit* Infantry = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* Crossbow = Test.Unit(TEXT("dwarf-crossbow"), 1, 400.f, 0.f);
	UWarUnit* Enemy = Test.Unit(TEXT("dwarf-infantry"), 2, 9000.f, 9000.f);
	const auto Is = [&](const UWarUnit* Unit, const TCHAR* Line) { return Value(WarHud::Panel(*Test.Match, 1, {const_cast<UWarUnit*>(Unit)}), Line); };
	TestEqual(TEXT("its armor: piercing, slashing, crushing, fire, magic"), Is(Infantry, TEXT("Armor")), FString(TEXT("P2 S2 C2 F2 M4")));
	TestEqual(TEXT("a short view, in cells"), Is(Infantry, TEXT("View")), FString(TEXT("7")));

	// Researched in the buildings, to the end.
	const auto Finish = [&](FName Type, FName What, float Y)
	{
		UWarBuilding* Building = Test.Building(Type, 1, 5000.f, Y);
		FWarWork Work;
		Work.What = What;
		Work.Seconds = Work.Done = 1.f;
		Building->Queue = {Work};
		Test.Run(0.5f);
		TestTrue(What.ToString() + TEXT(" is known"), Test.Match->Side(1)->Known.Contains(What));
	};
	Finish(TEXT("foundry"), TEXT("weaponsmith-1"), 0.f);
	Finish(TEXT("foundry"), TEXT("armorer-1"), 3000.f);
	Finish(TEXT("workshop"), TEXT("fletcher"), 6000.f);
	Finish(TEXT("workshop"), TEXT("bowyer"), 9000.f);
	const UWarUnit* Born = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 800.f);
	const UWarUnit* Shooter = Test.Unit(TEXT("dwarf-crossbow"), 1, 400.f, 800.f);
	for (const UWarUnit* Each : {const_cast<const UWarUnit*>(Infantry), Born})
	{
		TestEqual(TEXT("damage by hand"), Is(Each, TEXT("Damage")), FString(TEXT("10 +5 slashing")));
		TestEqual(TEXT("armor"), Is(Each, TEXT("Armor")), FString(TEXT("P2 S2 C2 F2 M4 +1")));
	}
	for (const UWarUnit* Each : {const_cast<const UWarUnit*>(Crossbow), Shooter})
	{
		TestEqual(TEXT("damage of a bolt"), Is(Each, TEXT("Damage")), FString(TEXT("15 +5 piercing")));
		TestEqual(TEXT("range"), Is(Each, TEXT("Range")), FString(TEXT("10 +2")));
	}
	TestEqual(TEXT("not the enemy's"), Is(Enemy, TEXT("Damage")), FString(TEXT("10 slashing")));

	// The card that trains one says what it will be.
	UWarBuilding* Armory = Test.Building(TEXT("armory"), 1, -5000.f, 0.f);
	const TArray<FWarButton> Cards = WarHud::Products(*Test.Match, *Armory);
	const FWarButton* Card = Find(Cards, TEXT("dwarf-infantry"));
	TestTrue(TEXT("on its card too"), Card && Card->Text.StartsWith(TEXT("Combat 5, hits 80, speed 4, damage 10 +5.")));

	// What is not research stands in the same number.
	Test.World->GetSubsystem<UWarExperience>()->Give(*Infantry, 5);
	TestEqual(TEXT("a level is its own"), Is(Infantry, TEXT("Combat")), FString(TEXT("7")));
	UWarUnit* Wolfrider = Test.Unit(TEXT("wolfrider"), 1, -400.f, 0.f);
	UWarUnit* Harpy = Test.Unit(TEXT("harpy"), 1, -800.f, 0.f);
	Test.Match->Side(1)->Known.Append({TEXT("wolfpack-1"), TEXT("harpy-hag"), TEXT("eagle-eye-1")});
	TestEqual(TEXT("Combat by research"), Is(Harpy, TEXT("Combat")), FString(TEXT("8 +3")));
	TestEqual(TEXT("View 7 is 10 cells, 9 is 13"), Is(Wolfrider, TEXT("View")), FString(TEXT("10 +3")));
	UWarUnit* Wolf = Test.Unit(TEXT("wolfrider"), 1, -400.f, 800.f);
	TestEqual(TEXT("Speed by research"), Is(Wolf, TEXT("Speed")), FString(TEXT("15 +2")));

	// The hero: Morale reaches those around him, and grows by research.
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 400.f);
	const auto Morale = [&]
	{
		const FWarHeroPanel Plate = WarHud::Hero(*Test.Match, *Hero);
		const auto* Found = Plate.Skills.FindByPredicate([](const auto& Each) { return Each.Key == TEXT("Morale"); });
		return Found ? Found->Value : FString();
	};
	const FString Own = FString::FromInt(Hero->UnitType().Skill(EWarSkill::Morale));
	TestEqual(TEXT("his own Morale"), Morale(), Own);
	Test.Run(1.f);
	TestTrue(TEXT("units near him fight better: ") + Is(Born, TEXT("Combat")), Is(Born, TEXT("Combat")).StartsWith(TEXT("5 +")));
	Test.Match->Side(1)->Known.Add(TEXT("morale-1"));
	Test.Run(1.f);
	const FString Near = Is(Born, TEXT("Combat"));
	Hero->GetOwner()->SetActorLocation(FVector(-15000.f, -15000.f, Hero->GetOwner()->GetActorLocation().Z));
	const bool bGone = Test.Until([&] { return FCString::Atoi(*Is(Born, TEXT("Combat")).RightChop(3)) < FCString::Atoi(*Near.RightChop(3)); }, 60.f) >= 0.f;
	TestTrue(TEXT("less when he is far: ") + Near + TEXT(", then ") + Is(Born, TEXT("Combat")), bGone);
	TestEqual(TEXT("and with the research"), Morale(), Own + TEXT(" +2"));
	return true;
}

WAR_TEST(FWarHudPanelTest, "Hud.Panel")
bool FWarHudPanelTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	UWarUnit* A = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* B = Test.Unit(TEXT("dwarf-infantry"), 1, 200.f, 0.f);
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 400.f, 0.f);
	UWarUnit* Enemy = Test.Unit(TEXT("griffon"), 2, 800.f, 0.f);

	TestTrue(TEXT("nothing"), WarHud::Panel(*Test.Match, 1, {}).Kind == FWarPanel::EKind::None);
	A->Hurt(30.f, nullptr);
	FWarPanel Panel = WarHud::Panel(*Test.Match, 1, {A});
	TestTrue(TEXT("one unit"), Panel.Kind == FWarPanel::EKind::Unit && Panel.Title == TEXT("Dwarf Infantry") && Panel.bOwn);
	TestTrue(TEXT("its values"), Value(Panel, TEXT("Combat")) == TEXT("5") && Value(Panel, TEXT("Hits")) == TEXT("50 / 80")
		&& Value(Panel, TEXT("Speed")) == TEXT("4") && Value(Panel, TEXT("Damage")) == TEXT("10 slashing") && Value(Panel, TEXT("Attitude")) == TEXT("Standard"));
	TestEqual(TEXT("under its name"), Panel.Subtitle(), FString(TEXT("Level 1 (0 / 5), Standard")));
	TestTrue(TEXT("and beside its picture only what is not said yet"), FString::JoinBy(Panel.Rows(), TEXT(" "), [](const auto& Each) { return Each.Key; }) == TEXT("Combat Speed Damage Armor View"));
	TestEqual(TEXT("it stands"), Panel.Doing, FString(TEXT("Idle")));
	TestEqual(TEXT("its level, and the points to the next"), Value(Panel, TEXT("Level")), FString(TEXT("1 (0 / 5)")));
	Test.World->GetSubsystem<UWarExperience>()->Give(*B, 5);
	const FWarPanel Better = WarHud::Panel(*Test.Match, 1, {B});
	TestTrue(TEXT("with what it gave"), Value(Better, TEXT("Level")) == TEXT("2 (5 / 10)") && Value(Better, TEXT("Combat")) == TEXT("7") && Value(Better, TEXT("Speed")) == TEXT("5"));
	B->Hits = B->MaxHits = 80.f;
	FWarOrder Move;
	Move.Place = FVector(3000.f, 0.f, 0.f);
	Test.Match->Order(1, {A}, Move, false);
	Test.Match->Order(1, {A}, Move, true);
	TestEqual(TEXT("it walks, and more waits"), WarHud::Panel(*Test.Match, 1, {A}).Doing, FString(TEXT("Moving, then 1 more")));

	Panel = WarHud::Panel(*Test.Match, 1, {Smith, A, B});
	TestTrue(TEXT("a group"), Panel.Kind == FWarPanel::EKind::Group && Panel.Title == TEXT("3 units"));
	if (TestEqual(TEXT("by type"), Panel.Tiles.Num(), 2))
	{
		TestTrue(TEXT("the most first"), Panel.Tiles[0].Type == TEXT("dwarf-infantry") && Panel.Tiles[0].Count == 2 && Panel.Tiles[0].Hits == 130.f);
	}
	Panel = WarHud::Panel(*Test.Match, 1, {Enemy});
	TestTrue(TEXT("the enemy can be read, not its orders"), Panel.bEnemy && Panel.Doing.IsEmpty() && Value(Panel, TEXT("Combat")) == TEXT("10"));

	UWarBuilding* Works = Test.Building(TEXT("foundry"), 1, 3000.f, 0.f, 0.45f);
	Panel = WarHud::Panel(*Test.Match, 1, {Works});
	TestTrue(TEXT("a site grows"), Panel.Kind == FWarPanel::EKind::Building && Panel.Doing == TEXT("Waits for a builder, 45%") && FMath::IsNearlyEqual(Panel.Part, 0.45f));
	Works->Builder = Smith;
	TestEqual(TEXT("with a builder"), WarHud::Panel(*Test.Match, 1, {Works}).Doing, FString(TEXT("Being built, 45%")));
	Works->Builder = nullptr;
	Works->Built = 1.f;
	Works->Repeats = {TEXT("dwarven-smith")};
	TestEqual(TEXT("what repeats"), Value(WarHud::Panel(*Test.Match, 1, {Works}), TEXT("Repeats")), FString(TEXT("Dwarven Smith")));
	FWarWork Work;
	Work.What = TEXT("dwarven-smith");
	Work.Seconds = 40.f;
	Work.Done = 10.f;
	Works->Queue = {Work, Work};
	Panel = WarHud::Panel(*Test.Match, 1, {Works});
	TestEqual(TEXT("a queue"), Panel.Queue.Num(), 2);
	TestTrue(TEXT("a quarter done, 30 s to go"), Panel.Part == 0.25f && Panel.Doing == TEXT("Dwarven Smith, 0:30"));
	TestTrue(TEXT("may be razed"), Panel.bCanDestroy);

	UWarBuilding* Tower = Test.Building(TEXT("tower"), 1, 9000.f, 0.f);
	Panel = WarHud::Panel(*Test.Match, 1, {Tower});
	TestTrue(TEXT("a tower fights: its values"), Value(Panel, TEXT("Combat")) == TEXT("13") && Value(Panel, TEXT("Speed")) == TEXT("1")
		&& Value(Panel, TEXT("Damage")) == TEXT("30 piercing") && Value(Panel, TEXT("Range")) == TEXT("12") && Panel.Crew.IsEmpty());
	Tower->Crew = {A, Test.Unit(TEXT("runelord"), 1, 9000.f, 800.f)};
	Panel = WarHud::Panel(*Test.Match, 1, {Tower});
	TestTrue(TEXT("and what those inside add"), Value(Panel, TEXT("Combat")) == TEXT("13 +3") && Value(Panel, TEXT("Speed")) == TEXT("1 +1")
		&& Value(Panel, TEXT("Damage")) == TEXT("30 +20 fire") && Value(Panel, TEXT("Range")) == TEXT("12 +1"));
	TestTrue(TEXT("armor and view of a tower"), Value(Panel, TEXT("Armor")).StartsWith(TEXT("P")) && Value(Panel, TEXT("View")) != TEXT("(no such line)"));
	TestTrue(TEXT("who they are, with their hits"), Panel.Crew.Num() == 2 && Panel.Crew[0].What == TEXT("dwarf-infantry") && Panel.Crew[0].Part == 50.f / 80.f && Panel.Crew[1].Part == 1.f);
	const FWarPanel Theirs = WarHud::Panel(*Test.Match, 2, {Tower});
	TestTrue(TEXT("the enemy does not learn who is inside"), Theirs.Crew.IsEmpty() && Value(Theirs, TEXT("Combat")) == TEXT("(no such line)"));
	Tower->Crew.Reset();

	UWarMine* Mine = Test.Mine(EWarResource::Metal, 2, War::Neutral, 6000.f, 0.f);
	Mine->Stock = 7500;
	Mine->Workers = 2;
	Panel = WarHud::Panel(*Test.Match, 1, {Mine});
	TestTrue(TEXT("a mine"), Panel.Kind == FWarPanel::EKind::Mine && Panel.Title == TEXT("Ore Mine") && !Panel.bCanDestroy);
	TestTrue(TEXT("its level, stock, places and owner"), Value(Panel, TEXT("Level")) == TEXT("2") && Value(Panel, TEXT("Left")) == TEXT("7500 metal")
		&& Value(Panel, TEXT("Workers")) == TEXT("2 of 8") && Value(Panel, TEXT("Owner")) == TEXT("Nobody"));
	TestEqual(TEXT("whose it is under its name"), Panel.Subtitle(), FString(TEXT("Nobody, Level 2")));
	Mine->Stock = 0;
	TestEqual(TEXT("dry"), Value(WarHud::Panel(*Test.Match, 1, {Mine}), TEXT("Left")), FString(TEXT("Run dry")));
	Mine->Ruined = 200.f;
	TestEqual(TEXT("razed"), WarHud::Panel(*Test.Match, 1, {Mine}).Doing, FString(TEXT("In ruins, back in 3:20")));
	return true;
}

WAR_TEST(FWarHudStancesTest, "Hud.Stances")
bool FWarHudStancesTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	UWarUnit* A = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 300.f, 0.f);
	UWarUnit* Lord = Test.Unit(TEXT("runelord"), 1, 600.f, 0.f);
	TestTrue(TEXT("one of a unit"), WarHud::Panel(*Test.Match, 1, {A}).Stance == EWarStance::Standard);
	TestFalse(TEXT("none for a mixed group"), WarHud::Panel(*Test.Match, 1, {A, Smith}).Stance.IsSet());
	TestTrue(TEXT("a builder is a coward"), WarHud::Panel(*Test.Match, 1, {Smith}).Stance == EWarStance::Cowardly);
	const TArray<FWarButton> Cards = WarHud::Stances({A});
	TestTrue(TEXT("eight to choose, the present one marked"), Cards.Num() == 8 && Find(Cards, TEXT("Standard"))->bOn && !Find(Cards, TEXT("Scout"))->bOn);
	TestEqual(TEXT("in words"), Find(Cards, TEXT("StandGround"))->Name, FString(TEXT("Stand Ground")));

	const TArray<FWarButton> Spells = WarHud::Spells(*Test.Match, {A, Lord});
	const FWarButton* Stones = Find(Spells, TEXT("doomstones"));
	if (TestTrue(TEXT("two spells"), Spells.Num() == 2 && Stones))
	{
		TestTrue(TEXT("their price is mana"), Stones->PriceText() == TEXT("30 mana") && Stones->Why == TEXT("Needs 10 mana more"));
	}
	UWarUnit* Red = Test.Unit(TEXT("red-mage"), 1, 900.f, 0.f);
	UWarUnit* White = Test.Unit(TEXT("white-mage"), 1, 1200.f, 0.f);
	UWarUnit* Black = Test.Unit(TEXT("black-mage"), 1, 1500.f, 0.f);
	const TArray<FWarButton> Mages = WarHud::Spells(*Test.Match, {Red, White, Black});
	TestEqual(TEXT("two for each mage"), Mages.Num(), 6);
	for (const FWarButton& Card : Mages)
	{
		TestTrue(Card.Name + TEXT(" says what it does: ") + Card.Text, Card.Text.Len() > 20 && !Card.Text.Contains(TEXT("{")) && Card.PriceText().EndsWith(TEXT(" mana")));
		TestEqual(Card.Name + TEXT(" has a key of its own"), Mages.FilterByPredicate([&](const FWarButton& Each) { return Each.Key == Card.Key; }).Num(), 1);
	}
	TestEqual(TEXT("his mana"), Value(WarHud::Panel(*Test.Match, 1, {Lord}), TEXT("Mana")), FString(TEXT("20 / 100")));
	Test.Run(22.f);
	TestTrue(TEXT("later he can"), Find(WarHud::Spells(*Test.Match, {Lord}), TEXT("doomstones"))->Why.IsEmpty());
	return true;
}

WAR_TEST(FWarHudMapTest, "Hud.Map")
bool FWarHudMapTest::RunTest(const FString&)
{
	FWarMapView View;
	View.Half = 10000.f;
	TestTrue(TEXT("the middle"), View.ToMap(FVector::ZeroVector).Equals(FVector2D(0.5, 0.5)));
	TestTrue(TEXT("-X is up"), View.ToMap(FVector(-10000.f, 0.f, 0.f)).Equals(FVector2D(0.5, 0.0)));
	TestTrue(TEXT("-Y is right"), View.ToMap(FVector(0.f, -10000.f, 0.f)).Equals(FVector2D(1.0, 0.5)));
	const FVector There(-1234.f, 5678.f, 0.f);
	TestTrue(TEXT("and back"), View.ToWorld(View.ToMap(There)).Equals(There, 0.01));

	// A dot for every body the side sees: buildings and mines first, so that units lie over them.
	FWarTestWorld Test;
	const UWarSight& Sight = *Test.World->GetSubsystem<UWarSight>();
	const UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 1000.f, 0.f);
	Test.Unit(TEXT("dwarf-infantry"), 1, 1200.f, 300.f);
	const UWarMine* Mine = Test.World->GetSubsystem<UWarEconomy>()->SpawnMine(EWarResource::Gold, 1, FVector(1500.f, 0.f, 0.f));
	Test.Run(0.5f);
	const TArray<FWarMapDot> Dots = WarHud::MapDots(*Test.Match, Sight, 1, View);
	if (TestEqual(TEXT("a dot for each of the three"), Dots.Num(), 3))
	{
		TestTrue(TEXT("the mine first, wide"), !Dots[0].bUnit && Dots[0].Wide == 7.f && Dots[0].At.Equals(View.ToMap(Mine->Place()), 0.001));
		TestTrue(TEXT("then the units"), Dots[1].bUnit && Dots[2].bUnit);
		TestTrue(TEXT("the hero where he stands, larger than the others"), Dots[1].At.Equals(View.ToMap(Hero->Place()), 0.001) && Dots[1].Wide == 6.f && Dots[2].Wide == 4.f);
		TestTrue(TEXT("in the colour of their side"), Dots[1].Colour.Equals(Test.Match->Side(1)->Colour * 1.6f));
	}
	return true;
}

WAR_TEST(FWarHudGridCellsTest, "Hud.Cells")
bool FWarHudGridCellsTest::RunTest(const FString&)
{
	const FName Eyrie(TEXT("eyrie")); // 5 x 3: .###. ##### .###.
	const TArray<FVector2D> Cells = WarHud::Cells(Eyrie, 0);
	const FBox2D Straight(Cells), Turned(WarHud::Cells(Eyrie, 2));
	TestEqual(TEXT("the shape has eleven cells"), Cells.Num(), 11);
	TestTrue(TEXT("3 rows deep along X, 5 cells wide"), Straight.GetSize().Equals(FVector2D(2.0, 4.0) * War::BuildCell()));
	TestTrue(TEXT("a quarter turn"), Turned.GetSize().Equals(FVector2D(4.0, 2.0) * War::BuildCell()));
	const FVector2D Aslant = FBox2D(WarHud::Cells(Eyrie, 1)).GetSize() / War::BuildCell();
	TestTrue(FString::Printf(TEXT("half of one: %s"), *Aslant.ToString()), Aslant.Equals(FVector2D(4.0, 4.0) / UE_DOUBLE_SQRT_2, 0.01));
	return true;
}

WAR_TEST(FWarHudRoutesTest, "Hud.Routes")
bool FWarHudRoutesTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	TestTrue(TEXT("the idle go nowhere"), WarHud::Routes(*Test.Match, {Hero}).IsEmpty());

	UWarMine* Mine = Test.World->GetSubsystem<UWarEconomy>()->SpawnMine(EWarResource::Gold, 1, FVector(6000.f, 0.f, 0.f));
	FWarOrder Go;
	Go.Place = FVector(1000.f, 0.f, 0.f);
	Test.Match->Order(1, {Hero}, Go, false);
	Test.Match->Click(1, {Hero}, Mine, Mine->Place(), true);
	FWarOrder Stay;
	Stay.Kind = EWarOrder::Hold;
	Test.Match->Order(1, {Hero}, Stay, true);
	TArray<FWarRoute> Found = WarHud::Routes(*Test.Match, {Hero});
	if (TestTrue(TEXT("a stop for every order"), Found.Num() == 1 && Found[0].Unit == Hero && Found[0].Stops.Num() == 3))
	{
		const TArray<FWarStop>& Stops = Found[0].Stops;
		TestTrue(TEXT("in their order"), Stops[0].Kind == EWarOrder::Move && Stops[1].Kind == EWarOrder::Convert && Stops[2].Kind == EWarOrder::Hold);
		TestTrue(TEXT("he goes to the place"), Stops[0].Stand.Equals(Hero->Now()->Place, 1.0));
		TestTrue(TEXT("the mark of a target is on it"), FVector::Dist2D(Stops[1].Place, Mine->Place()) < 1.f);
		TestTrue(TEXT("he converts from as far as he reaches"), FMath::IsNearlyEqual(Mine->DistanceTo(Stops[1].Stand), 2000.f, 60.f));
		TestTrue(TEXT("and stays there"), Stops[2].Stand.Equals(Stops[1].Stand, 1.0));
	}

	// Ten that go together have one way; one that goes elsewhere has its own.
	TArray<UWarUnit*> Ten;
	for (int32 Index = 0; Index < 10; ++Index) { Ten.Add(Test.Unit(TEXT("dwarf-infantry"), 1, -3000.f + Index % 5 * 150.f, Index / 5 * 150.f)); }
	Go.Place = FVector(-3000.f, 4000.f, 0.f);
	Test.Match->Order(1, Ten, Go, false);
	Go.Place = FVector(0.f, 4000.f, 0.f);
	Test.Match->Order(1, Ten, Go, true);
	Found = WarHud::Routes(*Test.Match, Ten);
	TestTrue(TEXT("a group shares a way"), Found.Num() == 1 && Found[0].Units == 10 && Found[0].Stops.Num() == 2);
	Go.Place = FVector(-8000.f, 4000.f, 0.f);
	Test.Match->Order(1, {Ten[3]}, Go, false);
	Found = WarHud::Routes(*Test.Match, Ten);
	TestTrue(TEXT("who goes elsewhere does not"), Found.Num() == 2);
	return true;
}

WAR_TEST(FWarHudGroupsTest, "Hud.Groups")
bool FWarHudGroupsTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	UWarUnit* A = Test.Unit(TEXT("griffon"), 1, 0.f, 0.f);
	UWarUnit* B = Test.Unit(TEXT("griffon"), 1, 300.f, 0.f);
	UWarUnit* C = Test.Unit(TEXT("griffon"), 1, 600.f, 0.f);
	FWarGroups Groups;
	Groups.Save(1, {A, B});
	Groups.Save(2, {B});
	TestTrue(TEXT("a unit belongs to one group"), Groups.Living(1).Num() == 1 && Groups.Living(2).Num() == 1);
	Groups.Save(1, {C}, true);
	TestEqual(TEXT("Shift adds"), Groups.Living(1).Num(), 2);
	UWarUnit* D = Test.Unit(TEXT("dwarf-infantry"), 1, 900.f, 0.f);
	D->Hurt(D->MaxHits * 0.5f, nullptr);
	Groups.Save(3, {D});
	const FWarGroupTile One = Groups.Tile(1, {C, A}), Three = Groups.Tile(3, {A, C});
	TestTrue(TEXT("its picture: what there is most of, how many, and that it is selected"), One.Type == TEXT("griffon") && One.Count == 2 && One.Part == 1.f && One.bChosen);
	TestTrue(TEXT("another with half its hits, not selected"), Three.Type == TEXT("dwarf-infantry") && Three.Count == 1 && FMath::IsNearlyEqual(Three.Part, 0.5f, 0.02f) && !Three.bChosen);
	TestFalse(TEXT("a part of it is not the group"), Groups.Tile(1, {A}).bChosen);
	TestEqual(TEXT("an empty slot"), Groups.Tile(7, {A}).Count, 0);
	A->Hurt(1000.f, nullptr);
	TestEqual(TEXT("the dead leave"), Groups.Living(1).Num(), 1);
	Groups.Save(1, {});
	TestEqual(TEXT("saving nothing keeps it"), Groups.Living(1).Num(), 1);
	return true;
}

WAR_TEST(FWarHudNewsTest, "Hud.News")
bool FWarHudNewsTest::RunTest(const FString&)
{
	FWarMessages Messages;
	TestNull(TEXT("no news"), Messages.Cycle());
	for (int32 Index = 1; Index <= 35; ++Index)
	{
		Messages.Post({FString::FromInt(Index)});
	}
	TestTrue(TEXT("keeps 30, shows the newest"), Messages.Num() == 30 && Messages.Shown()->Text == TEXT("35"));
	TestEqual(TEXT("Space goes to the newest"), Messages.Cycle()->Text, FString(TEXT("35")));
	TestEqual(TEXT("then to older ones"), Messages.Cycle()->Text, FString(TEXT("34")));
	TestTrue(TEXT("and shows it"), Messages.Shown()->Text == TEXT("34") && Messages.Number() == 29);
	Messages.Post({TEXT("new")});
	TestEqual(TEXT("until something happens"), Messages.Shown()->Text, FString(TEXT("new")));

	FWarHudWorld Test;
	UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f);
	UWarBuilding* Site = Test.Building(TEXT("armory"), 1, 3000.f, 0.f, 0.5f);
	UWarMine* Mine = Test.Mine(EWarResource::Gold, 1, War::Neutral, 6000.f, 0.f);
	FWarWatch Watch;
	const auto News = [&]
	{
		TArray<FString> Texts;
		for (const FWarMessages::FEntry& Each : Watch.Look(*Test.Match, 1)) { Texts.Add(Each.Text); }
		return FString::Join(Texts, TEXT("; "));
	};
	TestEqual(TEXT("the first look tells nothing"), News(), FString());
	Test.Unit(TEXT("dwarven-smith"), 1, 500.f, 0.f);
	TestEqual(TEXT("a unit"), News(), FString(TEXT("Dwarven Smith ready")));
	Site->Built = 1.f;
	TestEqual(TEXT("a building"), News(), FString(TEXT("Armory finished")));
	Mine->SetSide(1);
	TestEqual(TEXT("a mine taken"), News(), FString(TEXT("Gold Mine is yours")));
	Mine->SetSide(2);
	TestEqual(TEXT("and lost"), News(), FString(TEXT("Gold Mine lost")));
	Test.Match->Side(1)->Known.Add(TEXT("fletcher"));
	TestEqual(TEXT("a research"), News(), FString(TEXT("Fletcher learned")));
	Hero->Hurt(5.f, nullptr);
	TestEqual(TEXT("an attack"), News(), FString(TEXT("Dwarf Hero is under attack")));
	Hero->Hurt(5.f, nullptr);
	TestEqual(TEXT("told once for a while"), News(), FString());
	Site->Hurt(5.f, nullptr);
	TestEqual(TEXT("but another place is news"), News(), FString(TEXT("Armory is under attack")));
	Test.Run(11.f);
	Hero->Hurt(5.f, nullptr);
	TestEqual(TEXT("and after ten seconds"), News(), FString(TEXT("Dwarf Hero is under attack")));
	UWarBuilding* Empty = Test.Building(TEXT("armory"), 1, -9000.f, 0.f, 0.5f);
	News();
	const float Before = Empty->Hits;
	Test.Run(1.f);
	TestTrue(TEXT("a site without a builder wears away, which is no attack"), Empty->Hits < Before && News().IsEmpty());
	Empty->Hurt(50.f, nullptr);
	TestEqual(TEXT("a blow is"), News(), FString(TEXT("Armory is under attack")));
	Hero->Hurt(Hero->MaxHits, nullptr);
	TestEqual(TEXT("the hero dies"), News(), FString(TEXT("Dwarf Hero has fallen")));
	Test.Match->Side(2)->bLost = true;
	TestEqual(TEXT("a side is out"), News(), FString(TEXT("Side 2 has been defeated!")));
	TestTrue(TEXT("that is a victory"), WarHud::End(*Test.Match, 1) == WarHud::EEnd::Victory && WarHud::End(*Test.Match, 2) == WarHud::EEnd::Defeat);
	return true;
}

WAR_TEST(FWarHudNextTest, "Hud.Next")
bool FWarHudNextTest::RunTest(const FString&)
{
	FWarHudWorld Test;
	UWarUnit* A = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	UWarUnit* B = Test.Unit(TEXT("dwarven-smith"), 1, 300.f, 0.f);
	Test.Unit(TEXT("dwarven-smith"), 2, 600.f, 0.f);
	Test.Unit(TEXT("dwarf-infantry"), 1, 900.f, 0.f);
	TestTrue(TEXT("the first"), WarHud::Next(*Test.Match, 1, nullptr, WarHud::IsIdleBuilder) == A);
	TestTrue(TEXT("the next"), WarHud::Next(*Test.Match, 1, A, WarHud::IsIdleBuilder) == B);
	TestTrue(TEXT("round again"), WarHud::Next(*Test.Match, 1, B, WarHud::IsIdleBuilder) == A);
	FWarOrder Move;
	Move.Place = FVector(3000.f, 0.f, 0.f);
	Test.Match->Order(1, {A, B}, Move, false);
	TestNull(TEXT("none is idle"), WarHud::Next(*Test.Match, 1, nullptr, WarHud::IsIdleBuilder));
	return true;
}

#endif
