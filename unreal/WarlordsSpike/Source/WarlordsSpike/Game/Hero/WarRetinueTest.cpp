#include "Game/Hero/WarRetinue.h"

#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Tests/WarTestWorld.h"
#include "Kismet/GameplayStatics.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	const FName Axe(TEXT("dwarf-infantry"));

	FWarVeteran Veteran(FName Type, int32 Level, int32 Combat, int32 Experience = 10, const TCHAR* Name = TEXT("Khor"))
	{
		FWarVeteran Made;
		Made.Type = Type;
		Made.Name = Name;
		Made.Level = Level;
		Made.Combat = Combat;
		Made.Experience = Experience;
		return Made;
	}

	struct FRetinueWorld : FWarTestWorld
	{
		UWarHeroes& Heroes = *World->GetSubsystem<UWarHeroes>();
		UWarVeterans& Retinue = *World->GetSubsystem<UWarVeterans>();
		UWarVictory& Victory = *World->GetSubsystem<UWarVictory>();

		explicit FRetinueWorld(const FString& Slot = FString())
		{
			Match->Side(1)->Race = TEXT("dwarves");
			Match->Side(2)->bComputer = true;
			Heroes.Open(1, TEXT("dwarf-hero"), Slot);
			Heroes.Across = 110.f;
			Match->SpawnUnit(TEXT("dwarf-hero"), 1, FVector::ZeroVector, 0.f, Heroes.Own());
			Unit(TEXT("dwarf-hero"), 2, 9000.f, 0.f);
			Victory.Watch();
		}

		UWarUnit* Seasoned(FName Type, int32 Side, int32 Experience, int32 Member = INDEX_NONE)
		{
			UWarUnit* Made = Unit(Type, Side, -3000.f, 500.f * ++Row);
			World->GetSubsystem<UWarExperience>()->Give(*Made, Experience);
			Made->Veteran = Member;
			return Made;
		}

		void Finish(int32 Loser)
		{
			Victory.Defeat(*Match->Side(Loser));
			Run(0.2f);
		}

		int32 Row = 0;
	};
}

WAR_TEST(FWarRetinueRulesTest, "Retinue.Rules")
bool FWarRetinueRulesTest::RunTest(const FString&)
{
	const int32 Places[] = {1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7, 8}; // 0x6191e0
	for (int32 Command = 0; Command <= 20; ++Command)
	{
		TestEqual(FString::Printf(TEXT("places with Command %d"), Command), WarRetinue::Places(Command), Places[Command]);
	}
	TestEqual(TEXT("eight at most"), WarRetinue::Places(35), 8);
	TestEqual(TEXT("an infantryman of level 3"), WarRetinue::Price(Veteran(Axe, 3, 9)), 1);
	TestEqual(TEXT("one more from level 5"), WarRetinue::Price(Veteran(Axe, 5, 11)), 2);
	TestEqual(TEXT("two more at level 8"), WarRetinue::Price(Veteran(Axe, 8, 17)), 3);
	TestEqual(TEXT("a Dwarf Lord"), WarRetinue::Price(Veteran(TEXT("dwarf-lord"), 7, 20)), 6);
	FWarRetinue Some;
	Some.Members = {Veteran(Axe, 3, 9), Veteran(TEXT("dwarf-lord"), 7, 20), Veteran(Axe, 8, 17)};
	TestEqual(TEXT("each once, and only who is there"), WarRetinue::Spent(Some, {0, 1, 1, 7}), 7);

	TArray<FWarVeteran> Recruits;
	for (int32 Index = 0; Index < 8; ++Index) { WarRetinue::Enlist(Recruits, Veteran(Axe, 3, Index == 4 ? 8 : 9)); }
	if (!TestEqual(TEXT("eight recruits"), Recruits.Num(), 8)) { return false; }
	WarRetinue::Enlist(Recruits, Veteran(TEXT("runelord"), 3, 12)); // 6 + 12 against 10 + 8
	TestFalse(TEXT("as good as the weakest: no"), Recruits.ContainsByPredicate([](const FWarVeteran& Each) { return Each.Type != Axe; }));
	WarRetinue::Enlist(Recruits, Veteran(TEXT("runelord"), 3, 13));
	TestTrue(TEXT("better: in his place"), Recruits.Num() == 8 && Recruits[4].Type == TEXT("runelord"));

	FWarRetinue Lost;
	WarRetinue::Bury(Lost, Veteran(Axe, 3, 9, 10, TEXT("First")), TEXT("orc"));
	WarRetinue::Bury(Lost, Veteran(TEXT("runelord"), 5, 15, 40, TEXT("Second")), TEXT("ogre"));
	TestTrue(TEXT("the strongest lies first"), Lost.Graves.Num() == 2 && Lost.Graves[0].Name == TEXT("Second") && Lost.Graves[0].KilledBy == TEXT("ogre") && Lost.Graves[1].KilledBy == TEXT("orc"));
	TestEqual(TEXT("that was a battle too"), Lost.Graves[0].Battles, 1);
	while (Lost.Graves.Num() < 11) { WarRetinue::Bury(Lost, Veteran(Axe, 3, 9), TEXT("orc")); }
	Lost.Graves[1].Ago = 3;
	WarRetinue::Bury(Lost, Veteran(Axe, 3, 9, 10, TEXT("Twelfth")), TEXT("orc"));
	TestTrue(TEXT("eleven graves, the oldest makes room"), Lost.Graves.Num() == 11 && Lost.Graves[1].Name == TEXT("Twelfth"));
	return true;
}

