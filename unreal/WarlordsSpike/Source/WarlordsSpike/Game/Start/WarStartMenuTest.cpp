#include "Game/Start/WarStartMenu.h"

#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	struct FTestsWorld : FWarTestWorld
	{
		UWarBuildings& Works;
		AWarSide& Side;

		FTestsWorld() : Works(*World->GetSubsystem<UWarBuildings>()), Side(*Match->Side(1)) { Side.Stock = FWarCost(); }

		FString Ask(FName Verb, FName What, UWarBody* Subject = nullptr, const FVector& At = FVector::ZeroVector, UWarUnit* Builder = nullptr, int32 Number = 0)
		{
			FWarCommand Command;
			Command.Verb = Verb;
			Command.What = What;
			Command.Subject = Subject;
			Command.Place = At;
			Command.Number = Number;
			if (Builder)
			{
				Command.Units.Add(Builder);
			}
			return Match->Command(1, Command);
		}

		int32 Count(FName Type, int32 Of = 1) const
		{
			return Match->Bodies().FilterByPredicate([&](const UWarBody* Each) { return Each->Type == Type && Each->GetSide() == Of; }).Num();
		}
	};

	/** The menu with own layouts in a file of the test. */
	struct FMenuWorld : FWarTestWorld
	{
		UWarStartMenu& Menu;
		FString Map, Options;

		explicit FMenuWorld(bool bFresh = true) : Menu(*World->GetSubsystem<UWarStartMenu>())
		{
			Menu.OwnFile = FPaths::ProjectIntermediateDir() / TEXT("TestLayoutsOfTheTest.json");
			if (bFresh)
			{
				IFileManager::Get().Delete(*Menu.OwnFile);
			}
			Menu.Ask(TEXT("L_Match"), false, [this](const FString& InMap, const FString& InOptions) { Map = InMap; Options = InOptions; });
		}

		void Choose(const TCHAR* Name) { Menu.Choose(Menu.Layouts().IndexOfByPredicate([&](const FWarLayout& Each) { return Each.Name == Name; })); }
	};

	/** What a map gets of the options in its address. */
	FString Option(const FString& Options, const TCHAR* Key) { return UGameplayStatics::ParseOption(TEXT("?") + Options, Key); }
}

WAR_TEST(FWarCheatBuildTest, "Start.Build")
bool FWarCheatBuildTest::RunTest(const FString&)
{
	FTestsWorld Test;
	UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 0.f, 0.f);
	const FVector Far(6000.f, 0.f, 0.f);
	TestFalse(TEXT("a match has its prices"), Test.Ask(TEXT("place"), TEXT("citadel"), nullptr, Far, Smith).IsEmpty());

	TestTrue(TEXT("the options switch the rules off"), UWarStartMenu::Apply(TEXT("?Free=1?Instant=1?Unlocked=1?NoLimit=1"), Test.Side));
	TestEqual(TEXT("placed without a stock"), Test.Ask(TEXT("place"), TEXT("citadel"), nullptr, Far, Smith), FString());
	TestTrue(TEXT("it stands at once"), Test.Works.HasFinished(1, TEXT("citadel")));
	TestTrue(TEXT("and the builder stayed where he was"), FVector::Dist2D(Smith->Place(), FVector::ZeroVector) < 50.f && !Smith->Now());
	TestTrue(TEXT("the stock is as it was"), Test.Side.Stock == FWarCost());
	TestEqual(TEXT("a place that is taken stays taken"), Test.Ask(TEXT("place"), TEXT("armory"), nullptr, Far, Smith), TEXT("Another building is in the way"));
	TestEqual(TEXT("nor does it go without a builder"), Test.Ask(TEXT("place"), TEXT("armory"), nullptr, -Far), TEXT("Needs a unit that can build this"));
	return true;
}

