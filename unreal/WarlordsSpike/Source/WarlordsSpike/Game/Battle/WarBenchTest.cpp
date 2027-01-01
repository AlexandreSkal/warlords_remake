#include "Game/Battle/WarBench.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Tests/WarTestWorld.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/ScopeExit.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** The least distance between two living units of the two sides. */
	double Between(const UWarBench& Bench)
	{
		double Least = MAX_dbl;
		for (const UWarUnit* One : Bench.Alive(1))
		{
			for (const UWarUnit* Other : Bench.Alive(2))
			{
				Least = FMath::Min(Least, FVector::Dist2D(One->Place(), Other->Place()));
			}
		}
		return Least;
	}

	int32 Count(const UWarBench& Bench, int32 Side, FName Type)
	{
		return Bench.Alive(Side).FilterByPredicate([&](const UWarUnit* Each) { return Each->Type == Type; }).Num();
	}
}

WAR_TEST(FWarBenchArmiesTest, "Battle.Bench.Armies")
bool FWarBenchArmiesTest::RunTest(const FString&)
{
	FWarArmy Read;
	TestTrue(TEXT("an army is read"), FWarArmy::Read(TEXT("orcs_ogre.10_goblin.5"), Read) && Read.Race == TEXT("orcs") && Read.Count(TEXT("ogre")) == 10 && Read.Size() == 15);
	TestEqual(TEXT("and written the same"), Read.Text(), FString(TEXT("orcs_ogre.10_goblin.5")));
	TestFalse(TEXT("not of a race that is none"), FWarArmy::Read(TEXT("penguins_ogre.10"), Read));

	FWarTestWorld Test;
	UWarBench& Bench = *Test.World->GetSubsystem<UWarBench>();
	TestFalse(TEXT("it is off in a match"), Bench.IsOn() || UWarBench::Wanted(TEXT("?Free=1")));
	Bench.Open(TEXT("?Bench=1?Army1=dwarves_dwarf-infantry.10?Army2=orcs_ogre.10_goblin.10"), false);
	TestTrue(TEXT("both armies stand"), Count(Bench, 1, TEXT("dwarf-infantry")) == 10 && Count(Bench, 2, TEXT("ogre")) == 10 && Count(Bench, 2, TEXT("goblin")) == 10);
	TestTrue(TEXT("of their civilizations"), Test.Match->Side(1)->Race == TEXT("dwarves") && Test.Match->Side(2)->Race == TEXT("orcs"));
	TestTrue(FString::Printf(TEXT("40 m apart: %.0f cm"), Between(Bench)), FMath::Abs(Between(Bench) - 4000.0) < 200.0);

	Test.Run(5.f);
	TestTrue(TEXT("nobody moves without an order"), FMath::Abs(Between(Bench) - 4000.0) < 200.0 && Bench.Alive(2).Num() == 20);

	Bench.Change(2, TEXT("troll"), 3);
	Bench.Change(2, TEXT("ogre"), -10);
	Test.Run(1.f);
	TestTrue(TEXT("a change is on the map a moment later"), Count(Bench, 2, TEXT("troll")) == 3 && !Count(Bench, 2, TEXT("ogre")) && Bench.Alive(2).Num() == 13);
	Bench.Change(1, TEXT("dwarf-crossbow"), 10000);
	TestEqual(TEXT("an army has a limit"), Bench.Army(1).Size(), UWarBench::MostUnits);
	Bench.SetRace(1, TEXT("humans"));
	TestTrue(TEXT("another race has soldiers of its own"), Bench.Army(1).Size() == 10 && Bench.Roster(1).Contains(TEXT("pikeman")) && !Bench.Roster(1).Contains(TEXT("ogre")));
	Bench.NextApart();
	Test.Run(1.f);
	TestTrue(TEXT("60 m now"), Bench.Alive(1).Num() == 10 && FMath::Abs(Between(Bench) - 6000.0) < 200.0);

	for (UWarUnit* Each : Bench.Alive(1)) { Each->Formation = EWarFormation::SingleFile; }
	Bench.Place();
	FBox File(ForceInit);
	for (const UWarUnit* Each : Bench.Alive(1)) { File += Each->Place(); }
	TestTrue(TEXT("placed again in the formation they had"), File.GetSize().Size2D() > 1000.0 && Bench.Alive(1)[0]->Formation == EWarFormation::SingleFile && Bench.Alive(2)[0]->Formation == EWarFormation::Block);

	Bench.PlaceAt(FVector(5000.f, 3000.f, 0.f));
	FVector Middle = FVector::ZeroVector;
	for (int32 Side : {1, 2})
	{
		Middle += Test.Match->Side(Side)->StartPoint * 0.5;
	}
	TestTrue(TEXT("around another place"), FVector::Dist2D(Middle, FVector(5000.f, 3000.f, 0.f)) < 400.f);
	Bench.Empty(2);
	Test.Run(1.f);
	TestTrue(TEXT("a side can be empty, and the match goes on"), Bench.Alive(2).IsEmpty() && Test.Match->IsRunning());
	Bench.Order(1, EWarBenchOrder::Attack);
	TestTrue(TEXT("then there is nobody to attack"), !Bench.IsAttacking(1) && !Bench.News().IsEmpty());
	return true;
}

