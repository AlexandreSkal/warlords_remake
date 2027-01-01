#include "Game/Start/WarSetup.h"

#include "Game/Battle/WarBench.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Start/WarStartMenu.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Game/WarGameMode.h"
#include "Components/BoxComponent.h"
#include "Engine/CollisionProfile.h"
#include "Kismet/GameplayStatics.h"
#include "NavMesh/NavMeshBoundsVolume.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Paths.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	TArray<FName> Names(const TCHAR* Text)
	{
		TArray<FString> Parts;
		FString(Text).ParseIntoArray(Parts, TEXT(" "));
		TArray<FName> Made;
		for (const FString& Each : Parts) { Made.Add(FName(*Each)); }
		return Made;
	}

	int32 PriceOf(TConstArrayView<FName> Types)
	{
		int32 All = 0;
		for (const FName Each : Types) { All += WarSetup::Price(Each); }
		return All;
	}

	struct FSetupWorld : FWarTestWorld
	{
		const FVector At = FVector(3000.f, 0.f, 0.f);

		TArray<UWarUnit*> Units(int32 Side) const
		{
			TArray<UWarUnit*> Found;
			for (UWarBody* Body : Match->Bodies())
			{
				UWarUnit* Unit = Cast<UWarUnit>(Body);
				if (Unit && Unit->GetSide() == Side) { Found.Add(Unit); }
			}
			return Found;
		}

		int32 Count(int32 Side, FName Type) const { return Units(Side).FilterByPredicate([&](const UWarUnit* Each) { return Each->Type == Type; }).Num(); }
	};
}

WAR_TEST(FWarSetupShopTest, "Setup.Shop")
bool FWarSetupShopTest::RunTest(const FString&)
{
	// The lists of 0x441740 and the prices of the unit records.
	TestTrue(TEXT("Dwarves"), WarSetup::Roster(TEXT("dwarves")) == Names(TEXT("dwarven-smith dwarf-runner dwarf-infantry dwarf-crossbow dwarf-berserker ballista runelord")));
	TestTrue(TEXT("Humans"), WarSetup::Roster(TEXT("humans")) == Names(TEXT("peasant eagle pikeman squire mercenary knight knight-lord")));
	TestTrue(TEXT("Orcs"), WarSetup::Roster(TEXT("orcs")) == Names(TEXT("kobold goblin orc wolfrider basilisk troll ogre")));
	TestTrue(TEXT("Minotaurs have only four"), WarSetup::Roster(TEXT("minotaurs")) == Names(TEXT("thrall minotaur basilisk horned-skull")));
	TestEqual(TEXT("an infantryman"), WarSetup::Price(TEXT("dwarf-infantry")), 1);
	TestEqual(TEXT("a RuneLord"), WarSetup::Price(TEXT("runelord")), 5);
	TestEqual(TEXT("a Knight Lord"), WarSetup::Price(TEXT("knight-lord")), 6);
	TestEqual(TEXT("the most"), WarSetup::Most(), 50);
	for (const FName Race : WarBench::Races())
	{
		TestTrue(Race.ToString() + TEXT(" can buy"), WarSetup::Roster(Race).Num() >= 4);
		for (const FName Each : WarSetup::Roster(Race))
		{
			TestTrue(Each.ToString() + TEXT(" has a price"), WarSetup::Price(Each) > 0);
		}
	}

	FWarArmy Army;
	TestTrue(TEXT("read"), FWarArmy::Read(TEXT("dwarves_dwarf-infantry.3_runelord.2_dwarf-crossbow.2"), Army));
	TestEqual(TEXT("3 + 10 + 4"), WarSetup::Spent(Army), 17);
	WarSetup::Fit(Army, 17);
	TestEqual(TEXT("all paid"), WarSetup::Spent(Army), 17);
	WarSetup::Fit(Army, 12);
	TestEqual(TEXT("the last go first, and only as many as must"), Army.Text(), FString(TEXT("dwarves_dwarf-infantry.3_runelord.1")));
	FWarArmy::Read(TEXT("dwarves_knight.1_dwarf-lord.1_dwarf-infantry.2"), Army);
	WarSetup::Fit(Army, 50);
	TestEqual(TEXT("nothing that is not for sale"), Army.Text(), FString(TEXT("dwarves_dwarf-infantry.2")));
	return true;
}

