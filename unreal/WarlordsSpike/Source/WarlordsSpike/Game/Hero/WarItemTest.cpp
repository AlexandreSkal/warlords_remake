#include "Game/Hero/WarItem.h"

#include "Game/Tests/WarTestWorld.h"

#if WITH_DEV_AUTOMATION_TESTS

// The items of the heroes as plain rules. Numbers and words are those of the program of WBC2 (sources in content/mechanics/hero-items.json).

namespace
{
	FWarItem Item(FName Kind, FName Power, int32 Value, FName Second = NAME_None, int32 SecondValue = 0)
	{
		FWarItem Made;
		Made.Kind = Kind;
		Made.Powers[0] = Power;
		Made.Values[0] = Value;
		Made.Powers[1] = Second;
		Made.Values[1] = SecondValue;
		return Made;
	}
}

WAR_TEST(FWarItemsWornTest, "Hero.Items.Worn")
bool FWarItemsWornTest::RunTest(const FString&)
{
	FWarHeroItems His;
	TestTrue(TEXT("nothing at first"), His.IsEmpty() && His.Bonus(EWarSkill::Combat) == 0 && !His.At(3).IsThere() && His.Room() == 7);
	struct FCase { const TCHAR* Kind; int32 Place; const TCHAR* Name; };
	for (const FCase& Each : {FCase{TEXT("helm"), 0, TEXT("Head")}, FCase{TEXT("crown"), 0, TEXT("Head")}, FCase{TEXT("armor"), 1, TEXT("Body")}, FCase{TEXT("necklace"), 1, TEXT("Body")},
		FCase{TEXT("sword"), 2, TEXT("Weapon")}, FCase{TEXT("staff"), 2, TEXT("Weapon")}, FCase{TEXT("shield"), 3, TEXT("Other hand")}, FCase{TEXT("banner"), 3, TEXT("Other hand")},
		FCase{TEXT("ring"), 4, TEXT("Ring")}, FCase{TEXT("boots"), 6, TEXT("Boots")}})
	{
		TestEqual(FString(TEXT("the place of a ")) + Each.Kind, His.PlaceFor(Item(Each.Kind, TEXT("combat"), 1)), Each.Place);
		TestEqual(FString(TEXT("and its name for a ")) + Each.Kind, WarItems::PlaceName(Each.Place), FString(Each.Name));
	}
	TestEqual(TEXT("the others are the backpack"), WarItems::PlaceName(7), FString(TEXT("Backpack")));

	His.Put(7, Item(TEXT("sword"), TEXT("combat"), 3, TEXT("morale"), -2));
	TestTrue(TEXT("in the backpack it counts for nothing"), His.Bonus(EWarSkill::Combat) == 0 && His.Room() == 8);
	TestTrue(TEXT("worn it does"), His.Wear(7) && His.Bonus(EWarSkill::Combat) == 3 && His.Bonus(EWarSkill::Morale) == -2 && His.Bonus(EWarSkill::Speed) == 0 && His.Room() == 7);
	His.Put(7, Item(TEXT("staff"), TEXT("combat"), 1));
	TestTrue(TEXT("one weapon at a time: they change places"), His.Wear(7) && His.Bonus(EWarSkill::Combat) == 1 && His.At(7).Kind == TEXT("sword") && His.At(2).Kind == TEXT("staff"));
	TestTrue(TEXT("taken off it goes into the backpack"), His.TakeOff(2) && !His.At(2).IsThere() && His.At(8).Kind == TEXT("staff") && His.Bonus(EWarSkill::Combat) == 0);
	for (int32 Ring = 1; Ring <= 2; ++Ring)
	{
		His.Put(9, Item(TEXT("ring"), TEXT("combat"), Ring));
		TestTrue(TEXT("a ring for each hand"), His.Wear(9) && His.At(3 + Ring).IsThere());
	}
	TestEqual(TEXT("both count"), His.Bonus(EWarSkill::Combat), 3);
	His.Put(9, Item(TEXT("ring"), TEXT("combat"), 5));
	TestTrue(TEXT("a third takes the place of the first"), His.Wear(9) && His.Bonus(EWarSkill::Combat) == 7 && His.At(9).Values[0] == 1);
	His.Put(10, Item(TEXT("boots"), TEXT("speed"), 1));
	TestTrue(TEXT("four fill the backpack"), His.Room() == INDEX_NONE && !His.TakeOff(4) && His.At(4).IsThere());
	TestTrue(TEXT("nothing is worn from an empty place or from the body"), !FWarHeroItems().Wear(7) && !His.Wear(4) && !His.TakeOff(7));
	TestTrue(TEXT("a boot is no helm"), !WarItems::Fits(His.At(10), 0) && WarItems::Fits(His.At(10), 6) && WarItems::Fits(His.At(10), 8));
	TestEqual(TEXT("in words"), Item(TEXT("sword"), TEXT("combat"), 3, TEXT("morale"), -2).Says(), FString(TEXT("Combat +3, Morale -2")));
	return true;
}

