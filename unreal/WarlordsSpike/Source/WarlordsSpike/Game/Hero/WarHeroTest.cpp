#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Kismet/GameplayStatics.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	const FName Dwarf(TEXT("dwarf-hero"));
	const FName Dwarves(TEXT("dwarves"));

	const FWarUnitType& Sheet() { return *FWarCatalog::Get().Unit(Dwarf); }

	/** A match of the player on side 1 against side 2, where both have a hero. */
	struct FHeroWorld : FWarTestWorld
	{
		UWarHeroes& Heroes = *World->GetSubsystem<UWarHeroes>();
		UWarVictory& Victory = *World->GetSubsystem<UWarVictory>();
		UWarUnit* Mine;
		UWarUnit* Other;

		explicit FHeroWorld(const FString& Slot = FString())
		{
			Match->Side(2)->bComputer = true;
			Heroes.Open(1, Dwarf, Slot);
			Heroes.Across = 110.f;
			Mine = Match->SpawnUnit(Dwarf, 1, FVector::ZeroVector, 0.f, Heroes.Own());
			Other = Unit(Dwarf, 2, 9000.f, 0.f);
			Victory.Watch();
		}

		void Kill(int32 Count, UWarBody* By)
		{
			for (int32 Index = 0; Index < Count; ++Index)
			{
				Unit(TEXT("dwarf-runner"), By->GetSide() == 1 ? 2 : 1, 9000.f, 5000.f)->Hurt(100000.f, By);
			}
		}

		int32 Finish(int32 Loser)
		{
			Victory.Defeat(*Match->Side(Loser));
			Run(0.2f);
			return Heroes.Reward() ? Heroes.Reward()->Experience : -1;
		}
	};
}

WAR_TEST(FWarHeroLevelsTest, "Hero.Levels")
bool FWarHeroLevelsTest::RunTest(const FString&)
{
	FWarHero Hero;
	TestEqual(TEXT("level 2 at 10"), Hero.Next(), 10);
	Hero.Learn(Sheet(), 9);
	TestTrue(TEXT("9 are not enough"), Hero.Level == 1 && Hero.Experience == 9);
	Hero.Learn(Sheet(), 1);
	TestTrue(TEXT("10 are"), Hero.Level == 2 && Hero.Next() == 20 && Hero.Points == 0);
	Hero.Learn(Sheet(), 30);
	TestTrue(TEXT("one match may lift him twice"), Hero.Level == 4 && Hero.Next() == 80);
	TestEqual(TEXT("level 4 gives 5 ability points, Training 11 no more"), Hero.Points, 5);

	FWarUnitType Taught = Sheet();
	Taught.Attributes[int32(EWarAttribute::Int)] = 7; // Training 13
	FWarCatalog::Get().WorkOutHero(Taught);
	FWarHero Clever;
	Clever.Learn(Taught, 80);
	TestEqual(TEXT("Training 13 gives 1 more a level, from level 4 on"), Clever.Points, 5 + 1 + 6 + 1);

	Hero.Learn(Sheet(), 1000000);
	TestTrue(TEXT("50 is the last"), Hero.Level == 50 && Hero.Next() == 0);
	return true;
}