WAR_TEST(FWarSetupComputerTest, "Setup.Computer")
bool FWarSetupComputerTest::RunTest(const FString&)
{
	FRandomStream Dice(3);
	const FName Race = TEXT("dwarves");
	TestTrue(TEXT("no points, no units"), WarSetup::Computer(Race, 0, false, Dice).IsEmpty());
	TestTrue(TEXT("the first point is a builder"), WarSetup::Computer(Race, 1, false, Dice) == Names(TEXT("dwarven-smith")));
	TSet<FString> Seen;
	for (int32 Try = 0; Try < 200; ++Try)
	{
		TArray<FName> Bought = WarSetup::Computer(Race, 9, false, Dice); // one group of 8 after the builder
		TestTrue(TEXT("nine points"), Bought[0] == TEXT("dwarven-smith") && PriceOf(Bought) == 9);
		Bought.RemoveAt(0);
		Seen.Add(FString::JoinBy(Bought, TEXT(" "), [](FName Each) { return Each.ToString(); }));
		TestEqual(TEXT("fifty points"), PriceOf(WarSetup::Computer(Race, 50, false, Dice)), 50);
		TestEqual(TEXT("the Squire has half, and the builder"), PriceOf(WarSetup::Computer(Race, 20, true, Dice)), 11);
	}
	TestTrue(TEXT("one of the four groups of WBC2"), Seen.Num() == 4 && Seen.Contains(TEXT("dwarf-berserker ballista")) && Seen.Contains(TEXT("dwarf-lord dwarf-crossbow dwarven-smith"))
		&& Seen.Contains(TEXT("runelord dwarf-crossbow dwarf-runner")) && Seen.Contains(TEXT("dwarf-lord dwarf-crossbow dwarf-runner")));
	for (const FName Each : WarBench::Races())
	{
		const TArray<FName> Bought = WarSetup::Computer(Each, 50, false, Dice);
		TestTrue(Each.ToString() + TEXT(" buys what there is"), Bought.Num() > 5 && Bought.Num() <= 50 && !Bought.ContainsByPredicate([](FName Type) { return !FWarCatalog::Get().Unit(Type); }));
	}
	return true;
}

WAR_TEST(FWarSetupPlacesTest, "Setup.Places")
bool FWarSetupPlacesTest::RunTest(const FString&)
{
	FSetupWorld Test;
	AWarGameMode::Found(*Test.Match, 1, Test.At, false);
	AWarGameMode::PlaceTowers(*Test.Match, 1, Test.At);
	TArray<FName> Types;
	for (int32 Index = 0; Index < 50; ++Index) { Types.Add(Index < 8 ? TEXT("ballista") : TEXT("dwarf-infantry")); }
	const TArray<UWarUnit*> Made = WarSetup::PutAround(*Test.Match, 1, Types, Test.At);
	TestTrue(TEXT("all fifty"), Made.Num() == 50 && !Made.Contains(nullptr));
	Test.Run(War::StepSeconds);
	double Farthest = 0.0;
	for (const UWarUnit* Each : Made)
	{
		if (!Each) { continue; }
		Farthest = FMath::Max(Farthest, FVector::Dist2D(Each->Place(), Test.At));
		for (const UWarBody* Other : Test.Match->Bodies())
		{
			if (Other != Each)
			{
				TestTrue(FString::Printf(TEXT("%s clear of %s"), *Each->Type.ToString(), *Other->Type.ToString()), Other->DistanceTo(Each->Place()) >= Each->Radius());
			}
		}
	}
	TestTrue(FString::Printf(TEXT("beside the hero: %.0f cm"), Farthest), Farthest > 0.0 && Farthest < 2500.0);
	return true;
}