WAR_TEST(FWarItemsSetsTest, "Hero.Items.Sets")
bool FWarItemsSetsTest::RunTest(const FString&)
{
	struct FCase { const TCHAR* Set[3]; const TCHAR* Gives; double Amount; };
	// The text of Item.cfg and 0x4082f0.
	for (const FCase& Each : {
		FCase{{TEXT("sirians-greatsword"), TEXT("sirians-shield"), TEXT("sirians-breastplate")}, TEXT("experience"), 2},
		FCase{{TEXT("flamestaff"), TEXT("flametorc"), TEXT("flamecrown")}, TEXT("immune-fire"), 9},
		FCase{{TEXT("iceblade"), TEXT("iceshield"), TEXT("icehelm")}, TEXT("immune-magic"), 9},
		FCase{{TEXT("snakeblade"), TEXT("snakeskin-boots"), TEXT("snakestone-gem")}, TEXT("assassin"), 10},
		FCase{{TEXT("dwarven-shortblade"), TEXT("dwarven-emblem"), TEXT("dwarven-mail")}, TEXT("garrison"), 3},
		FCase{{TEXT("staff-of-elvenkind"), TEXT("boots-of-elvenkind"), TEXT("crown-of-elvenkind")}, TEXT("mana-level"), 3},
		FCase{{TEXT("vampiric-blade"), TEXT("vampiric-standard"), TEXT("vampiric-medallion")}, TEXT("drain"), 0.3334},
		FCase{{TEXT("elcors-wand"), TEXT("elcors-amulet"), TEXT("elcors-standard")}, TEXT("recovery-level"), 3}})
	{
		FWarHeroItems His;
		for (int32 Index = 0; Index < 3; ++Index)
		{
			const FWarItem One = WarItems::Artifact(Each.Set[Index]);
			TestTrue(FString::Printf(TEXT("%s: 6 in one skill"), Each.Set[Index]), One.IsThere() && One.Total() == 6 && !One.Name.IsEmpty());
			TestEqual(FString::Printf(TEXT("%s: %d of three give nothing more"), Each.Gives, Index), His.Gift(Each.Gives), 0.0);
			TestFalse(TEXT("they can be worn together"), His.At(His.PlaceFor(One)).IsThere());
			His.Put(His.PlaceFor(One), One);
		}
		TestEqual(FString::Printf(TEXT("%s: the whole set"), Each.Gives), His.Gift(Each.Gives), Each.Amount);
		His.Put(7, His.TakeOut(2));
		TestEqual(TEXT("not when one is in the backpack"), His.Gift(Each.Gives), 0.0);
	}
	const FWarItem Sword = WarItems::Artifact(TEXT("sirians-greatsword"));
	TestTrue(TEXT("Sirian's Greatsword: Combat +6"), Sword.Name == TEXT("Sirian's Greatsword") && Sword.Kind == TEXT("sword") && Sword.Says() == TEXT("Combat +6"));
	TestFalse(TEXT("no such artifact"), WarItems::Artifact(TEXT("sirians-socks")).IsThere());
	// 0x511fc0 and 0x512360: each level of these leaves less of the time.
	TestTrue(TEXT("three levels: a third; on top of a half a fifth"), FMath::IsNearlyEqual(WarItems::Faster(1.0, 3), 1.0 / 3.0) && FMath::IsNearlyEqual(WarItems::Faster(0.5, 3), 0.2) && WarItems::Faster(1.0, 0) == 1.0);
	return true;
}

