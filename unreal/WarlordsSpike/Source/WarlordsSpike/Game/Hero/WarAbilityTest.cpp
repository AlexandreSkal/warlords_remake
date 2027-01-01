#include "Game/Computer/WarVictory.h"
#include "Game/Hero/WarAbility.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/WarCatalog.h"
#include "Kismet/GameplayStatics.h"

#if WITH_DEV_AUTOMATION_TESTS

// What a hero buys with ability points beside attributes, as in WBC2 (T728). Numbers: content/mechanics/hero-abilities.json.

namespace
{
	FWarHero Of(const TCHAR* Profession, const TCHAR* Class, int32 Points = 1000, TArray<FName> Abilities = {})
	{
		FWarHero Hero;
		Hero.Level = 10;
		Hero.Points = Points;
		Hero.Profession = Profession;
		Hero.Class = Class;
		Hero.Abilities = Abilities;
		return Hero;
	}

	FString Names(const TArray<const FWarAbility*>& Some)
	{
		return FString::JoinBy(Some, TEXT(" "), [](const FWarAbility* Each) { return FString::Printf(TEXT("%s %d"), *Each->Id.ToString(), Each->Price); });
	}

	const FWarUnitType& Dwarf() { return *FWarCatalog::Get().Unit(TEXT("dwarf-hero")); }
}

WAR_TEST(FWarAbilitiesSoldTest, "Hero.Abilities.Sold")
bool FWarAbilitiesSoldTest::RunTest(const FString&)
{
	struct FCase { const TCHAR* Race; const TCHAR* Profession; const TCHAR* Class; const TCHAR* Offers; };
	// Names and ability points of the table 0x616960 of the program.
	for (const FCase& Each : {
		FCase{TEXT("dwarves"), TEXT("warrior"), TEXT("fighter"), TEXT("rune-lore 5 dwarven-armor 4 dwarven-hammer 5 weaponsmaster 6 arms-lore 8 weapons-lore 6 general 5")},
		FCase{TEXT("dwarves"), TEXT("rogue"), TEXT("merchant"), TEXT("rune-lore 5 dwarven-armor 4 dwarven-hammer 5 master-merchant 9 trading 6 wealth 6 presence 4")},
		FCase{TEXT("humans"), TEXT("rogue"), TEXT("thief"), TEXT("jack-of-all-trades 5 research 5 knight-commander 6 banditry 4 haggling 9 disguise 7 backstab 10")},
		FCase{TEXT("humans"), TEXT("wizard"), TEXT("archmage"), TEXT("jack-of-all-trades 5 research 5 knight-commander 6 spell-immunity 8 arcane-lore 5 the-tenth-circle 12 magic-academy 12")},
		FCase{TEXT("orcs"), TEXT("rogue"), TEXT("assassin"), TEXT("hordemaster 5 orc-lord 5 chanting 5 assassinate 5 poison 5 killing-blow 5 garrotting 5")},
		FCase{TEXT("orcs"), TEXT("priest"), TEXT("shaman"), TEXT("hordemaster 5 orc-lord 5 chanting 5 omen 9 commune 5 chaos-mastery 12 chaos-grandmastery 20")}})
	{
		TestEqual(FString::Printf(TEXT("%s, %s"), Each.Race, Each.Class), Names(Of(Each.Profession, Each.Class).Offered(Each.Race)), FString(Each.Offers));
	}
	const FName Dwarves(TEXT("dwarves"));
	FWarHero Young = Of(TEXT("warrior"), TEXT(""), 100);
	Young.Class = NAME_None;
	TestTrue(TEXT("nothing without a class"), Young.Offered(Dwarves).IsEmpty() && !Young.Buy(Dwarves, TEXT("dwarven-armor")) && Young.Points == 100);

	FWarHero Hero = Of(TEXT("warrior"), TEXT("fighter"), 9);
	TestTrue(TEXT("Dwarven Armor for 4"), Hero.Buy(Dwarves, TEXT("dwarven-armor")) && Hero.Points == 5 && Hero.Abilities == TArray<FName>({TEXT("dwarven-armor")}));
	TestEqual(TEXT("only once"), Hero.WhyNot(Dwarves, TEXT("dwarven-armor")), FString(TEXT("He has it")));
	TestTrue(TEXT("which takes nothing"), !Hero.Buy(Dwarves, TEXT("dwarven-armor")) && Hero.Points == 5 && Hero.Abilities.Num() == 1);
	TestEqual(TEXT("Arms Lore wants 8"), Hero.WhyNot(Dwarves, TEXT("arms-lore")), FString(TEXT("Not enough ability points")));
	TestFalse(TEXT("and is not sold"), Hero.Buy(Dwarves, TEXT("arms-lore")));
	Hero.Points = 100;
	TestEqual(TEXT("Rune Lore has nothing to give yet"), Hero.WhyNot(Dwarves, TEXT("rune-lore")), FString(TEXT("Waits for magic")));
	TestTrue(TEXT("so it takes no points"), !Hero.Buy(Dwarves, TEXT("rune-lore")) && Hero.Points == 100);
	for (const TCHAR* Other : {TEXT("omen"), TEXT("hordemaster"), TEXT("nothing")})
	{
		TestTrue(FString::Printf(TEXT("%s is not for a Dwarf Fighter"), Other), !Hero.WhyNot(Dwarves, Other).IsEmpty() && !Hero.Buy(Dwarves, Other));
	}
	TestEqual(TEXT("the second step after the first"), Of(TEXT("priest"), TEXT("runemaster")).WhyNot(Dwarves, TEXT("rune-grandmastery")), FString(TEXT("After Rune Mastery")));
	Hero.Abilities.SetNum(8);
	TestTrue(TEXT("a hero holds 8"), !Hero.Buy(Dwarves, TEXT("dwarven-hammer")) && Hero.WhyNot(Dwarves, TEXT("dwarven-hammer")) == TEXT("He holds all he can"));
	return true;
}