WAR_TEST(FWarSetupGroundTest, "Setup.Ground")
bool FWarSetupGroundTest::RunTest(const FString&)
{
	// Rocks stand for all that cuts the nav mesh: woods, water, cliffs. Within the closed ring the ground is free but out of reach.
	FSetupWorld Test;
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
	const auto Rock = [&](const FVector& Middle, const FVector& Size)
	{
		AStaticMeshActor* Made = Test.World->SpawnActor<AStaticMeshActor>(FVector(Middle.X, Middle.Y, Size.Z * 0.5), FRotator::ZeroRotator);
		Made->SetMobility(EComponentMobility::Movable);
		Made->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
		Made->SetActorScale3D(Size / 100.0);
	};
	const FBox2D Ring(FVector2D(3500.0, -1000.0), FVector2D(5500.0, 1000.0));
	for (const double Way : {-1.0, 1.0})
	{
		Rock(FVector(4500.0 + Way * 950.0, 0.0, 0.0), FVector(100.0, 2000.0, 600.0));
		Rock(FVector(4500.0, Way * 950.0, 0.0), FVector(2000.0, 100.0, 600.0));
	}
	ANavMeshBoundsVolume* Bounds = Test.World->SpawnActor<ANavMeshBoundsVolume>();
	UBoxComponent* Box = NewObject<UBoxComponent>(Bounds); // a volume gets its brush only in the editor
	Box->SetBoxExtent(FVector(9000.f, 5000.f, 1000.f));
	Box->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	Box->RegisterComponent();
	Nav->OnNavigationBoundsUpdated(Bounds);
	FNavLocation Inside;
	const bool bBuilt = Test.Until([&]
	{
		FPlatformProcess::Sleep(0.002f);
		return Test.Match->Seconds() > 1.0 && !Nav->IsNavigationBuildInProgress() && Nav->ProjectPointToNavigation(FVector(4500.f, 0.f, 0.f), Inside, FVector(50.f, 50.f, 200.f));
	}, 60.f) >= 0.f;
	if (!TestTrue(TEXT("the nav mesh is there, in the ring too"), bBuilt))
	{
		return false;
	}
	TArray<FName> Types;
	Types.Init(TEXT("dwarf-infantry"), 50);
	const TArray<UWarUnit*> Made = WarSetup::PutAround(*Test.Match, 1, Types, Test.At);
	TestFalse(TEXT("all find room"), Made.Contains(nullptr));
	for (const UWarUnit* Each : Made)
	{
		TestTrue(TEXT("none on the rocks or behind them"), Each && !Ring.IsInside(FVector2D(Each->Place())) && Each->Place().Z < 300.0);
	}
	return true;
}

WAR_TEST(FWarSetupGiveTest, "Setup.Give")
bool FWarSetupGiveTest::RunTest(const FString&)
{
	for (const TCHAR* Options : {TEXT(""), TEXT("?Setup=0?SetupArmy=dwarves_dwarf-infantry.3")})
	{
		FSetupWorld Test;
		AWarGameMode::Found(*Test.Match, 1, Test.At, false);
		AWarGameMode::Found(*Test.Match, 2, -Test.At, true);
		WarSetup::Give(*Test.Match, 1, Options);
		WarSetup::Give(*Test.Match, 2, Options);
		TestTrue(TEXT("without points a match is as it was"), Test.Units(1).Num() == 2 && Test.Units(2).Num() == 2);
	}
	FSetupWorld Test;
	AWarGameMode::Found(*Test.Match, 1, Test.At, false);
	AWarGameMode::Found(*Test.Match, 2, -Test.At, true, nullptr, TEXT("lord"));
	const FString Options = TEXT("?Setup=20?SetupArmy=dwarves_dwarf-infantry.3_runelord.1_ballista.9");
	WarSetup::Give(*Test.Match, 1, Options);
	WarSetup::Give(*Test.Match, 2, Options);
	TestTrue(TEXT("what was chosen, as far as it is paid"), Test.Count(1, TEXT("dwarf-infantry")) == 3 && Test.Count(1, TEXT("runelord")) == 1 && Test.Count(1, TEXT("ballista")) == 3);
	TestTrue(TEXT("beside hero and builder"), Test.Count(1, TEXT("dwarf-hero")) == 1 && Test.Count(1, TEXT("dwarven-smith")) == 1 && Test.Units(1).Num() == 9);
	TArray<FName> His;
	for (const UWarUnit* Each : Test.Units(2)) { His.Add(Each->Type); }
	His.RemoveSingle(TEXT("dwarf-hero"));
	His.RemoveSingle(TEXT("dwarven-smith"));
	TestEqual(TEXT("the computer spends its own twenty"), PriceOf(His), 20);
	TestTrue(TEXT("the stock stays"), Test.Match->Side(1)->Stock == FWarCost{300, 300, 300, 300} && Test.Match->Side(2)->Stock == FWarCost{300, 300, 300, 300});
	TestTrue(TEXT("written down"), Test.Match->Side(1)->SetupPoints == 20 && Test.Match->Side(2)->SetupPoints == 20);

	Test.Run(1.f);
	TestTrue(TEXT("they take nothing of the army limit, nor do those of a computer"), Test.Match->Side(1)->ArmyUsed == 1 && Test.Match->Side(2)->ArmyUsed == 1); // the first builder

	AddExpectedError(TEXT("cannot buy"), EAutomationExpectedErrorFlags::Contains, 1);
	FSetupWorld Other;
	AWarGameMode::Found(*Other.Match, 1, Other.At, false, nullptr, NAME_None, TEXT("humans"));
	WarSetup::Give(*Other.Match, 1, Options);
	TestEqual(TEXT("an army of another race stays at home"), Other.Units(1).Num(), 2);
	return true;
}