WAR_TEST(FWarBenchSavedTest, "Battle.Bench.Saved")
bool FWarBenchSavedTest::RunTest(const FString&)
{
	const FString File = FPaths::ProjectIntermediateDir() / TEXT("BenchArmiesOfTheTest.json");
	IFileManager::Get().Delete(*File);
	const TCHAR* Fight = TEXT("?Bench=1?Army1=dwarves_dwarf-infantry.4?Army2=orcs_ogre.3_goblin.5");
	{
		FWarTestWorld Test;
		UWarBench& Bench = *Test.World->GetSubsystem<UWarBench>();
		Bench.SavedFile = File;
		Bench.Open(Fight, false);
		TestTrue(TEXT("nothing is saved at first"), Bench.Saved().IsEmpty() && !Bench.TakeNext(1) && !Bench.Forget(1));
		TestTrue(TEXT("saved under a name"), Bench.Save(2, TEXT(" The \"horde\" ")) && Bench.SavedAs(2) == TEXT("The \"horde\""));
		TestTrue(TEXT("or one of its units"), Bench.Save(1, TEXT("")) && Bench.SavedAs(1).StartsWith(TEXT("Dwarves: 4 ")));
		Bench.Save(1, TEXT(""));
		TestEqual(TEXT("the same army once"), Bench.Saved().Num(), 2);

		// Changed, and saved over it.
		Bench.Change(1, TEXT("dwarf-infantry"), 2);
		TestTrue(TEXT("it is no longer as saved"), Bench.DiffersFromSaved(1) && !Bench.DiffersFromSaved(2));
		Bench.Save(1, TEXT("Six"));
		Bench.Change(1, TEXT("dwarf-infantry"), 1);
		Bench.Save(1, TEXT("Six"));
		TestTrue(TEXT("the same name takes its place"), Bench.Saved().Num() == 3 && Bench.Saved()[2].Text == TEXT("dwarves_dwarf-infantry.7") && !Bench.DiffersFromSaved(1));

		// In the middle of a fight: all away, and others in their place.
		Bench.Order(0, EWarBenchOrder::Attack);
		Test.Run(2.f);
		Bench.Clear();
		Test.Run(0.5f);
		TestTrue(TEXT("both are gone at once"), Bench.Alive(1).IsEmpty() && Bench.Alive(2).IsEmpty() && !Bench.Army(1).Size() && !Bench.Army(2).Size() && !Bench.IsWaiting() && Bench.SavedAs(1).IsEmpty());
		TestFalse(TEXT("an empty army is not saved"), Bench.Save(1, TEXT("Nobody")));
		TestTrue(TEXT("the horde on the other side"), Bench.Take(1, TEXT("The \"horde\"")) && Bench.Army(1).Race == TEXT("orcs") && Bench.Roster(1).Contains(TEXT("ogre")) && Test.Match->Side(1)->Race == TEXT("orcs"));
		TestTrue(TEXT("against the six"), Bench.Take(2, TEXT("Six")) && Count(Bench, 1, TEXT("ogre")) == 3 && Count(Bench, 1, TEXT("goblin")) == 5 && Bench.Alive(2).Num() == 7);
		TestTrue(TEXT("the next after the last is the first"), Bench.TakeNext(2) && Bench.SavedAs(2) == TEXT("The \"horde\"") && Bench.Alive(2).Num() == 8);
		TestFalse(TEXT("none of an unknown name"), Bench.Take(1, TEXT("Penguins")));
	}
	{
		FWarTestWorld Later;
		UWarBench& Bench = *Later.World->GetSubsystem<UWarBench>();
		Bench.SavedFile = File;
		Bench.Open(Fight, false);
		TestTrue(TEXT("they are there the next time"), Bench.Saved().Num() == 3 && Bench.Take(1, TEXT("Six")) && Bench.Alive(1).Num() == 7);
		TestTrue(TEXT("forgotten, the units stay"), Bench.Forget(1) && Bench.Saved().Num() == 2 && Bench.SavedAs(1).IsEmpty() && Bench.Alive(1).Num() == 7);
	}
	// What cannot be read is not written over.
	AddExpectedError(TEXT("cannot be read"), EAutomationExpectedErrorFlags::Contains, 1);
	FFileHelper::SaveStringToFile(TEXT("{ broken"), *File);
	FWarTestWorld Broken;
	UWarBench& Bench = *Broken.World->GetSubsystem<UWarBench>();
	Bench.SavedFile = File;
	Bench.Open(Fight, false);
	FString Text;
	TestTrue(TEXT("a broken file is left alone"), !Bench.Save(1, TEXT("New")) && !Bench.News().IsEmpty() && FFileHelper::LoadFileToString(Text, *File) && Text == TEXT("{ broken"));
	IFileManager::Get().Delete(*File);
	return true;
}