WAR_TEST(FWarRetinueNamesTest, "Retinue.Names")
bool FWarRetinueNamesTest::RunTest(const FString&)
{
	FRandomStream Dice(5);
	TSet<FString> Knights;
	for (int32 Try = 0; Try < 20000; ++Try) { Knights.Add(WarRetinue::NameFor(TEXT("knight"), Dice)); }
	// KnightlyMale.nam: a name, or syllables, with "Sir" or without, and a middle one only with it.
	TestTrue(TEXT("names"), Knights.Contains(TEXT("Galad")) && Knights.Contains(TEXT("Sir Galad")) && Knights.Contains(TEXT("Anton")) && Knights.Contains(TEXT("Sir Belanthas")));
	TestFalse(TEXT("none the rules do not make"), Knights.Contains(TEXT("")) || Knights.Contains(TEXT("Belanthas")) || Knights.Contains(TEXT("Sir ")));
	TestEqual(TEXT("a machine has that of its type"), WarRetinue::NameFor(TEXT("ballista"), Dice), FString(TEXT("Ballista")));

	TSet<FName> Came;
	for (int32 Try = 0; Try < 300; ++Try) { Came.Add(WarRetinue::Stranger(TEXT("dwarves"), Dice)); }
	const TArray<FName> Known = {TEXT("dwarf-lord"), TEXT("bronze-golem"), TEXT("earth-elemental"), TEXT("reaver"), TEXT("red-mage"), TEXT("white-mage"), TEXT("giant")};
	TestTrue(TEXT("a Dwarf Lord is the likeliest"), Came.Contains(TEXT("dwarf-lord")));
	for (const FName Each : Came) { TestTrue(Each.ToString() + TEXT(" is on the list of the Dwarves, with a model"), Known.Contains(Each) && WarStandIn::HasModel(Each)); }
	TestTrue(TEXT("nobody for no race"), WarRetinue::Stranger(TEXT("nobody"), Dice).IsNone());
	return true;
}