WAR_TEST(FWarSetupRetinueTest, "Setup.Retinue")
bool FWarSetupRetinueTest::RunTest(const FString&)
{
	FSetupWorld Test;
	UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
	Heroes.Open(1, TEXT("dwarf-hero"), FString());
	Heroes.Change([](FWarHero& Hero)
	{
		const auto Add = [&](const TCHAR* Type, int32 Level, int32 Experience)
		{
			FWarVeteran& Who = Hero.Retinue.Members.AddDefaulted_GetRef();
			Who.Type = Type;
			Who.Id = Hero.Retinue.Members.Num();
			Who.Name = FString::Printf(TEXT("Khor %d"), Level);
			Who.Level = Level;
			Who.Experience = Experience;
		};
		Add(TEXT("dwarf-infantry"), 5, 45); // 2 points
		Add(TEXT("runelord"), 3, 12);       // 5
		Add(TEXT("dwarf-lord"), 1, 1);      // 5
	});
	AWarGameMode::Found(*Test.Match, 1, Test.At, false, Heroes.Own());
	AWarGameMode::Found(*Test.Match, 2, -Test.At, true, nullptr, TEXT("lord"));
	// 2 + 5, and of the army what the other 2 points pay; nobody twice, and nobody who is not there.
	const FString Options = TEXT("?Setup=9?SetupRetinue=1.3.1.7.0?SetupArmy=dwarves_dwarf-infantry.3_ballista.1");
	WarSetup::Give(*Test.Match, 1, Options);
	WarSetup::Give(*Test.Match, 2, Options);
	const auto Named = [&](const TCHAR* Name) { UWarUnit** Found = Test.Units(1).FindByPredicate([&](const UWarUnit* Each) { return Each->OwnName == Name; }); return Found ? *Found : nullptr; };
	const UWarUnit* First = Named(TEXT("Khor 5"));
	const UWarUnit* Lord = Named(TEXT("Khor 1"));
	TestTrue(TEXT("he comes as he left"), First && First->Veteran == 0 && First->Type == TEXT("dwarf-infantry") && First->Level == 5 && First->Experience == 45);
	TestTrue(TEXT("no Training for who has learned"), Lord && Lord->Veteran == 2 && Lord->Experience == 1);
	TestTrue(TEXT("who was not called stays at home"), Test.Count(1, TEXT("runelord")) == 0);
	TestTrue(TEXT("the army has the two points that are left"), Test.Count(1, TEXT("ballista")) == 0 && Test.Count(1, TEXT("dwarf-infantry")) == 3 && Test.Units(1).Num() == 6);
	TestFalse(TEXT("a computer has none"), Test.Units(2).ContainsByPredicate([](const UWarUnit* Each) { return Each->Veteran != INDEX_NONE; }));
	Test.Run(1.f);
	TestEqual(TEXT("they take nothing of the army limit"), Test.Match->Side(1)->ArmyUsed, 1);
	return true;
}