WAR_TEST(FWarBenchResearchesTest, "Battle.Bench.Researches")
bool FWarBenchResearchesTest::RunTest(const FString&)
{
	const FString File = FPaths::ProjectIntermediateDir() / TEXT("BenchArmiesOfTheResearches.json");
	// A file of before the researches, as T720 wrote it.
	FFileHelper::SaveStringToFile(TEXT("{\"format\":\"warlords-bench-armies\",\"version\":1,\"armies\":[{\"name\":\"Old\",\"army\":\"dwarves_dwarf-infantry.3\"}]}"), *File);
	ON_SCOPE_EXIT { IFileManager::Get().Delete(*File); };

	FWarArmy Read;
	AddExpectedError(TEXT("leaves out 'known.thump'"), EAutomationExpectedErrorFlags::Contains, 1);
	TestTrue(TEXT("read with its researches, without one of another race"), FWarArmy::Read(TEXT("dwarves_dwarf-infantry.4_known.bowyer_known.weaponsmith-1_known.thump"), Read)
		&& Read.Size() == 4 && Read.Known.Num() == 2);
	TestEqual(TEXT("written in the order of the buildings"), Read.Text(), FString(TEXT("dwarves_dwarf-infantry.4_known.weaponsmith-1_known.bowyer")));
	TestTrue(TEXT("all researches of the Humans are offered"), WarBench::Researches(TEXT("humans")).Contains(TEXT("warhorse")) && WarBench::Researches(TEXT("humans")).Contains(TEXT("spell-research")));
	TestEqual(TEXT("a race without buildings has none"), WarBench::Researches(TEXT("undead")).Num(), 0);

	FWarTestWorld Test;
	const UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	UWarBench& Bench = *Test.World->GetSubsystem<UWarBench>();
	Bench.SavedFile = File;
	Bench.Open(TEXT("?Bench=1?Army1=dwarves_dwarf-infantry.2_dwarf-crossbow.2?Army2=orcs_wolfrider.2_ogre.2"), false);
	const auto One = [&](int32 Side, FName Type) -> UWarUnit&
	{
		return **Bench.Alive(Side).FindByPredicate([&](const UWarUnit* Each) { return Each->Type == Type; });
	};
	const auto Is = [&](int32 Side, FName Type, int32 Damage, int32 Range, int32 Piercing)
	{
		const FWarFighter Now = Combat.Fighter(One(Side, Type));
		return Now.Damage == Damage && Now.Range == Range && Now.Armor[int32(EWarDamage::Piercing)] == Piercing;
	};
	const FName Infantry(TEXT("dwarf-infantry")), Crossbow(TEXT("dwarf-crossbow")), Ogre(TEXT("ogre")), Wolfrider(TEXT("wolfrider"));
	TestTrue(TEXT("as on their sheets"), Is(1, Infantry, 10, 0, 2) && Is(1, Crossbow, 15, 10, 0) && Is(2, Ogre, 30, 0, 2));

	UWarUnit* Before = &One(1, Infantry);
	Bench.Learn(1, TEXT("weaponsmith-1"), true);
	TestTrue(TEXT("who lives gains at once"), Before == &One(1, Infantry) && Is(1, Infantry, 15, 0, 2) && Is(1, Crossbow, 15, 10, 0) && Is(2, Ogre, 30, 0, 2));
	Bench.Place();
	TestTrue(TEXT("and who is placed anew"), Is(1, Infantry, 15, 0, 2));
	Bench.Learn(1, TEXT("weaponsmith-1"), false);
	Bench.Learn(1, TEXT("bowyer"), true);
	TestTrue(TEXT("one in place of another"), Is(1, Infantry, 10, 0, 2) && Is(1, Crossbow, 15, 12, 0));
	Bench.Learn(1, TEXT("mithril"), true);
	TestTrue(TEXT("the last of a row brings those before it"), Bench.Army(1).Known.Num() == 6 && Is(1, Infantry, 25, 0, 5));
	Bench.Learn(1, TEXT("weaponsmith-1"), false);
	TestTrue(TEXT("and the first takes those after it along"), Bench.Army(1).Known.Num() == 3 && Is(1, Infantry, 10, 0, 4));

	// In the middle of a fight, without placing anybody.
	Test.Run(1.f);
	Bench.Order(2, EWarBenchOrder::Attack);
	Test.Run(0.5f);
	Before = &One(2, Wolfrider);
	const float Pace = Before->SpeedPoints();
	Bench.Learn(2, TEXT("wolfpack-1"), true);
	TestEqual(TEXT("faster in the fight"), Before->SpeedPoints(), Pace + 2.f);
	TestFalse(TEXT("without placing them again"), Bench.IsWaiting());
	Bench.Learn(2, TEXT("wolfpack-1"), false);
	TestTrue(TEXT("and no more"), Before->SpeedPoints() == Pace);

	Bench.LearnAll(2, true);
	TestTrue(TEXT("all"), Bench.Lore(2).Num() > 10 && Bench.Army(2).Known == Bench.Lore(2) && Test.Match->Side(2)->Known.Num() == Bench.Lore(2).Num() && Is(2, Ogre, 40, 0, 2));
	Bench.Place();
	TestEqual(TEXT("Training: new ones begin with 10 points"), One(2, Ogre).Experience, 10);
	Bench.LearnAll(2, false);
	TestTrue(TEXT("none"), Bench.Army(2).Known.IsEmpty() && Test.Match->Side(2)->Known.IsEmpty() && Is(2, Ogre, 30, 0, 2));

	// Saved with the army.
	TestTrue(TEXT("saved"), Bench.Save(1, TEXT("Hard")) && !Bench.DiffersFromSaved(1));
	Bench.LearnAll(1, false);
	TestTrue(TEXT("it is no longer as saved"), Bench.DiffersFromSaved(1));
	TestTrue(TEXT("taken by the other side with what it knows"), Bench.Take(2, TEXT("Hard")) && Bench.Knows(2, TEXT("bowyer")) && Is(2, Crossbow, 15, 12, 2) && Is(1, Crossbow, 15, 10, 0));
	TestTrue(TEXT("an army saved before there were any"), Bench.Take(2, TEXT("Old")) && Bench.Alive(2).Num() == 3 && Bench.Army(2).Known.IsEmpty() && Is(2, Infantry, 10, 0, 2));
	Bench.LearnAll(2, true);
	Bench.SetRace(2, TEXT("orcs"));
	TestTrue(TEXT("another race begins without"), Bench.Army(2).Known.IsEmpty() && Test.Match->Side(2)->Known.IsEmpty() && Bench.Lore(2).Contains(TEXT("thump")));
	return true;
}