WAR_TEST(FWarHeroChoicesTest, "Hero.Choices")
bool FWarHeroChoicesTest::RunTest(const FString&)
{
	FWarHero Hero;
	TestTrue(TEXT("nothing to choose at level 1"), Hero.Choices(Dwarves).IsEmpty() && !Hero.Choose(Dwarves, TEXT("warrior")));
	Hero.Learn(Sheet(), 80);
	TestTrue(TEXT("the professions with a class for a Dwarf"), Hero.Choices(Dwarves) == TArray<FName>({TEXT("warrior"), TEXT("rogue"), TEXT("priest")}));
	TestEqual(TEXT("no attribute is for sale without a class"), Hero.Price(Sheet(), EWarAttribute::Str), 0);
	TestFalse(TEXT("a class comes after the profession"), Hero.Choose(Dwarves, TEXT("fighter")));
	TestTrue(TEXT("a Warrior"), Hero.Choose(Dwarves, TEXT("warrior")));
	FWarUnitType Now = Hero.Grown(Sheet());
	TestTrue(TEXT("has Strength 7: Combat 14, Health 11, damage 26"), Now.Attributes[0] == 7 && Now.Combat == 14 && Now.Hits == 320 && Now.Damage == 26 && Now.Armor[0] == 1);
	TestTrue(TEXT("and can be a Fighter only"), Hero.Choices(Dwarves) == TArray<FName>({TEXT("fighter")}) && !Hero.Choose(Dwarves, TEXT("runemaster")));
	TestTrue(TEXT("a Fighter"), Hero.Choose(Dwarves, TEXT("fighter")) && Hero.Choices(Dwarves).IsEmpty());
	Now = Hero.Grown(Sheet());
	TestTrue(TEXT("has Dexterity 5: Speed 10, Health 12"), Now.Attributes[1] == 5 && Now.Speed == 10 && Now.Hits == 340);
	TestTrue(TEXT("and his armor"), Now.Armor[int32(EWarDamage::Slashing)] == 3 && Now.Armor[int32(EWarDamage::Fire)] == 2 && Now.Armor[int32(EWarDamage::Magic)] == 0);
	return true;
}

WAR_TEST(FWarHeroClassesTest, "Hero.Classes")
bool FWarHeroClassesTest::RunTest(const FString&)
{
	struct FClass { const TCHAR* Race; const TCHAR* Profession; const TCHAR* Classes; };
	// The classes of each race in the hero screen of WBC2 (reference card, ability table 0x616960).
	for (const FClass& Each : {
		FClass{TEXT("dwarves"), TEXT("warrior"), TEXT("fighter")}, FClass{TEXT("dwarves"), TEXT("rogue"), TEXT("merchant")},
		FClass{TEXT("dwarves"), TEXT("priest"), TEXT("runemaster")}, FClass{TEXT("dwarves"), TEXT("wizard"), TEXT("")},
		FClass{TEXT("humans"), TEXT("warrior"), TEXT("fighter barbarian ranger")}, FClass{TEXT("humans"), TEXT("rogue"), TEXT("thief assassin bard merchant")},
		FClass{TEXT("humans"), TEXT("priest"), TEXT("paladin healer druid")},
		FClass{TEXT("humans"), TEXT("wizard"), TEXT("archmage necromancer pyromancer summoner alchemist illusionist ice-mage")},
		FClass{TEXT("orcs"), TEXT("warrior"), TEXT("fighter")}, FClass{TEXT("orcs"), TEXT("rogue"), TEXT("thief assassin")},
		FClass{TEXT("orcs"), TEXT("priest"), TEXT("shaman")}, FClass{TEXT("orcs"), TEXT("wizard"), TEXT("")}})
	{
		FWarHero Hero;
		Hero.Level = 3;
		const bool bHas = *Each.Classes != 0;
		TestEqual(FString::Printf(TEXT("%s: %s"), Each.Race, Each.Profession), Hero.Choose(Each.Race, Each.Profession), bHas);
		TestEqual(FString::Printf(TEXT("%s: the classes of the %s"), Each.Race, Each.Profession),
			bHas ? FString::JoinBy(Hero.Choices(Each.Race), TEXT(" "), [](FName One) { return One.ToString(); }) : FString(), FString(Each.Classes));
	}
	struct FSheet { const TCHAR* Profession; const TCHAR* Class; int32 Attributes[4]; int32 Armor[5]; int32 Most[4]; };
	FWarUnitType Plain = Sheet();
	for (int32& Each : Plain.Attributes) { Each = 5; }
	for (const FSheet& Each : {
		FSheet{TEXT("rogue"), TEXT("bard"), {4, 6, 5, 7}, {2, 2, 2, 1, 1}, {25, 25, 25, 25}}, // a Rogue: +1 Dexterity
		FSheet{TEXT("wizard"), TEXT("archmage"), {4, 5, 8, 5}, {0, 0, 0, 1, 4}, {10, 10, 35, 15}}, // a Wizard: +1 Intelligence
		FSheet{TEXT("warrior"), TEXT("barbarian"), {7, 5, 5, 5}, {2, 2, 2, 2, 0}, {35, 25, 10, 15}},
		FSheet{TEXT("priest"), TEXT("shaman"), {4, 5, 7, 6}, {1, 1, 1, 2, 2}, {20, 15, 30, 25}}})
	{
		FWarHero Hero;
		Hero.Level = 50;
		Hero.Points = 100000;
		Hero.Profession = Each.Profession;
		Hero.Class = Each.Class;
		const FWarUnitType Now = Hero.Grown(Plain);
		for (int32 Index = 0; Index < War::Attributes; ++Index)
		{
			TestEqual(FString::Printf(TEXT("%s: attribute %d"), Each.Class, Index), Now.Attributes[Index], Each.Attributes[Index]);
			while (Hero.Buy(Plain, EWarAttribute(Index))) {}
			TestEqual(FString::Printf(TEXT("%s: the most of %d"), Each.Class, Index), Hero.Grown(Plain).Attributes[Index], Each.Most[Index]);
		}
		for (int32 Index = 0; Index < War::DamageTypes; ++Index)
		{
			TestEqual(FString::Printf(TEXT("%s: armor %d"), Each.Class, Index), Now.Armor[Index], Each.Armor[Index]);
		}
	}
	return true;
}