WAR_TEST(FWarSetupMenuTest, "Setup.Menu")
bool FWarSetupMenuTest::RunTest(const FString&)
{
	const auto Option = [](const FString& Options, const TCHAR* Key) { return UGameplayStatics::ParseOption(TEXT("?") + Options, Key); };
	const TCHAR* Section = TEXT("WarlordsSetupTest");
	GConfig->EmptySection(Section, GGameUserSettingsIni);
	FString Went;
	const auto Open = [&](FWarTestWorld& World, bool bRemember) -> UWarStartMenu&
	{
		UWarStartMenu& Menu = *World.World->GetSubsystem<UWarStartMenu>();
		Menu.OwnFile = FPaths::ProjectIntermediateDir() / TEXT("NoLayoutsOfTheSetupTest.json");
		Menu.SettingsSection = Section;
		Menu.Ask(TEXT("L_Match"), bRemember, [&](const FString&, const FString& Options) { Went = Options; });
		return Menu;
	};
	{
		FWarTestWorld Test;
		UWarStartMenu& Menu = Open(Test, false);
		TestTrue(TEXT("no points at first"), Menu.SetupPoints() == 0 && Menu.SetupArmy().Size() == 0);
		TestFalse(TEXT("so nothing can be bought"), Menu.ChangeTroop(TEXT("dwarf-infantry"), 1));
		Menu.Begin();
		TestTrue(TEXT("and the match is as it was"), Option(Went, TEXT("Setup")).IsEmpty() && Option(Went, TEXT("SetupArmy")).IsEmpty());
	}
	{
		FWarTestWorld Test;
		UWarStartMenu& Menu = Open(Test, true);
		Menu.ChangeSetup(-5);
		TestEqual(TEXT("not below none"), Menu.SetupPoints(), 0);
		Menu.ChangeSetup(60);
		TestEqual(TEXT("nor above fifty"), Menu.SetupPoints(), 50);
		Menu.ChangeSetup(-42);
		TestTrue(TEXT("one at a time"), Menu.ChangeTroop(TEXT("runelord"), 1) && Menu.ChangeTroop(TEXT("dwarf-crossbow"), 1) && Menu.SetupLeft() == 1);
		TestFalse(TEXT("not without the points"), Menu.ChangeTroop(TEXT("dwarf-crossbow"), 1));
		TestFalse(TEXT("nor one of another race"), Menu.ChangeTroop(TEXT("peasant"), 1));
		TestTrue(TEXT("the last point"), Menu.ChangeTroop(TEXT("dwarf-runner"), 1) && Menu.SetupLeft() == 0);
		TestTrue(TEXT("one less"), Menu.ChangeTroop(TEXT("dwarf-runner"), -1) && !Menu.ChangeTroop(TEXT("dwarf-runner"), -1));
		Menu.ChangeSetup(-2);
		TestEqual(TEXT("fewer points send the last home"), Menu.SetupArmy().Text(), FString(TEXT("dwarves_runelord.1")));
		Menu.ChooseRace(TEXT("orcs"));
		TestTrue(TEXT("another race has its own"), Menu.SetupArmy().Size() == 0 && Menu.ChangeTroop(TEXT("ogre"), 1));
		Menu.Begin();
		TestTrue(TEXT("the map hears of it"), Option(Went, TEXT("Setup")) == TEXT("6") && Option(Went, TEXT("SetupArmy")) == TEXT("orcs_ogre.1"));
	}
	{
		FWarTestWorld Test;
		UWarStartMenu& Menu = Open(Test, true);
		TestTrue(TEXT("remembered for the next match"), Menu.SetupPoints() == 6 && Menu.SetupArmy().Text() == TEXT("dwarves_runelord.1"));
		Menu.ChooseRace(TEXT("orcs"));
		TestEqual(TEXT("for each race"), Menu.SetupArmy().Text(), FString(TEXT("orcs_ogre.1")));
		Menu.EmptySetup();
		TestTrue(TEXT("all sent home"), Menu.SetupArmy().Size() == 0 && Menu.SetupPoints() == 6);
		Menu.Choose(Menu.Layouts().IndexOfByPredicate([](const FWarLayout& Each) { return Each.bBench; }));
		Menu.Begin();
		TestTrue(TEXT("two armies without bases have none"), Option(Went, TEXT("Setup")).IsEmpty());
	}
	{
		// The retinue of the saved hero: 2 points for an infantryman of level 5, 5 for a RuneLord, 5 for a Dwarf Lord.
		const FString Slot(TEXT("WarlordsSetupRetinueTest"));
		UWarHeroSave* Save = NewObject<UWarHeroSave>();
		FWarHero Hero;
		for (const TPair<FName, int32>& Each : {TPair<FName, int32>(TEXT("dwarf-infantry"), 5), TPair<FName, int32>(TEXT("runelord"), 3), TPair<FName, int32>(TEXT("dwarf-lord"), 1)})
		{
			FWarVeteran& Who = Hero.Retinue.Members.AddDefaulted_GetRef();
			Who.Id = Hero.Retinue.Members.Num() + 3; // 4, 5, 6
			Who.Type = Each.Key;
			Who.Level = Each.Value;
		}
		Save->Heroes.Add(TEXT("dwarf-hero"), Hero);
		FWarHero Chief;
		FWarVeteran& Troll = Chief.Retinue.Members.AddDefaulted_GetRef();
		Troll.Id = 9;
		Troll.Type = TEXT("troll");
		Troll.Level = 3;
		Save->Heroes.Add(TEXT("orc-hero"), Chief);
		UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
		FWarTestWorld Test;
		UWarStartMenu& Menu = *Test.World->GetSubsystem<UWarStartMenu>();
		Menu.HeroSlot = Slot;
		Open(Test, false);
		Menu.ChangeSetup(9);
		TestEqual(TEXT("his three"), Menu.Retinue().Members.Num(), 3);
		Menu.Call(2);
		Menu.ChooseRace(TEXT("orcs"));
		TestTrue(TEXT("the hero of another race has his own, and nobody is called"), Menu.Retinue().Members.Num() == 1 && Menu.Retinue().Members[0].Type == TEXT("troll") && !Menu.IsCalled(2) && Menu.SetupLeft() == 9);
		Menu.ChooseRace(TEXT("humans"));
		TestTrue(TEXT("or none"), Menu.Retinue().Members.IsEmpty());
		Menu.ChooseRace(TEXT("dark-dwarves"));
		TestTrue(TEXT("who only borrows the Dwarf hero has not his men"), Menu.Retinue().Members.IsEmpty());
		TestEqual(TEXT("nor his save"), UWarHeroes::SlotOf(Slot, TEXT("dark-dwarves")), Slot + TEXT("-dark-dwarves"));
		TestTrue(TEXT("the others share one"), UWarHeroes::SlotOf(Slot, TEXT("dwarves")) == Slot && UWarHeroes::SlotOf(Slot, TEXT("wood-elves")) == Slot && UWarHeroes::SlotOf(FString(), TEXT("fey")).IsEmpty());
		Menu.ChooseRace(TEXT("dwarves"));
		TestTrue(TEXT("two are paid"), Menu.Call(2) && Menu.Call(0) && Menu.SetupLeft() == 2 && Menu.IsCalled(2) && Menu.IsCalled(0));
		TestFalse(TEXT("the third is not, nor one who is not there"), Menu.Call(1) || Menu.Call(5) || Menu.IsCalled(1));
		TestTrue(TEXT("the army gets what is left"), Menu.ChangeTroop(TEXT("dwarf-infantry"), 1) && Menu.ChangeTroop(TEXT("dwarf-runner"), 1) && !Menu.ChangeTroop(TEXT("dwarf-runner"), 1));
		Menu.ChangeSetup(-1);
		TestTrue(TEXT("with fewer points the army goes first"), Menu.SetupArmy().Text() == TEXT("dwarves_dwarf-infantry.1") && Menu.IsCalled(0) && Menu.SetupLeft() == 0);
		Menu.ChangeSetup(-2);
		TestTrue(TEXT("then the last who was called"), Menu.IsCalled(2) && !Menu.IsCalled(0) && Menu.SetupArmy().Text() == TEXT("dwarves_dwarf-infantry.1") && Menu.SetupLeft() == 0);
		Menu.ChangeTroop(TEXT("dwarf-infantry"), -1);
		Menu.ChangeSetup(1);
		Menu.Call(0);
		Menu.Switch(EWarCheat(0));
		TestTrue(TEXT("his hero stays out of a test, and so do they"), Menu.Retinue().Members.IsEmpty() && Menu.SetupLeft() == 7 && Menu.ChangeTroop(TEXT("dwarf-infantry"), 1));
		Menu.Switch(EWarCheat(0));
		TestTrue(TEXT("back, they are called still and the army pays"), Menu.IsCalled(0) && Menu.SetupLeft() == 0 && Menu.SetupArmy().Size() == 0);
		Menu.Begin();
		TestTrue(TEXT("the map hears who comes: ") + Went, Option(Went, TEXT("Setup")) == TEXT("7") && Option(Went, TEXT("SetupRetinue")) == TEXT("6.4"));
		Open(Test, false);
		TestTrue(TEXT("the next time all are at home"), Menu.Retinue().Members.Num() == 3 && !Menu.IsCalled(0) && !Menu.IsCalled(2));
		Menu.ChangeSetup(7);
		Menu.Call(0);
		TestTrue(TEXT("and home again"), Menu.Call(0) && !Menu.IsCalled(0) && Menu.SetupLeft() == 7);
		Menu.Call(0);
		Menu.EmptySetup();
		TestEqual(TEXT("none at all"), Menu.SetupLeft(), 7);
		UGameplayStatics::DeleteGameInSlot(Slot, 0);
	}
	GConfig->EmptySection(Section, GGameUserSettingsIni);
	return true;
}

#endif
