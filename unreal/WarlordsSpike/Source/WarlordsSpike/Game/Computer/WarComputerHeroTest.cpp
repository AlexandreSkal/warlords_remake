#include "Game/Computer/WarComputerHero.h"

#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"

#if WITH_DEV_AUTOMATION_TESTS

WAR_TEST(FWarComputerHeroLevelTest, "Computer.HeroLevel")
bool FWarComputerHeroLevelTest::RunTest(const FString&)
{
	FRandomStream Dice(7);
	struct FRow { int32 Players, Least, Most; };
	for (const FRow& Row : {FRow{0, 3, 5}, {1, 3, 5}, {3, 3, 5}, {4, 3, 6}, {20, 18, 22}, {50, 48, 50}})
	{
		TSet<int32> Seen;
		for (int32 Try = 0; Try < 300; ++Try)
		{
			Seen.Add(WarComputerHero::Level(Row.Players, 1.f, Dice));
		}
		Seen.Sort([](int32 A, int32 B) { return A < B; });
		const TArray<int32> Levels = Seen.Array();
		TestTrue(FString::Printf(TEXT("against level %d he has every level from %d to %d"), Row.Players, Row.Least, Row.Most),
			Levels.Num() == Row.Most - Row.Least + 1 && Levels[0] == Row.Least && Levels.Last() == Row.Most);
	}
	return true;
}

WAR_TEST(FWarComputerHeroMadeTest, "Computer.HeroMade")
bool FWarComputerHeroMadeTest::RunTest(const FString&)
{
	const FWarUnitType& Base = *FWarCatalog::Get().Unit(TEXT("dwarf-hero"));
	FRandomStream Dice(7);
	TMap<FName, int32> Classes;
	// The least and the most of what the rules of WBC2 can give a Fighter: Strength, Combat, Health and Speed.
	struct FRow { int32 Level, Experience, Str[2], Combat[2], Health[2], Speed[2]; };
	const FRow Rows[] = {{3, 20, {5, 6}, {14, 18}, {12, 16}, {12, 16}}, {20, 1800, {5, 8}, {27, 40}, {25, 38}, {19, 32}}};
	const auto Within = [](int32 Value, const int32 (&Range)[2]) { return Value >= Range[0] && Value <= Range[1]; };
	for (const FRow& Row : Rows)
	{
		TSet<int32> Combats;
		for (int32 Try = 0; Try < 400; ++Try)
		{
			const FWarHero Hero = WarComputerHero::Make(Base, TEXT("dwarves"), Row.Level, Dice);
			const FWarUnitType Now = Hero.Grown(Base);
			++Classes.FindOrAdd(Hero.Class);
			if (Hero.Level != Row.Level || Hero.Experience != Row.Experience || Hero.Points != 0)
			{
				AddError(TEXT("not his level"));
				return false;
			}
			if (Hero.Class == TEXT("fighter"))
			{
				Combats.Add(Now.Combat);
				if (Hero.Profession != TEXT("warrior") || !Within(Now.Attributes[0], Row.Str) || !Within(Now.Combat, Row.Combat) || !Within(Now.Skill(EWarSkill::Health), Row.Health) || !Within(Now.Speed, Row.Speed)
					|| Now.Damage != 5 + Now.Attributes[0] + Now.Combat || Now.Armor[0] != 3)
				{
					AddError(FString::Printf(TEXT("a Fighter of level %d with Strength %d Combat %d Health %d Speed %d damage %d"), Row.Level, Now.Attributes[0], Now.Combat, Now.Skill(EWarSkill::Health), Now.Speed, Now.Damage));
					return false;
				}
			}
			else if (Hero.Class == TEXT("merchant") && Now.Skill(EWarSkill::Merchant) < 24)
			{
				AddError(FString::Printf(TEXT("a Merchant with only %d Merchant"), Now.Skill(EWarSkill::Merchant)));
			}
		}
		TestTrue(TEXT("they differ"), Combats.Num() > 2);
	}
	TestTrue(FString::Printf(TEXT("half Runemasters, a quarter Fighters, a quarter Merchants: %d %d %d"), Classes.FindRef(TEXT("runemaster")), Classes.FindRef(TEXT("fighter")), Classes.FindRef(TEXT("merchant"))),
		FMath::Abs(Classes.FindRef(TEXT("runemaster")) - 400) < 60 && FMath::Abs(Classes.FindRef(TEXT("fighter")) - 200) < 60 && Classes.Num() == 3);
	FRandomStream One(3), Same(3);
	const FWarUnitType First = WarComputerHero::Make(Base, TEXT("dwarves"), 20, One).Grown(Base), Second = WarComputerHero::Make(Base, TEXT("dwarves"), 20, Same).Grown(Base);
	TestTrue(TEXT("the same dice make the same hero"), FMemory::Memcmp(First.Skills, Second.Skills, sizeof(First.Skills)) == 0);
	return true;
}

WAR_TEST(FWarComputerHeroStartTest, "Computer.HeroStart")
bool FWarComputerHeroStartTest::RunTest(const FString&)
{
	FWarTestWorld Test;
	FWarHero Mine;
	Mine.Learn(*FWarCatalog::Get().Unit(TEXT("dwarf-hero")), 1800);
	AWarGameMode::Found(*Test.Match, 1, FVector(-3000.f, 0.f, 0.f), false, &Mine);
	AWarGameMode::Found(*Test.Match, 2, FVector(3000.f, 0.f, 0.f), true);
	const UWarUnit* His = Test.Match->Hero(2);
	TestEqual(TEXT("the player's is his own"), Test.Match->Hero(1)->Learned().Level, 20);
	TestTrue(TEXT("the computer's is as high"), His->Learned().Level >= 18 && His->Learned().Level <= 22 && !His->Learned().Class.IsNone());
	const FWarFighter Now = Test.World->GetSubsystem<UWarCombat>()->Fighter(*His);
	const FWarUnitType& Beginner = *FWarCatalog::Get().Unit(TEXT("dwarf-hero"));
	TestTrue(FString::Printf(TEXT("and fights and stands like it: %s, level %d, Combat %d in a fight and %d on his sheet, %.0f hits and %.0f on his sheet, a beginner %.0f"), *His->Learned().Class.ToString(), His->Learned().Level, Now.Combat, His->UnitType().Combat, His->MaxHits, float(His->UnitType().Hits), float(Beginner.Hits)),
		Now.Combat == His->UnitType().Combat && His->MaxHits == His->UnitType().Hits && His->MaxHits > Beginner.Hits);
	TestEqual(TEXT("he is worth his level and 1"), UWarExperience::Worth(*His), His->Learned().Level + 1);
	return true;
}

#endif