WAR_TEST(FWarHeroPricesTest, "Hero.Prices")
bool FWarHeroPricesTest::RunTest(const FString&)
{
	FWarHero Hero;
	Hero.Level = 4;
	Hero.Profession = TEXT("rogue");
	Hero.Class = TEXT("merchant");
	Hero.Points = 100;
	const auto Cost = [&](EWarAttribute What) { return Hero.Price(Sheet(), What); };
	TestTrue(TEXT("primary 5, secondary 5, other 6"), Cost(EWarAttribute::Int) == 5 && Cost(EWarAttribute::Dex) == 5 && Cost(EWarAttribute::Str) == 6);
	for (const EWarAttribute What : {EWarAttribute::Int, EWarAttribute::Dex, EWarAttribute::Str})
	{
		TestTrue(TEXT("bought"), Hero.Buy(Sheet(), What));
	}
	TestTrue(TEXT("then 6, 7 and 9"), Cost(EWarAttribute::Int) == 6 && Cost(EWarAttribute::Dex) == 7 && Cost(EWarAttribute::Str) == 9);
	TestEqual(TEXT("paid 16"), Hero.Points, 84);
	const FWarUnitType Now = Hero.Grown(Sheet());
	TestTrue(TEXT("one more of each, the Rogue's Dexterity and the Merchant's Charisma"), Now.Attributes[0] == 7 && Now.Attributes[1] == 6 && Now.Attributes[2] == 6 && Now.Attributes[3] == 6 && Now.Skill(EWarSkill::Merchant) == 12);
	Hero.Points = 8;
	TestTrue(TEXT("not without the points"), !Hero.Buy(Sheet(), EWarAttribute::Str) && Hero.Points == 8);
	Hero.Points = 1000;
	while (Hero.Buy(Sheet(), EWarAttribute::Str)) {}
	TestTrue(TEXT("a Merchant's Strength ends at 15"), Hero.Grown(Sheet()).Attributes[0] == 15 && Cost(EWarAttribute::Str) == 0);
	return true;
}