WAR_TEST(FWarCheatRulesTest, "Start.Rules")
bool FWarCheatRulesTest::RunTest(const FString&)
{
	// Each on its own. Every building and what it makes, with nothing else on the map.
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		if (Each.Value.Race != TEXT("dwarves"))
		{
			continue;
		}
		FTestsWorld Test;
		UWarStartMenu::Apply(TEXT("?Free=1?Instant=1?Unlocked=1?NoLimit=1"), Test.Side);
		TestEqual(Each.Key.ToString() + TEXT(" may be built"), Test.Works.WhyNotBuild(1, Each.Key), FString());
		UWarBuilding* Made = Test.Works.SpawnBuilding(Each.Key, 1, FVector::ZeroVector, 0, true);
		Test.Run(War::StepSeconds);
		for (const FWarOffer& Offer : Made->Plan().Trains)
		{
			const int32 Had = Test.Count(Offer.Id);
			TestEqual(Offer.Id.ToString() + TEXT(" may be trained"), Test.Ask(TEXT("train"), Offer.Id, Made), FString());
			Test.Run(0.2f);
			TestEqual(Offer.Id.ToString() + TEXT(" is there"), Test.Count(Offer.Id), Had + 1);
		}
		if (Made->Plan().Levels.Num() > 1)
		{
			TestEqual(TEXT("a higher level"), Test.Ask(TEXT("upgrade"), NAME_None, Made), FString());
			Test.Run(0.2f);
			TestEqual(TEXT("at once"), Made->Level, 2);
		}
	}

	FTestsWorld Test;
	UWarBuilding* Armory = Test.Works.SpawnBuilding(TEXT("armory"), 1, FVector::ZeroVector, 0, true);
	const FWarOffer& Runner = *Armory->Plan().Training(TEXT("dwarf-runner"));
	Test.Works.SpawnBuilding(TEXT("citadel"), 1, FVector(4000.f, 0.f, 0.f), 0, true);
	Test.Run(War::StepSeconds);
	const int32 Limit = Test.Side.ArmyLimit;
	TestFalse(TEXT("only in a test"), Test.Ask(TEXT("cheat"), TEXT("Free"), nullptr, FVector::ZeroVector, nullptr, 1).IsEmpty() || Test.Side.Cheats);
	Test.Side.bTest = true;
	TestTrue(TEXT("no such rule"), !Test.Ask(TEXT("cheat"), TEXT("Wings"), nullptr, FVector::ZeroVector, nullptr, 1).IsEmpty());
	TestEqual(TEXT("free"), Test.Ask(TEXT("cheat"), TEXT("Free"), nullptr, FVector::ZeroVector, nullptr, 1), FString());
	TestTrue(TEXT("free alone"), Test.Side.Has(EWarCheat::Free) && !Test.Side.Has(EWarCheat::Instant));
	TestEqual(TEXT("it takes its time"), Test.Ask(TEXT("train"), Runner.Id, Armory), FString());
	Test.Run(1.f);
	TestEqual(TEXT("so it is not there yet"), Test.Count(Runner.Id), 0);
	TestEqual(TEXT("the army limit holds"), Test.Side.ArmyLimit, Limit);
	Test.Ask(TEXT("cheat"), TEXT("NoLimit"), nullptr, FVector::ZeroVector, nullptr, 1);
	Test.Run(War::StepSeconds);
	TestTrue(TEXT("until it is off"), Test.Side.ArmyLimit > 5000);
	Test.Ask(TEXT("cheat"), TEXT("Free"), nullptr, FVector::ZeroVector, nullptr, 0);
	TestFalse(TEXT("on again, it must be paid"), Test.Ask(TEXT("train"), Runner.Id, Armory).IsEmpty());
	TestTrue(TEXT("the other side has its rules"), !Test.Match->Side(2)->Cheats && !(Test.Works.Price(2, Runner.Cost) == FWarCost()));

	// Over and over at once would drown the map.
	Test.Ask(TEXT("cancel"), NAME_None, Armory, FVector::ZeroVector, nullptr, -1);
	Test.Ask(TEXT("cheat"), TEXT("Free"), nullptr, FVector::ZeroVector, nullptr, 1);
	Test.Ask(TEXT("cheat"), TEXT("Instant"), nullptr, FVector::ZeroVector, nullptr, 1);
	Test.Ask(TEXT("train"), Runner.Id, Armory, FVector::ZeroVector, nullptr, 1);
	Test.Run(5.f);
	const int32 Came = Test.Count(Runner.Id);
	TestTrue(FString::Printf(TEXT("about one each second: %d"), Came), Came >= 3 && Came <= 6);
	return true;
}