WAR_TEST(FWarBenchOrdersTest, "Battle.Bench.Orders")
bool FWarBenchOrdersTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	UWarBench& Bench = *Test.World->GetSubsystem<UWarBench>();
	Bench.Open(TEXT("?Bench=1?Army1=dwarves_dwarf-infantry.6?Army2=orcs_goblin.6"), false);
	const auto Off = [&](int32 Side)
	{
		FVector Sum = FVector::ZeroVector;
		for (const UWarUnit* Each : Bench.Alive(Side)) { Sum += Each->Place(); }
		return FVector::Dist2D(Sum / FMath::Max(Bench.Alive(Side).Num(), 1), Test.Match->Side(Side)->StartPoint);
	};
	Bench.Order(2, EWarBenchOrder::Attack);
	Test.Run(3.f);
	TestTrue(FString::Printf(TEXT("only the enemy comes: %.0f and %.0f cm"), Off(1), Off(2)), Bench.IsAttacking(2) && !Bench.IsAttacking(1) && Off(2) > 200.0 && Off(1) < 50.0);
	Bench.Order(2, EWarBenchOrder::Stop);
	Test.Run(1.f);
	const double Stopped = Off(2);
	Test.Run(3.f);
	TestTrue(TEXT("it stops"), !Bench.IsAttacking(2) && FMath::Abs(Off(2) - Stopped) < 60.0);
	Bench.Order(2, EWarBenchOrder::Back);
	TestTrue(TEXT("and goes back"), Test.Until([&] { return Off(2) < 100.0; }, 20.f) >= 0.f);

	Bench.Change(2, TEXT("goblin"), 1);
	Test.Run(1.f);
	TestTrue(TEXT("a change after an order waits"), Bench.IsWaiting() && Bench.Alive(2).Num() == 6);
	TestEqual(TEXT("until they are placed again"), Bench.Place(), 13);
	TestFalse(TEXT("then nothing waits"), Bench.IsWaiting());

	Bench.Order(0, EWarBenchOrder::Attack);
	const float Took = Test.Until([&] { return Bench.Alive(1).IsEmpty() || Bench.Alive(2).IsEmpty(); }, 180.f);
	TestTrue(FString::Printf(TEXT("both attack until one army is left, in %.0f s"), Took), Took > 0.f);
	Test.Run(1.f);
	TestTrue(TEXT("and nobody has won the match"), Test.Match->IsRunning() && !Test.Match->Side(1)->bLost && !Test.Match->Side(2)->bLost);
	TestEqual(TEXT("the same fight again"), Bench.Place(), 13);
	return true;
}

#endif
