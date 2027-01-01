#include "Game/Hero/WarItems.h"

#include "Game/Hero/WarHeroes.h"
#include "Game/Magic/WarMagicTest.h"
#include "Game/WarGameMode.h"

#if WITH_DEV_AUTOMATION_TESTS

// Items in the match (T731): chests, what a hero does with them, what falls with him, and the spells that make them.

namespace
{
	FWarItem Plain(FName Kind, FName Power = TEXT("combat"), int32 Value = 1)
	{
		FWarItem Made;
		Made.Kind = Kind;
		Made.Name = Kind.ToString();
		Made.Powers[0] = Power;
		Made.Values[0] = Value;
		return Made;
	}

	struct FItemWorld : FMagicWorld
	{
		UWarItems& Items = *World->GetSubsystem<UWarItems>();
		UWarHeroes& Heroes = *World->GetSubsystem<UWarHeroes>();
		TArray<int32> Shown;

		FItemWorld()
		{
			Heroes.Open(1, TEXT("dwarf-hero"), FString());
			Items.OnShow.AddLambda([this](int32 Side) { Shown.Add(Side); });
		}

		FString Ask(const TCHAR* What, int32 Number, int32 Side = 1)
		{
			FWarCommand Command;
			Command.Verb = TEXT("item");
			Command.What = What;
			Command.Number = Number;
			return Match->Command(Side, Command);
		}
	};
}

WAR_TEST(FWarItemsChestTest, "Hero.Items.Chest")
bool FWarItemsChestTest::RunTest(const FString&)
{
	FItemWorld Test;
	TWeakObjectPtr<UWarUnit> Hero = Test.Hero(FMagicWorld::Learned(TEXT("fighter")));
	Test.Items.Lay(FVector(3000.f, 0.f, 0.f), {Plain(TEXT("sword")), Plain(TEXT("staff"), TEXT("magery")), Plain(TEXT("ring"))});
	if (!TestTrue(TEXT("one chest with three"), Test.Items.Chests().Num() == 1 && Test.Items.Chests()[0].Items.Num() == 3 && Test.Items.Chests()[0].Look.IsValid())) { return false; }
	Test.Run(0.5f);
	TestTrue(TEXT("from afar he reaches nothing"), !Test.Items.Beside(1) && Test.Shown.IsEmpty() && !Test.Ask(TEXT("take"), 0).IsEmpty());
	UWarUnit* Smith = Test.Unit(TEXT("dwarf-infantry"), 1, 3000.f, 100.f);
	Test.Run(0.5f);
	TestTrue(TEXT("nobody but a hero opens it"), !Test.Items.Beside(1) && Test.Shown.IsEmpty());
	FWarOrder Go;
	Go.Kind = EWarOrder::Move;
	Go.Place = FVector(3000.f, 0.f, 0.f);
	Hero->Give(Go);
	TestTrue(TEXT("he walks there"), Test.Until([&] { return Test.Items.Beside(1) != nullptr; }, 30.f) >= 0.f);
	TestTrue(TEXT("one cell away is near enough"), FVector::Dist2D(Hero->Place(), FVector(3000.f, 0.f, 0.f)) < 3.f * War::Cell);
	Test.Run(2.f);
	TestTrue(TEXT("and it is shown, once"), Test.Shown == TArray<int32>({1}));

	TestEqual(TEXT("he takes the sword"), Test.Ask(TEXT("take"), 0), FString());
	TestTrue(TEXT("and wears it, as his hand is free"), Hero->Learned().Items.At(2).Kind == TEXT("sword") && Test.Items.Beside(1)->Items.Num() == 2);
	TestEqual(TEXT("the staff"), Test.Ask(TEXT("take"), 0), FString());
	TestTrue(TEXT("goes into the backpack"), Hero->Learned().Items.At(2).Kind == TEXT("sword") && Hero->Learned().Items.At(7).Kind == TEXT("staff"));
	TestTrue(TEXT("the hero that is saved has them"), Test.Heroes.Own()->Items.At(2).Kind == TEXT("sword") && Test.Heroes.Own()->Items.At(7).Kind == TEXT("staff"));
	TestTrue(TEXT("there is no third"), !Test.Ask(TEXT("take"), 1).IsEmpty() && !Test.Ask(TEXT("take"), -1).IsEmpty());
	TestTrue(TEXT("he changes them"), Test.Ask(TEXT("wear"), 7).IsEmpty() && Hero->Learned().Items.At(2).Kind == TEXT("staff") && Hero->Learned().Items.At(7).Kind == TEXT("sword"));
	TestTrue(TEXT("and takes it off"), Test.Ask(TEXT("take-off"), 2).IsEmpty() && !Hero->Learned().Items.At(2).IsThere() && Hero->Learned().Items.At(8).Kind == TEXT("staff"));
	TWeakObjectPtr<AWarChest> Look = Test.Items.Chests()[0].Look;
	TestEqual(TEXT("the ring"), Test.Ask(TEXT("take"), 0), FString());
	TestTrue(TEXT("an empty chest is gone"), Test.Items.Chests().IsEmpty() && !Look.IsValid() && !Test.Items.Beside(1));
	TestTrue(TEXT("what he drops lies in a new one"), Test.Ask(TEXT("drop"), 4).IsEmpty() && Test.Items.Chests().Num() == 1 && Test.Items.Chests()[0].Items[0].Kind == TEXT("ring") && !Hero->Learned().Items.At(4).IsThere());
	TestTrue(TEXT("the next too"), Test.Ask(TEXT("drop"), 7).IsEmpty() && Test.Items.Chests().Num() == 1 && Test.Items.Chests()[0].Items.Num() == 2);
	TestFalse(TEXT("nothing comes of an empty place"), Test.Ask(TEXT("drop"), 7).IsEmpty() || Test.Ask(TEXT("wear"), 9).IsEmpty() || Test.Ask(TEXT("take-off"), 0).IsEmpty() || Test.Ask(TEXT("drop"), 99).IsEmpty() || Test.Ask(TEXT("dance"), 0).IsEmpty());
	TestFalse(TEXT("nor for who has no hero"), Test.Ask(TEXT("take"), 0, 2).IsEmpty());

	for (int32 Place = 7; Place < 11; ++Place) { Hero->Items().Put(Place, Plain(TEXT("sword"))); }
	Hero->Items().Put(2, Plain(TEXT("sword")));
	Test.Items.Lay(Hero->Place(), {Plain(TEXT("staff"))});
	const FWarChest* Chest = Test.Items.Beside(1);
	TestEqual(TEXT("without room"), Test.Ask(TEXT("take"), Chest->Items.Num() - 1), FString(TEXT("Your backpack is full")));
	TestEqual(TEXT("nor can he take off what he wears"), Test.Ask(TEXT("take-off"), 2), FString(TEXT("Your backpack is full")));

	// A chest holds four.
	FItemWorld Other;
	TArray<FWarItem> Many;
	Many.Init(Plain(TEXT("boots")), 6);
	Other.Items.Lay(FVector::ZeroVector, Many);
	TestTrue(TEXT("six lie in two"), Other.Items.Chests().Num() == 2 && Other.Items.Chests()[0].Items.Num() == 4 && Other.Items.Chests()[1].Items.Num() == 2
		&& FVector::Dist2D(Other.Items.Chests()[0].At, Other.Items.Chests()[1].At) > 50.0);
	return true;
}