WAR_TEST(FWarStartMenuTest, "Start.Menu")
bool FWarStartMenuTest::RunTest(const FString&)
{
	TestTrue(TEXT("a map opened by hand has the menu"), UWarStartMenu::Wanted(TEXT(""), false) && UWarStartMenu::Wanted(TEXT("?Name=Player"), false));
	TestFalse(TEXT("a script has none"), UWarStartMenu::Wanted(TEXT(""), true));
	for (const TCHAR* Each : {TEXT("?Level=lord"), TEXT("?Hero=none"), TEXT("?Computers=1"), TEXT("?Battle=500"), TEXT("?Layout=1"), TEXT("?Free=1")})
	{
		TestFalse(FString(Each) + TEXT(" says what to play"), UWarStartMenu::Wanted(Each, false));
	}
	TestTrue(TEXT("unless it is asked for"), UWarStartMenu::Wanted(TEXT("?Menu=1?Hero=none"), true));

	FMenuWorld Test;
	UWarStartMenu& Menu = Test.Menu;
	if (!TestTrue(TEXT("it asks, with layouts to choose from"), Menu.IsAsking() && Menu.Layouts().Num() >= 5))
	{
		return false;
	}
	TestTrue(TEXT("the match first, and no test"), Menu.Chosen() == 0 && !Menu.Now().IsTest() && Menu.Now().Opponent == TEXT("ask"));
	Menu.Begin();
	TestTrue(TEXT("on the map it stands on"), Test.Map == TEXT("L_Match") && !UWarStartMenu::IsTest(TEXT("?") + Test.Options) && !UWarStartMenu::Wanted(TEXT("?") + Test.Options, false));
	TestTrue(TEXT("with the own hero, and the level asked"), Option(Test.Options, TEXT("Hero")).IsEmpty() && Option(Test.Options, TEXT("Level")).IsEmpty());
	TestFalse(TEXT("and the menu goes"), Menu.IsAsking());

	const FWarTable* Starts = FWarCatalog::Get().Table(TEXT("starting-towers"), TEXT("first-units"));
	if (!TestTrue(TEXT("all twelve races have starts"), Starts && Starts->Rows.Num() == 12)) return false;
	for (const auto& Row : Starts->Rows)
	{
		TestTrue(Row[0] + TEXT(" has a hero and a builder"), FWarCatalog::Get().Unit(FName(*Row[1])) && FWarCatalog::Get().Unit(FName(*Row[2])));
	}
	for (const TCHAR* Race : {TEXT("humans"), TEXT("orcs")})
	{
		FMenuWorld Other;
		Other.Menu.ChooseRace(Race);
		Other.Menu.Begin();
		TestTrue(FString(Race) + TEXT(": a match too, with the saved hero of that race"), Option(Other.Options, TEXT("Race")) == Race && Option(Other.Options, TEXT("Hero")).IsEmpty() && !UWarStartMenu::IsTest(TEXT("?") + Other.Options));
	}
	FMenuWorld Free;
	Free.Menu.ChooseRace(TEXT("high-elves"));
	TestEqual(TEXT("race for a test"), Option(Free.Menu.Now().Options(), TEXT("Race")), FString(TEXT("high-elves")));
	Free.Menu.ChooseRace(TEXT("dwarves"));
	Free.Choose(TEXT("Build freely"));
	Free.Menu.Begin();
	TestTrue(TEXT("a test"), UWarStartMenu::IsTest(TEXT("?") + Free.Options) && Option(Free.Options, TEXT("Hero")) == TEXT("none") && Option(Free.Options, TEXT("Computers")) == TEXT("3"));
	UWarStartMenu::Apply(TEXT("?") + Free.Options, *Free.Match->Side(1));
	TestTrue(TEXT("with all four rules off"), Free.Match->Side(1)->Cheats == 15 && Free.Match->Side(1)->bTest);

	TestEqual(TEXT("the layouts of the game"), Free.Menu.Layouts().Num(), 5);
	// What only a layout written by hand has: a body for the hero, a battle.
	const FString ByHand = Free.Menu.OwnFile;
	FFileHelper::SaveStringToFile(TEXT("{\"format\": \"warlords-test-layouts\", \"layouts\": [{\"name\": \"The Axe Woman\", \"body\": \"axe-woman\", \"opponent\": \"none\", \"free\": true},")
		TEXT("{\"name\": \"Eight armies of 200\", \"map\": \"L_Field\", \"battle\": 200, \"armies\": 8}]}"), *ByHand);
	FMenuWorld Woman(false);
	Woman.Choose(TEXT("The Axe Woman"));
	Woman.Menu.ChooseRace(TEXT("orcs"));
	TestTrue(TEXT("another race has its own hero"), Woman.Menu.Now().Body.IsEmpty());
	Woman.Choose(TEXT("The Axe Woman"));
	Woman.Menu.Begin();
	TestTrue(TEXT("a body of the hero"), Option(Woman.Options, TEXT("Body")) == TEXT("axe-woman") && UWarStartMenu::IsTest(TEXT("?") + Woman.Options));
	TestTrue(TEXT("no other layout has one"), Option(Free.Options, TEXT("Body")).IsEmpty());

	FMenuWorld Battle(false);
	Battle.Choose(TEXT("Eight armies of 200"));
	Battle.Menu.Begin();
	TestTrue(TEXT("a battle"), Battle.Map == TEXT("L_Field") && Option(Battle.Options, TEXT("Battle")) == TEXT("200") && Option(Battle.Options, TEXT("Armies")) == TEXT("8"));
	IFileManager::Get().Delete(*ByHand);

	FMenuWorld Bench;
	Bench.Choose(TEXT("Army against army"));
	TestFalse(TEXT("two armies have no rules of a base"), Bench.Menu.Now().HasBases());
	Bench.Menu.Begin();
	TestTrue(TEXT("on the flat field, as a test"), Bench.Map == TEXT("L_Field") && Option(Bench.Options, TEXT("Bench")) == TEXT("1") && UWarStartMenu::IsTest(TEXT("?") + Bench.Options));
	FMenuWorld Elsewhere;
	Elsewhere.Choose(TEXT("Army against army"));
	Elsewhere.Menu.NextMap();
	TestTrue(TEXT("or on any other map"), Elsewhere.Menu.Now().bBench && Elsewhere.Menu.Now().Map == TEXT("L_Terrains"));

	// The menu again after that battle: a match needs mines, so it leaves the field.
	FMenuWorld Back;
	Back.Menu.Ask(TEXT("L_Field"), false, [&](const FString& Map, const FString&) { Back.Map = Map; });
	Back.Choose(TEXT("Match"));
	TestEqual(TEXT("the first map is named"), Back.Menu.MapName(), FString(TEXT("Green Valley")));
	Back.Menu.Begin();
	TestEqual(TEXT("and played"), Back.Map, FString(TEXT("L_Match")));
	return true;
}