WAR_TEST(FWarRetinueEndTest, "Retinue.End")
bool FWarRetinueEndTest::RunTest(const FString&)
{
	for (const int32 Loser : {2, 1})
	{
		FRetinueWorld Test;
		Test.Seasoned(Axe, 1, 10);                       // level 3, Combat 9
		Test.Seasoned(Axe, 1, 5);                        // level 2
		Test.Seasoned(TEXT("dwarf-crossbow"), 1, 10);    // level 3, but Combat 7
		Test.Seasoned(TEXT("ballista"), 1, 40);          // a machine
		Test.Seasoned(TEXT("dragon"), 1, 40);
		Test.Unit(TEXT("dwarf-lord"), 1, 3000.f, 3000.f); // a general has to learn too
		Test.Seasoned(Axe, 2, 40);
		TestTrue(TEXT("nobody before the end"), Test.Retinue.Recruits().IsEmpty() && Test.Retinue.Own().Members.IsEmpty());
		Test.Finish(Loser);
		const TArray<FWarVeteran>& Came = Test.Retinue.Recruits();
		TestTrue(Loser == 2 ? TEXT("a win") : TEXT("a defeat with units left"), Came.Num() == 1 && Came[0].Type == Axe && Came[0].Level == 3 && Came[0].Combat == 9 && Came[0].Experience == 10 && !Came[0].Name.IsEmpty());
	}
	{
		FRetinueWorld Test;
		Test.Match->Side(1)->bComputer = true;
		Test.Seasoned(Axe, 1, 10);
		Test.Finish(2);
		TestTrue(TEXT("a computer keeps nobody"), Test.Retinue.Recruits().IsEmpty());
	}
	for (const bool bGeneral : {false, true})
	{
		FRetinueWorld Test;
		Test.Run(301.f);
		if (bGeneral) { Test.Seasoned(TEXT("dwarf-lord"), 1, 10); }
		Test.Finish(2);
		const TArray<FWarVeteran>& Came = Test.Retinue.Recruits();
		if (bGeneral)
		{
			TestTrue(TEXT("no stranger where a general can be kept"), Came.Num() == 1 && Came[0].Type == TEXT("dwarf-lord") && Came[0].Level == 3);
		}
		else
		{
			TestTrue(TEXT("after five minutes a stranger"), Came.Num() == 1 && Came[0].Level == 1 && Came[0].Experience == 1 && !Came[0].Name.IsEmpty());
		}
	}
	return true;
}

WAR_TEST(FWarRetinueFallenTest, "Retinue.Fallen")
bool FWarRetinueFallenTest::RunTest(const FString&)
{
	FRetinueWorld Test;
	Test.Heroes.Change([](FWarHero& Hero)
	{
		Hero.Retinue.Members = {Veteran(Axe, 3, 9, 10, TEXT("Lives")), Veteran(Axe, 3, 9, 10, TEXT("Falls")), Veteran(Axe, 3, 9, 10, TEXT("Home")), Veteran(Axe, 3, 9, 10, TEXT("Traitor"))};
	});
	UWarUnit* Lives = Test.Seasoned(Axe, 1, 10, 0);
	TWeakObjectPtr<UWarUnit> Falls = Test.Seasoned(Axe, 1, 10, 1);
	UWarUnit* Traitor = Test.Seasoned(Axe, 1, 10, 3);
	UWarUnit* Orc = Test.Seasoned(TEXT("orc"), 2, 0);
	Test.World->GetSubsystem<UWarExperience>()->Give(*Lives, 30); // 40: level 5
	Traitor->SetSide(2);
	Falls->Hurt(100000.f, Orc);
	Traitor->Hurt(100000.f, Lives); // 1 more for Lives
	Test.Finish(2);
	const FWarRetinue& Own = Test.Retinue.Own();
	if (!TestTrue(TEXT("three are left"), Own.Members.Num() == 3 && Own.Graves.Num() == 1))
	{
		return false;
	}
	TestTrue(TEXT("he learned"), Own.Members[0].Name == TEXT("Lives") && Own.Members[0].Level == 5 && Own.Members[0].Experience == 41 && Own.Members[0].Combat == 11 && Own.Members[0].Battles == 1);
	TestTrue(TEXT("who stayed at home"), Own.Members[1].Name == TEXT("Home") && Own.Members[1].Level == 3 && Own.Members[1].Battles == 1);
	TestTrue(TEXT("who was taken over is no loss"), Own.Members[2].Name == TEXT("Traitor") && Own.Members[2].Experience == 10);
	TestTrue(TEXT("a grave"), Own.Graves[0].Name == TEXT("Falls") && Own.Graves[0].KilledBy == TEXT("orc") && Own.Graves[0].Ago == 1);
	TestTrue(TEXT("members are not offered again"), Test.Retinue.Recruits().IsEmpty());
	return true;
}