WAR_TEST(FWarItemsFallTest, "Hero.Items.Fall")
bool FWarItemsFallTest::RunTest(const FString&)
{
	for (const bool bMine : {true, false})
	{
		for (const bool bByComputer : {true, false})
		{
			FItemWorld Test;
			Test.Match->Side(1)->bComputer = !bMine;
			Test.Match->Side(2)->bComputer = bByComputer;
			FWarHero Rich = FMagicWorld::Learned(TEXT("fighter"));
			Rich.Items.Put(2, Plain(TEXT("sword")));
			for (int32 Place = 7; Place < 11; ++Place) { Rich.Items.Put(Place, Plain(TEXT("boots"))); }
			UWarUnit* Hero = Test.Hero(Rich);
			UWarUnit* Foe = Test.Hero(FMagicWorld::Learned(TEXT("fighter")), 2, 9000.f);
			Test.Heroes.Keep(1, Rich.Items);
			Hero->Hurt(100000.f, Foe);
			Test.Run(0.2f);
			const bool bDrops = bMine || !bByComputer; // not one computer for another (0x517cc0)
			TestEqual(FString::Printf(TEXT("the backpack of %s killed by %s"), bMine ? TEXT("a player") : TEXT("a computer"), bByComputer ? TEXT("a computer") : TEXT("a player")), Test.Items.Chests().Num(), bDrops ? 1 : 0);
			if (bDrops && Test.Items.Chests().Num() == 1) { TestTrue(TEXT("all four, where he fell"), Test.Items.Chests()[0].Items.Num() == 4 && Test.Items.Chests()[0].At.Size2D() < War::Cell); }
			TestTrue(TEXT("what he wore stays his, the rest is lost"), Test.Heroes.Own()->Items.At(2).IsThere() && Test.Heroes.Own()->Items.Room() == (bDrops ? 7 : INDEX_NONE));
		}
	}
	FItemWorld Test;
	UWarUnit* Poor = Test.Hero(FMagicWorld::Learned(TEXT("fighter")));
	Poor->Hurt(100000.f, nullptr);
	Test.Run(0.2f);
	TestTrue(TEXT("an empty backpack leaves no chest"), Test.Items.Chests().IsEmpty());
	return true;
}