WAR_TEST(FWarStartOwnTest, "Start.Own")
bool FWarStartOwnTest::RunTest(const FString&)
{
	FMenuWorld Test;
	UWarStartMenu& Menu = Test.Menu;
	const int32 Given = Menu.Layouts().Num();
	Test.Choose(TEXT("Build freely"));
	TestFalse(TEXT("as it was"), Menu.IsChanged());
	Menu.Switch(EWarCheat::Free);
	Menu.NextMap();
	Menu.NextOpponent();
	Menu.SwitchUnits();
	const FWarLayout Wanted = Menu.Now();
	TestTrue(TEXT("changed"), Menu.IsChanged() && !Wanted.Has(EWarCheat::Free) && Wanted.Has(EWarCheat::Instant) && Wanted.Units > 0 && Wanted.Opponent != TEXT("none") && !Wanted.Map.IsEmpty());
	TestTrue(TEXT("it needs a name"), !Menu.Save(TEXT("  ")).IsEmpty());
	TestTrue(TEXT("and not one of the game"), !Menu.Save(TEXT("Build freely")).IsEmpty() && Menu.Layouts().Num() == Given);
	TestEqual(TEXT("saved"), Menu.Save(TEXT(" Two \"walls\" ")), FString());
	TestTrue(TEXT("and chosen"), Menu.Layouts().Num() == Given + 1 && Menu.Chosen() == Given && Menu.Now().Name == TEXT("Two \"walls\"") && !Menu.IsChanged() && Menu.Now().bOwn);
	Menu.Switch(EWarCheat::NoLimit);
	Menu.Save(TEXT("Two \"walls\""));
	TestEqual(TEXT("the same name again takes its place"), Menu.Layouts().Num(), Given + 1);

	FMenuWorld Later(false);
	TestTrue(TEXT("it is there the next time"), Later.Menu.Layouts().Num() == Given + 1 && Later.Menu.Layouts().Last() == Menu.Now());
	Later.Menu.Forget();
	TestEqual(TEXT("a layout of the game stays"), Later.Menu.Layouts().Num(), Given + 1);
	Later.Menu.Choose(Given);
	Later.Menu.Forget();
	TestTrue(TEXT("an own one goes"), Later.Menu.Layouts().Num() == Given && Later.Menu.Chosen() < Given);
	TestEqual(TEXT("for good"), FMenuWorld(false).Menu.Layouts().Num(), Given);

	// What cannot be read is not written over.
	AddExpectedError(TEXT("cannot be read"), EAutomationExpectedErrorFlags::Contains, 1);
	FFileHelper::SaveStringToFile(TEXT("{ broken"), *Test.Menu.OwnFile);
	FMenuWorld Broken(false);
	TestTrue(TEXT("it says so"), Broken.Menu.Layouts().Num() == Given && !Broken.Menu.Save(TEXT("New")).IsEmpty());
	FString Text;
	FFileHelper::LoadFileToString(Text, *Test.Menu.OwnFile);
	TestEqual(TEXT("and leaves the file alone"), Text, TEXT("{ broken"));
	IFileManager::Get().Delete(*Test.Menu.OwnFile);
	return true;
}

#endif