WAR_TEST(FWarHeroRewardTest, "Hero.Reward")
bool FWarHeroRewardTest::RunTest(const FString&)
{
	{
		FHeroWorld Test;
		TestTrue(TEXT("no reward before the end"), !Test.Heroes.Reward() && Test.Heroes.Own() && Test.Heroes.Own()->Experience == 0);
		// 8 for the win, 1 for the map, 1 for the side, 1 for the computer: 11, and 25% for Training 11.
		TestEqual(TEXT("a plain win"), Test.Finish(2), 13);
		TestTrue(TEXT("he learned it"), Test.Heroes.Own()->Experience == 13 && Test.Heroes.Own()->Level == 2 && Test.Heroes.Reward()->bWon && Test.Heroes.Reward()->LevelBefore == 1);
		TestEqual(TEXT("but not in this match"), Test.Mine->UnitType().Combat, 12);
	}
	{
		FHeroWorld Test;
		TestEqual(TEXT("a plain loss: 4 and 1"), Test.Finish(1), 6);
		TestFalse(TEXT("is no win"), Test.Heroes.Reward()->bWon);
	}
	{
		FHeroWorld Test;
		Test.Mine->Hurt(100000.f, Test.Other);
		TestEqual(TEXT("three quarters when he fell"), Test.Finish(1), 4);
		TestTrue(TEXT("and it is told"), Test.Heroes.Reward()->bFell);
	}
	{
		FHeroWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 500.f, 0.f);
		Test.Kill(100, Test.Mine); // 2 steps of 2
		Test.Kill(50, Axe);        // 150 of the side: 3
		Test.Kill(60, Test.Other); // what others do is not his
		Test.Unit(TEXT("dwarf-runner"), 1, 9000.f, 5000.f)->Hurt(100000.f, Axe); // nor his own dead
		Test.Other->Hurt(100000.f, Axe); // 1, and one more kill of the side
		TestEqual(TEXT("11, 4, 3 and 1, with Training"), Test.Finish(2), 23);
	}
	{
		FHeroWorld Test;
		Test.Match->Side(2)->bComputer = false;
		Test.Heroes.Across = 256.f;
		TestEqual(TEXT("a player on a huge map: 8, 3, 1 and 3"), Test.Finish(2), 18);
	}
	{
		FHeroWorld Test;
		Test.Match->Side(1)->bComputer = true;
		TestEqual(TEXT("the computer does not play for him"), Test.Finish(2), -1);
	}
	return true;
}

WAR_TEST(FWarHeroLastsTest, "Hero.Lasts")
bool FWarHeroLastsTest::RunTest(const FString&)
{
	const FString Slot(TEXT("WarlordsHeroTest"));
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	{
		FHeroWorld First(Slot);
		First.Finish(2);
		TestTrue(TEXT("he becomes a Warrior after the match"), First.Heroes.Choose(TEXT("warrior")));
	}
	{
		FHeroWorld Second(Slot);
		TestTrue(TEXT("the next match knows him"), Second.Heroes.Own()->Experience == 13 && Second.Heroes.Own()->Profession == TEXT("warrior"));
		const FWarFighter Now = Second.World->GetSubsystem<UWarCombat>()->Fighter(*Second.Mine);
		TestTrue(TEXT("he fights with it"), Now.Combat == 14 && Now.Damage == 26 && Second.Mine->MaxHits == 320.f && Second.Mine->Hits == 320.f);
		TestTrue(TEXT("the other hero is as before"), Second.Other->UnitType().Combat == 12 && Second.Other->MaxHits == 300.f && Sheet().Combat == 12);
		TestEqual(TEXT("a hero of low level is worth 5"), UWarExperience::Worth(*Second.Mine), 5);
		Second.Heroes.Learn(107);
		TestTrue(TEXT("120 points: level 6"), Second.Heroes.Own()->Level == 6 && Second.Heroes.Choose(TEXT("fighter")) && Second.Heroes.Buy(EWarAttribute::Str));
	}
	{
		FHeroWorld Third(Slot);
		TestTrue(TEXT("what he bought is kept"), Third.Heroes.Own()->Bought[0] == 1 && Third.Mine->UnitType().Attributes[0] == 8);
		TestEqual(TEXT("he is worth his level and 1"), UWarExperience::Worth(*Third.Mine), 7);
		Third.Heroes.Forget();
	}
	{
		FHeroWorld Fourth(Slot);
		TestEqual(TEXT("forgotten, he is new"), Fourth.Heroes.Own()->Level, 1);
	}
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	{
		FHeroWorld Fifth;
		Fifth.Finish(2);
		TestFalse(TEXT("without a name nothing is saved"), UGameplayStatics::DoesSaveGameExist(Slot, 0));
	}
	return true;
}

#endif