WAR_TEST(FWarItemsTreasureTest, "Hero.Items.Treasure")
bool FWarItemsTreasureTest::RunTest(const FString&)
{
	// 1d3 - 1 treasures on a map of 128, 1d7 - 1 on one of 256; one in four is a chest of one or two.
	struct FMap { float Across; double Mean; };
	for (const FMap& Each : {FMap{128.f, 1.0 * 0.25}, FMap{256.f, 3.0 * 0.25}, FMap{64.f, 0.5 * 0.25}, FMap{32.f, 2.0 * 0.25}})
	{
		FItemWorld Test;
		constexpr int32 Maps = 600;
		for (int32 Map = 0; Map < Maps; ++Map) { Test.Items.Scatter(Each.Across); }
		int32 Count = 0, Most = 0;
		double Far = 0.0;
		for (const FWarChest& Chest : Test.Items.Chests())
		{
			Count += Chest.Items.Num();
			Most = FMath::Max(Most, Chest.Items.Num());
			Far = FMath::Max3(Far, FMath::Abs(Chest.At.X), FMath::Abs(Chest.At.Y));
		}
		const double Mean = double(Count) / Maps / 1.5; // they may share a chest
		TestTrue(FString::Printf(TEXT("%.0f cells: %.3f chests, not %.3f"), Each.Across, Mean, Each.Mean), FMath::Abs(Mean - Each.Mean) < 0.12);
		TestTrue(TEXT("on the map, and nowhere more than four"), Far <= Each.Across * War::Cell / 2.0 && Most <= 4);
	}
	// 0, 0, 1, 1, 1, 1, 1, 2, 2, 3 for the hero of a computer, never worn.
	FItemWorld Test;
	int32 Of[5] = {};
	for (int32 Try = 0; Try < 4000; ++Try)
	{
		FWarHero Rival = FMagicWorld::Learned(TEXT("fighter"), 10);
		Test.Items.Equip(Rival);
		int32 Count = 0;
		for (int32 Place = 0; Place < 11; ++Place)
		{
			Count += Rival.Items.At(Place).IsThere();
			if (Place < 7 && Rival.Items.At(Place).IsThere()) { AddError(TEXT("he wears one")); }
		}
		++Of[FMath::Min(Count, 4)];
	}
	TestTrue(FString::Printf(TEXT("a computer: 20, 50, 20 and 10 in 100: %d %d %d %d"), Of[0], Of[1], Of[2], Of[3]), FMath::Abs(Of[0] - 800) < 120 && FMath::Abs(Of[1] - 2000) < 150 && FMath::Abs(Of[2] - 800) < 120 && FMath::Abs(Of[3] - 400) < 100 && !Of[4]);
	int32 Rich = 0;
	for (int32 Seed = 1; Seed <= 12; ++Seed)
	{
		FItemWorld Match;
		Match.Match->Dice.Initialize(Seed);
		AWarGameMode::Found(*Match.Match, 1, FVector::ZeroVector, false);
		AWarGameMode::Found(*Match.Match, 2, FVector(9000.f, 0.f, 0.f), true);
		TestTrue(TEXT("the player begins with his own"), Match.Match->Hero(1)->Learned().Items.IsEmpty());
		Rich += !Match.Match->Hero(2)->Learned().Items.IsEmpty();
	}
	TestTrue(FString::Printf(TEXT("most computers begin a match with some: %d of 12"), Rich), Rich >= 6);
	// An artifact a hero of the match holds does not come again.
	FWarHero Full = FMagicWorld::Learned(TEXT("fighter"));
	for (const FWarTable* Table = FWarCatalog::Get().Table(TEXT("hero-items"), TEXT("artifacts")); const TArray<FString>& Row : Table->Rows) { Full.Items.Places.Add(WarItems::Artifact(FName(*Row[0]))); }
	FItemWorld Held;
	Held.Hero(Full);
	bool bAgain = false;
	for (int32 Try = 0; Try < 4000; ++Try)
	{
		FWarHero Rival = FMagicWorld::Learned(TEXT("fighter"), 40);
		Held.Items.Equip(Rival);
		for (const FWarItem& Each : Rival.Items.Places) { bAgain |= !Each.Artifact.IsNone(); }
	}
	TestFalse(TEXT("no artifact twice"), bAgain);
	return true;
}