WAR_TEST(FWarItemsMadeTest, "Hero.Items.Made")
bool FWarItemsMadeTest::RunTest(const FString&)
{
	FRandomStream Dice(11);
	struct FNamed { FWarItem Of; const TCHAR* Name; };
	for (const FNamed& Each : {FNamed{Item(TEXT("sword"), TEXT("combat"), 1), TEXT("The Iron Sword")}, FNamed{Item(TEXT("sword"), TEXT("combat"), 5), TEXT("The Adamantine Sword")},
		FNamed{Item(TEXT("ring"), TEXT("speed"), -1), TEXT("The Heavy Ring")}, FNamed{Item(TEXT("staff"), TEXT("merchant"), 2, TEXT("magery"), 5), TEXT("The Knight's Staff of Archmagery")},
		FNamed{Item(TEXT("boots"), TEXT("speed"), 5, TEXT("training"), -3), TEXT("The Lightning Boots of Stupidity")}})
	{
		TestEqual(TEXT("its name"), WarItems::NameOf(Each.Of, Dice), FString(Each.Name));
	}
	FWarItem Three = Item(TEXT("helm"), TEXT("combat"), 1, TEXT("resistance"), 1);
	Three.Powers[2] = TEXT("training");
	Three.Values[2] = 1;
	TestTrue(TEXT("with three it was somebody's"), WarItems::NameOf(Three, Dice).StartsWith(TEXT("Helm of ")) && WarItems::NameOf(Three, Dice).Len() > 8);

	constexpr int32 Throws = 20000;
	int32 Count[4] = {}, Artifacts = 0, Below = 0, Kinds = 0, First = 0, Plain = 0;
	TSet<FName> Seen;
	for (int32 Try = 0; Try < Throws; ++Try)
	{
		const FWarItem Made = WarItems::Random(Dice, {});
		if (!Made.Artifact.IsNone()) { ++Artifacts; continue; }
		int32 Powers = 0;
		bool bBelow = false;
		for (int32 Index = 0; Index < 3; ++Index)
		{
			Powers += Made.Powers[Index].IsNone() ? 0 : 1;
			bBelow |= Made.Values[Index] < 0;
			if (!Made.Powers[Index].IsNone() && (Made.Values[Index] == 0 || FMath::Abs(Made.Values[Index]) > 5)) { AddError(FString::Printf(TEXT("%s: %s"), *Made.Name, *Made.Says())); }
		}
		++Count[Powers];
		Below += bBelow;
		Seen.Add(Made.Kind);
		if (Made.Total() < 1 || Made.Total() > 9) { AddError(FString::Printf(TEXT("%s has %d in all"), *Made.Name, Made.Total())); }
		if (Made.Kind == TEXT("sword")) { ++Kinds; First += Made.Powers[0] == TEXT("combat"); }
	}
	Plain = Throws - Artifacts;
	const auto Near = [&](const TCHAR* What, double Is, double Wanted, double Give) { TestTrue(FString::Printf(TEXT("%s: %.3f, not %.3f"), What, Is, Wanted), FMath::Abs(Is - Wanted) <= Give); };
	Near(TEXT("one in 200 an artifact"), double(Artifacts) / Throws, 0.005, 0.002);
	Near(TEXT("70 in 100 have one bonus"), double(Count[1]) / Plain, 0.70, 0.015);
	Near(TEXT("25 two"), double(Count[2]) / Plain, 0.25, 0.015);
	Near(TEXT("5 three"), double(Count[3]) / Plain, 0.05, 0.01);
	Near(TEXT("one in ten is a sword"), double(Kinds) / Plain, 0.10, 0.01);
	Near(TEXT("half of them begin with Combat"), double(First) / Kinds, 0.50, 0.04);
	TestEqual(TEXT("ten kinds, no gem"), Seen.Num(), 10);
	TestTrue(FString::Printf(TEXT("some have a bonus below 0: %d"), Below), Below > 100);

	int32 Better = 0;
	for (int32 Try = 0; Try < 2000; ++Try)
	{
		const FWarItem Made = WarItems::Random(Dice, {true, false, true});
		int32 Powers = 0;
		for (int32 Index = 0; Index < 3; ++Index)
		{
			Powers += !Made.Powers[Index].IsNone();
			if (!Made.Powers[Index].IsNone() && (Made.Values[Index] < 1 || Made.Values[Index] > 5)) { AddError(Made.Says()); }
		}
		Better += Powers >= 2;
		if (!Made.Artifact.IsNone()) { AddError(TEXT("an artifact that may not be")); }
	}
	TestEqual(TEXT("a better one has two or three, all good"), Better, 2000);
	TSet<FName> Left, Taken;
	for (const TCHAR* Each : {TEXT("iceblade"), TEXT("flamestaff")}) { Left.Add(Each); }
	for (int32 Try = 0; Try < 400000 && Taken.Num() < 24; ++Try)
	{
		const FWarItem Made = WarItems::Random(Dice, {}, Taken);
		if (!Made.Artifact.IsNone())
		{
			if (Taken.Contains(Made.Artifact)) { AddError(TEXT("an artifact twice: ") + Made.Name); }
			Taken.Add(Made.Artifact);
		}
	}
	TestTrue(TEXT("all 24 come, each once"), Taken.Num() == 24 && Taken.Includes(Left));
	bool bMore = false;
	for (int32 Try = 0; Try < 5000; ++Try) { bMore |= !WarItems::Random(Dice, {}, Taken).Artifact.IsNone(); }
	TestFalse(TEXT("then no more"), bMore);
	return true;
}

WAR_TEST(FWarItemsChoicesTest, "Hero.Items.Choices")
bool FWarItemsChoicesTest::RunTest(const FString&)
{
	FRandomStream Dice(5);
	for (int32 Total = 1; Total <= 9; ++Total)
	{
		for (int32 Try = 0; Try < 20; ++Try)
		{
			const TArray<FWarItem> Made = WarItems::Choices(Dice, Total);
			TSet<FName> Kinds;
			bool bRight = true;
			for (const FWarItem& Each : Made)
			{
				Kinds.Add(Each.Kind);
				bRight &= Each.Total() == Total && Each.Artifact.IsNone() && !Each.Name.IsEmpty();
				for (int32 Index = 0; Total >= 6 && Index < 2; ++Index) { bRight &= Each.Values[Index] >= 1; }
			}
			if (Made.Num() != 4 || Kinds.Num() != 4 || !bRight) { AddError(FString::Printf(TEXT("four kinds with %d in all: %d items of %d kinds"), Total, Made.Num(), Kinds.Num())); }
		}
	}
	return true;
}

#endif