WAR_TEST(FWarRetinueChooseTest, "Retinue.Choose")
bool FWarRetinueChooseTest::RunTest(const FString&)
{
	const FString Slot(TEXT("WarlordsRetinueTest"));
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	{
		FRetinueWorld Test(Slot);
		for (int32 Index = 0; Index < 7; ++Index) { Test.Seasoned(Axe, 1, 10 + Index); }
		Test.Finish(2);
		const int32 Places = Test.Retinue.Places();
		if (!TestTrue(TEXT("a new hero has few places"), Places >= 1 && Places < 7 && Test.Retinue.Recruits().Num() == 7)) { return false; }
		for (int32 Index = 0; Index < Places; ++Index) { TestTrue(TEXT("joins"), Test.Retinue.Take(0)); }
		TestFalse(TEXT("no more places"), Test.Retinue.Take(0));
		TestTrue(TEXT("nobody is lost"), Test.Retinue.Own().Members.Num() == Places && Test.Retinue.Recruits().Num() == 7 - Places);
		TestTrue(TEXT("in the place of another"), Test.Retinue.Swap(6 - Places, 0));
		TestTrue(TEXT("who stands among the recruits"), Test.Retinue.Own().Members[0].Experience == 16 && Test.Retinue.Recruits().Last().Experience == 10);
		TestFalse(TEXT("not who is not there"), Test.Retinue.Swap(7, 0) || Test.Retinue.Swap(0, 7) || Test.Retinue.Take(9) || Test.Retinue.Dismiss(9));
		TestTrue(TEXT("sent away"), Test.Retinue.Dismiss(0) && Test.Retinue.Own().Members.Num() == Places - 1 && Test.Retinue.Recruits().Last().Experience == 16);
		TestTrue(TEXT("and back"), Test.Retinue.Take(7 - Places));
		TSet<int32> Ids;
		for (const FWarVeteran& Each : Test.Retinue.Own().Members) { Ids.Add(Each.Id); }
		TestTrue(TEXT("each with a number of his own, by which the next match calls him"), Ids.Num() == Places && !Ids.Contains(0));
		TestTrue(TEXT("a dismissed one has no grave"), Test.Retinue.Own().Graves.IsEmpty());
	}
	{
		FRetinueWorld Test(Slot);
		TestTrue(TEXT("kept for the next match"), Test.Retinue.Own().Members.ContainsByPredicate([](const FWarVeteran& Each) { return Each.Type == Axe && Each.Experience == 16 && !Each.Name.IsEmpty(); }));
		TestTrue(TEXT("who was not taken is gone"), Test.Retinue.Recruits().IsEmpty());
		TestFalse(TEXT("nothing to change during a match"), Test.Retinue.Dismiss(0));
	}
	{
		// As a hero saved before this task: what his file does not name stays empty.
		FWarHero Old;
		Old.Level = 4;
		UWarHeroSave* Save = NewObject<UWarHeroSave>();
		Save->Heroes.Add(TEXT("dwarf-hero"), Old);
		UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
		FRetinueWorld Test(Slot);
		TestTrue(TEXT("an old hero begins without one"), Test.Heroes.Own()->Level == 4 && Test.Retinue.Own().Members.IsEmpty());
		for (int32 Index = 0; Index < 9; ++Index) { Test.Seasoned(Axe, 1, 10 + Index); }
		Test.Finish(2);
		Test.Retinue.Take(0);
		TestTrue(TEXT("with room among the recruits one can go"), !Test.Retinue.IsFull() && Test.Retinue.Dismiss(0) && Test.Retinue.IsFull());
		FWarHeroItems Late;
		FWarItem Sword;
		Sword.Kind = TEXT("sword");
		Sword.Name = TEXT("Late Sword");
		Late.Put(2, Sword);
		Test.Heroes.Keep(1, Late);
	}
	{
		FRetinueWorld Test(Slot);
		TestEqual(TEXT("what he takes after the end is saved too"), Test.Heroes.Own()->Items.At(2).Name, FString(TEXT("Late Sword")));
	}
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	return true;
}

#endif