/** A single skill costs what he bought of it and 1 more (program 0x542e90). */
WAR_TEST(FWarHeroSkillsTest, "Hero.Abilities.Skills")
bool FWarHeroSkillsTest::RunTest(const FString&)
{
	FWarHero Hero = Of(TEXT("warrior"), TEXT("fighter"), 6);
	const auto Cost = [&](EWarSkill What) { return Hero.Price(Dwarf(), What); };
	TestEqual(TEXT("the first point for 1"), Cost(EWarSkill::Merchant), 1);
	TestTrue(TEXT("the next for 2 and 3"), Hero.Buy(Dwarf(), EWarSkill::Merchant) && Cost(EWarSkill::Merchant) == 2 && Hero.Buy(Dwarf(), EWarSkill::Merchant) && Cost(EWarSkill::Merchant) == 3);
	TestTrue(TEXT("each skill has its own price"), Hero.Points == 3 && Cost(EWarSkill::Combat) == 1);
	TestEqual(TEXT("he has two more"), Hero.Grown(Dwarf()).Skill(EWarSkill::Merchant), Of(TEXT("warrior"), TEXT("fighter")).Grown(Dwarf()).Skill(EWarSkill::Merchant) + 2);
	TestTrue(TEXT("3 points for the third, then nothing is left"), Hero.Buy(Dwarf(), EWarSkill::Merchant) && Hero.Points == 0 && !Hero.Buy(Dwarf(), EWarSkill::Combat) && Hero.Grown(Dwarf()).Skill(EWarSkill::Merchant) == 13);
	Hero.Points = 1000000;
	while (Hero.Buy(Dwarf(), EWarSkill::Combat)) {}
	TestTrue(TEXT("99 is the most"), Hero.Grown(Dwarf()).Combat == 99 && Cost(EWarSkill::Combat) == 0);
	Hero.Class = NAME_None;
	TestEqual(TEXT("nothing without a class"), Cost(EWarSkill::Merchant), 0);
	return true;
}

WAR_TEST(FWarAbilitiesLastTest, "Hero.Abilities.Last")
bool FWarAbilitiesLastTest::RunTest(const FString&)
{
	const FString Slot(TEXT("WarlordsAbilityTest"));
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	{
		FWarTestWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Heroes.Open(1, TEXT("dwarf-hero"), Slot);
		Heroes.Learn(120);
		TestTrue(TEXT("a Fighter"), Heroes.Choose(TEXT("warrior")) && Heroes.Choose(TEXT("fighter")));
		TestTrue(TEXT("buys Dwarven Armor and a point of Combat"), Heroes.BuyAbility(TEXT("dwarven-armor")) && Heroes.Buy(EWarSkill::Combat));
		TestFalse(TEXT("not what waits"), Heroes.BuyAbility(TEXT("rune-lore")));
	}
	{
		FWarTestWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Heroes.Open(1, TEXT("dwarf-hero"), Slot);
		TestTrue(TEXT("and has them in the next match"), Heroes.Own()->Abilities == TArray<FName>({TEXT("dwarven-armor")}) && Heroes.Own()->Extra[int32(EWarSkill::Combat)] == 1);
		Heroes.Forget();
		TestTrue(TEXT("until he is forgotten"), Heroes.Own()->Abilities.IsEmpty());
	}
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	return true;
}

#endif