WAR_TEST(FWarItemsSpellsTest, "Hero.Items.Spells")
bool FWarItemsSpellsTest::RunTest(const FString&)
{
	// What the bonuses add up to, normal, with Mastery and with Grand Mastery (0x564860).
	struct FCase { const TCHAR* Spell; const TCHAR* Sphere; int32 Total[3]; int32 Mana; };
	for (const FCase& Each : {FCase{TEXT("lesser-item"), TEXT("alchemy"), {1, 2, 3}, 12}, FCase{TEXT("minor-item"), TEXT("alchemy"), {3, 4, 5}, 24}, FCase{TEXT("major-item"), TEXT("alchemy"), {5, 6, 7}, 40},
		FCase{TEXT("create-artifact"), TEXT("alchemy"), {7, 8, 9}, 70}, FCase{TEXT("rune-item"), TEXT("rune"), {5, 6, 7}, 40}})
	{
		const FWarSpell* Spell = WarMagic::Find(Each.Spell);
		if (!TestTrue(FString::Printf(TEXT("%s can be learned"), Each.Spell), Spell && Spell->Works())) { continue; }
		for (int32 Degree = 0; Degree < 3; ++Degree)
		{
			FItemWorld Test;
			UWarUnit* Hero = Test.Hero(FMagicWorld::Master(Each.Sphere, Degree));
			Test.Cast(*Hero, Each.Spell);
			const FWarOfferedItems* Offer = Test.Items.Offered(1);
			if (!TestTrue(TEXT("he may choose from four"), Offer && Offer->Items.Num() == 4 && Test.Shown == TArray<int32>({1}))) { continue; }
			for (const FWarItem& One : Offer->Items) { TestEqual(FString::Printf(TEXT("%s, degree %d: %s"), Each.Spell, Degree, *One.Says()), One.Total(), Each.Total[Degree]); }
			TestTrue(TEXT("the mana is gone, and nothing lies there yet"), FMath::IsNearlyEqual(Test.Combat.MostMana(*Hero) - Test.Combat.Mana(*Hero), float(Each.Mana), 1.f) && Test.Items.Chests().IsEmpty());
			const FString Third = Offer->Items[2].Name;
			TestFalse(TEXT("there is no fifth"), Test.Ask(TEXT("choose"), 4).IsEmpty());
			TestTrue(TEXT("the third"), Test.Ask(TEXT("choose"), 2).IsEmpty() && !Test.Items.Offered(1));
			TestTrue(TEXT("lies in a chest at his feet"), Test.Items.Beside(1) && Test.Items.Beside(1)->Items.Num() == 1 && Test.Items.Beside(1)->Items[0].Name == Third);
			TestFalse(TEXT("once"), Test.Ask(TEXT("choose"), 1).IsEmpty());
		}
	}
	FItemWorld Test;
	UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("alchemy")));
	Test.Cast(*Hero, TEXT("lesser-item"));
	const float Mana = Test.Combat.Mana(*Hero);
	const FString First = Test.Items.Offered(1)->Items[0].Name;
	Test.Cast(*Hero, TEXT("lesser-item"));
	TestTrue(TEXT("he makes no other before he has chosen"), Test.Items.Offered(1)->Items[0].Name == First && Test.Combat.Mana(*Hero) >= Mana);
	Hero->Give(FWarOrder());
	TestTrue(TEXT("he may want none of them"), Test.Ask(TEXT("refuse"), 0).IsEmpty() && !Test.Items.Offered(1) && Test.Items.Chests().IsEmpty());
	TestTrue(TEXT("and has his mana again"), FMath::IsNearlyEqual(Test.Combat.Mana(*Hero), Test.Combat.MostMana(*Hero), 0.5f));
	TestFalse(TEXT("once"), Test.Ask(TEXT("refuse"), 0).IsEmpty());
	Test.Cast(*Hero, TEXT("lesser-item"));
	Hero->Hurt(1000000.f, nullptr);
	Test.Run(0.2f);
	TestTrue(TEXT("his death ends the choice"), !Test.Items.Offered(1));
	return true;
}

#endif
