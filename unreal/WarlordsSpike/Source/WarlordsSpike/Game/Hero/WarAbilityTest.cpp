#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarRules.h"
#include "Game/Economy/WarTrade.h"
#include "Game/Hero/WarAbility.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Magic/WarHeroMagic.h"
#include "Game/Vision/WarSight.h"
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
	TestTrue(TEXT("Rune Lore for 5"), Hero.Buy(Dwarves, TEXT("rune-lore")) && Hero.Points == 95);
	FWarHero Human = Of(TEXT("warrior"), TEXT("fighter"), 100);
	TestTrue(TEXT("Research for 5"), Human.Buy(TEXT("humans"), TEXT("research")) && Human.Points == 95);
	FWarHero Wild = Of(TEXT("warrior"), TEXT("barbarian"), 100);
	TestEqual(TEXT("Shaman cannot give its first spell yet"), Wild.WhyNot(Dwarves, TEXT("shaman")), FString(TEXT("Waits for its first spell")));
	TestTrue(TEXT("so it takes no points"), !Wild.Buy(Dwarves, TEXT("shaman")) && Wild.Points == 100);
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
	TestTrue(TEXT("Magery too"), Cost(EWarSkill::Magery) == 1 && Hero.Buy(Dwarf(), EWarSkill::Magery) && Cost(EWarSkill::Magery) == 2);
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
		TestFalse(TEXT("not what is for others"), Heroes.BuyAbility(TEXT("omen")));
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

WAR_TEST(FWarAbilitiesSheetTest, "Hero.Abilities.Sheet")
bool FWarAbilitiesSheetTest::RunTest(const FString&)
{
	const auto With = [](TArray<FName> Abilities) { return Of(TEXT("warrior"), TEXT("fighter"), 0, Abilities).Grown(Dwarf()); };
	const auto Armor = [](const FWarUnitType& Sheet) { return FString::JoinBy(TConstArrayView<int32>(Sheet.Armor), TEXT(" "), [](int32 Each) { return FString::FromInt(Each); }); };
	const FWarUnitType Plain = With({});
	TestTrue(TEXT("a plain Fighter"), Plain.Combat == 14 && Plain.Damage == 26 && Plain.Hits == 340 && Armor(Plain) == TEXT("3 3 3 2 0"));
	struct FSkill { const TCHAR* Ability; EWarSkill Skill; int32 More; };
	// Skills that the program adds at 0x543aa0.
	for (const FSkill& Each : {
		FSkill{TEXT("orc-lord"), EWarSkill::Command, 4}, FSkill{TEXT("general"), EWarSkill::Command, 5}, FSkill{TEXT("song-of-battle"), EWarSkill::Command, 5}, FSkill{TEXT("magic-voice"), EWarSkill::Command, 4},
		FSkill{TEXT("weaponsmaster"), EWarSkill::Training, 6}, FSkill{TEXT("magic-academy"), EWarSkill::Training, 10}, FSkill{TEXT("arms-lore"), EWarSkill::Combat, 6},
		FSkill{TEXT("running"), EWarSkill::Speed, 6}, FSkill{TEXT("conversion"), EWarSkill::Conversion, 5}, FSkill{TEXT("song-of-charming"), EWarSkill::Conversion, 5},
		FSkill{TEXT("haggling"), EWarSkill::Merchant, 6}, FSkill{TEXT("master-merchant"), EWarSkill::Merchant, 6}, FSkill{TEXT("song-of-heroes"), EWarSkill::Morale, 6},
		FSkill{TEXT("presence"), EWarSkill::Morale, 4}, FSkill{TEXT("song-of-stone"), EWarSkill::Resistance, 10}, FSkill{TEXT("healing-potion"), EWarSkill::Health, 5}})
	{
		const FWarUnitType Now = With({Each.Ability});
		for (int32 Index = 0; Index < War::Skills; ++Index)
		{
			TestEqual(FString::Printf(TEXT("%s: %s"), Each.Ability, War::Name(EWarSkill(Index))), Now.Skills[Index] - Plain.Skills[Index], Index == int32(Each.Skill) ? Each.More : 0);
		}
	}
	TestTrue(TEXT("Combat and Speed go into the fight, Health into the hits"), With({TEXT("arms-lore")}).Combat == 20 && With({TEXT("running")}).Speed == Plain.Speed + 6 && With({TEXT("healing-potion")}).Hits > 340);
	const FWarUnitType Omen = With({TEXT("omen")});
	for (int32 Index = 0; Index < War::Skills; ++Index)
	{
		TestEqual(FString::Printf(TEXT("Omen: 2 more %s"), War::Name(EWarSkill(Index))), Omen.Skills[Index], Plain.Skills[Index] + 2);
	}
	for (const TCHAR* Each : {TEXT("dwarven-hammer"), TEXT("shards"), TEXT("firestarter")})
	{
		TestEqual(FString(Each) + TEXT(": 10 more damage"), With({Each}).Damage, 36);
	}
	TestEqual(TEXT("Weapons Lore 15"), With({TEXT("weapons-lore")}).Damage, 41);
	TestEqual(TEXT("both"), With({TEXT("weapons-lore"), TEXT("dwarven-hammer")}).Damage, 51);
	TestEqual(TEXT("Dwarven Armor: 1 against everything"), Armor(With({TEXT("dwarven-armor")})), FString(TEXT("4 4 4 3 1")));
	TestEqual(TEXT("Ice Armor: and none of the fire"), Armor(With({TEXT("ice-armor")})), FString(TEXT("4 4 4 9 1")));
	TestEqual(TEXT("Flamewalk"), Armor(With({TEXT("flamewalk")})), FString(TEXT("3 3 3 9 0")));
	TestEqual(TEXT("Spell Immunity"), Armor(With({TEXT("spell-immunity")})), FString(TEXT("3 3 3 2 9")));
	TestEqual(TEXT("Scouting"), With({TEXT("scouting")}).View, FName(TEXT("very-long")));
	return true;
}

namespace
{
	struct FAbilityWorld : FWarHudWorld
	{
		AWarSide& Side;
		UWarBuildings& Works;
		UWarCombat& Combat;
		UWarUnit* Hero;

		/** Its hero pays just what the sheets say, unless Merchant is given. */
		FAbilityWorld(const TCHAR* Race, const TCHAR* Type, TArray<FName> Abilities, int32 Merchant = 10)
			: Side(*Match->Side(1)), Works(*World->GetSubsystem<UWarBuildings>()), Combat(*World->GetSubsystem<UWarCombat>())
		{
			Side.Race = Race;
			Side.StockLimit = 9000;
			Side.Stock = {5000, 5000, 5000, 5000};
			FWarHero Made = Of(TEXT("warrior"), TEXT("fighter"), 0, Abilities);
			Made.Extra[int32(EWarSkill::Merchant)] += Merchant - Made.Grown(*FWarCatalog::Get().Unit(Type)).Skill(EWarSkill::Merchant);
			Hero = Match->SpawnUnit(Type, 1, FVector::ZeroVector, 0.f, &Made);
		}

		UWarBuilding* School(FName Type)
		{
			UWarBuilding* Made = Building(Type, 1, -6000.f, 6000.f);
			Made->Level = Made->Plan().Levels.Num();
			return Made;
		}

		FString Order(UWarBuilding* Where, const TCHAR* Verb, FName What)
		{
			FWarCommand Command;
			Command.Verb = Verb;
			Command.What = What;
			Command.Subject = Where;
			return Match->Command(1, Command);
		}
	};
}

/** Cheaper and faster, by the hero while he lives (program 0x407740). */
WAR_TEST(FWarAbilitiesPriceTest, "Hero.Abilities.Price")
bool FWarAbilitiesPriceTest::RunTest(const FString&)
{
	const FWarCost Whole{100, 50, 25, 1}, Half{50, 25, 12, 1}, Three{75, 37, 18, 1};
	struct FCase { TArray<FName> Abilities; const TCHAR* What; FWarCost Price; };
	for (const FCase& Each : {
		FCase{{}, TEXT("knight"), Whole}, FCase{{TEXT("knight-commander")}, TEXT("knight"), Half}, FCase{{TEXT("knight-commander")}, TEXT("squire"), Whole}, FCase{{TEXT("knight-commander")}, TEXT("masonry"), Whole},
		FCase{{TEXT("jack-of-all-trades")}, TEXT("masonry"), Three}, FCase{{TEXT("jack-of-all-trades")}, TEXT("knight"), Whole},
		FCase{{TEXT("hordemaster")}, TEXT("orc"), Three}, FCase{{TEXT("hordemaster")}, TEXT("ogre"), Three}, FCase{{TEXT("hordemaster")}, TEXT("goblin-shaman"), Whole}, FCase{{TEXT("hordemaster")}, TEXT("giant"), Whole},
		FCase{{TEXT("animal-training")}, TEXT("wolfrider"), Half}, FCase{{TEXT("animal-training")}, TEXT("rider"), Half}, FCase{{TEXT("animal-training")}, TEXT("griffon"), Whole},
		FCase{{TEXT("animal-training"), TEXT("knight-commander")}, TEXT("knight"), FWarCost{40, 20, 10, 1}}, FCase{{TEXT("animal-training"), TEXT("hordemaster")}, TEXT("wolfrider"), Half}})
	{
		FAbilityWorld Test(TEXT("humans"), TEXT("human-hero"), Each.Abilities);
		const FWarCost Now = Test.Works.Price(1, Whole, Each.What);
		TestTrue(FString::Printf(TEXT("%s with %s costs %d %d %d %d"), Each.What, *FString::JoinBy(Each.Abilities, TEXT(" and "), [](FName One) { return One.ToString(); }), Now.Gold, Now.Metal, Now.Stone, Now.Crystal), Now == Each.Price);
		TestTrue(TEXT("a building or an upgrade costs the same"), Test.Works.Price(1, Whole) == Whole);
		Test.Hero->Hurt(100000.f, nullptr);
		TestTrue(TEXT("when he is dead all do"), Test.Works.Price(1, Whole, Each.What) == Whole);
	}
	{
		FAbilityWorld Test(TEXT("humans"), TEXT("human-hero"), {TEXT("knight-commander")}, 0);
		const int32 Percent = Test.Works.Price(1, {100, 0, 0, 0}).Gold;
		TestTrue(TEXT("after what Merchant says"), Percent > 100 && Test.Works.Price(1, Whole, TEXT("knight")).Gold == Percent / 2);
	}
	const auto Seconds = [&](TArray<FName> Abilities, FName What)
	{
		FAbilityWorld Test(TEXT("humans"), TEXT("human-hero"), Abilities);
		FWarOffer Offer;
		Offer.Id = What;
		Offer.Seconds = 30.f;
		return Test.Works.Takes(1, Offer);
	};
	TestTrue(TEXT("Riding: cavalry in half the time"), Seconds({TEXT("riding")}, TEXT("knight")) == 15.f && Seconds({TEXT("riding")}, TEXT("squire")) == 30.f && Seconds({TEXT("riding")}, TEXT("war-dog")) == 30.f);
	TestTrue(TEXT("Taming: beasts that fly"), Seconds({TEXT("taming")}, TEXT("pegasus")) == 15.f && Seconds({TEXT("taming")}, TEXT("harpy")) == 15.f && Seconds({TEXT("taming")}, TEXT("knight")) == 30.f);

	// Ordered for true, what is taken and what is waited for.
	for (const bool bHas : {false, true})
	{
		FAbilityWorld Test(TEXT("humans"), TEXT("human-hero"), bHas ? TArray<FName>{TEXT("knight-commander"), TEXT("riding")} : TArray<FName>());
		Test.Side.Cheats |= 1 << int32(EWarCheat::Unlocked);
		const FWarOffer* Found = nullptr;
		UWarBuilding* Stable = nullptr;
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			if (!Found && Each.Value.Race == TEXT("humans") && FWarBuildingPlan::Of(Each.Key).Training(TEXT("knight")))
			{
				Stable = Test.School(Each.Key);
				Found = Stable->Plan().Training(TEXT("knight"));
			}
		}
		if (!TestNotNull(TEXT("somebody trains Knights"), Found))
		{
			return false;
		}
		Test.Side.ArmyLimit = 50;
		TestEqual(TEXT("a Knight is ordered"), Test.Order(Stable, TEXT("train"), TEXT("knight")), FString());
		if (Stable->Queue.IsEmpty())
		{
			return false;
		}
		TestEqual(TEXT("for his gold"), 5000 - Test.Side.Stock.Gold, bHas ? Found->Cost.Gold / 2 : Found->Cost.Gold);
		TestEqual(TEXT("in his time"), Stable->Queue[0].Seconds, bHas ? Found->Seconds / 2.f : Found->Seconds);
		const TArray<FWarButton> Cards = WarHud::Products(*Test.Match, *Stable);
		const FWarButton* Card = Cards.FindByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("knight"); });
		TestTrue(TEXT("as his card says"), Card && Card->Price.Gold == 5000 - Test.Side.Stock.Gold && Card->Text.Contains(TEXT("Takes ") + WarHud::Clock(Stable->Queue[0].Seconds)));
		Test.Side.Stock = Card->Price;
		TestEqual(TEXT("and with no more than that he can be had"), Test.Works.WhyNotTrain(*Stable, TEXT("knight")), FString());
	}
	return true;
}

/** What the side gets while the hero lives: income (program 0x5272f0) and a faster recovery (0x512360). */
WAR_TEST(FWarAbilitiesSideTest, "Hero.Abilities.Side")
bool FWarAbilitiesSideTest::RunTest(const FString&)
{
	const auto Got = [&](TArray<FName> Abilities, bool bDead)
	{
		FAbilityWorld Test(TEXT("dwarves"), TEXT("dwarf-hero"), Abilities);
		Test.Side.Stock = {0, 0, 0, 0};
		if (bDead) { Test.Hero->Hurt(100000.f, nullptr); }
		Test.Run(40.5f); // ten payments, each 4 s
		return Test.Side.Stock;
	};
	TestTrue(TEXT("nothing by himself"), Got({}, false) == FWarCost());
	TestTrue(TEXT("Banditry: 2 gold"), Got({TEXT("banditry")}, false) == FWarCost{20, 0, 0, 0});
	TestTrue(TEXT("Wealth: 2 of each"), Got({TEXT("wealth")}, false) == FWarCost{20, 20, 20, 20});
	TestTrue(TEXT("a dead hero brings nothing"), Got({TEXT("wealth")}, true) == FWarCost());

	const auto Healed = [&](TArray<FName> Abilities, bool bDead)
	{
		FAbilityWorld Test(TEXT("dwarves"), TEXT("dwarf-hero"), Abilities);
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 9000.f, 0.f);
		Axe->Hits = 1.f;
		if (bDead) { Test.Hero->Hurt(100000.f, nullptr); }
		Test.Run(300.f);
		return Axe->Hits - 1.f;
	};
	const float Plain = Healed({}, false), Fast = Healed({TEXT("elcors-aura")}, false);
	TestTrue(FString::Printf(TEXT("Elcor's Aura: three hits for two, %.0f for %.0f"), Fast, Plain), Plain >= 20.f && FMath::Abs(Fast - Plain * 1.5f) <= 1.5f);
	TestEqual(TEXT("not when he is dead"), Healed({TEXT("elcors-aura")}, true), Healed({}, true));
	return true;
}

/** What his blows do. */
WAR_TEST(FWarAbilitiesBlowTest, "Hero.Abilities.Blow")
bool FWarAbilitiesBlowTest::RunTest(const FString&)
{
	const TArray<FName> Murder = {TEXT("assassinate"), TEXT("poison"), TEXT("killing-blow"), TEXT("garrotting")};
	struct FSeen { int32 Blows = 0, Dead = 0; float Healed = 0.f, Dealt = 0.f; bool bAlight = false; };
	const auto Strike = [&](TArray<FName> Abilities, FName Victim, float Seconds, int32 Resistance = 0)
	{
		FAbilityWorld Test(TEXT("humans"), TEXT("human-hero"), Abilities);
		UWarUnit* Foe;
		FWarHero Other = Of(TEXT("warrior"), TEXT("fighter"), 0);
		if (Resistance)
		{
			Other.Extra[int32(EWarSkill::Resistance)] = Resistance - Other.Grown(*FWarCatalog::Get().Unit(Victim)).Skill(EWarSkill::Resistance);
		}
		Foe = Test.Match->SpawnUnit(Victim, 2, FVector(150.f, 0.f, 0.f), 0.f, Resistance ? &Other : nullptr);
		Foe->Hits = Foe->MaxHits = 10000000.f;
		Test.Hero->MaxHits = 10000000.f;
		FSeen Seen;
		Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody* By)
		{
			if (&Body == Foe && By == Test.Hero)
			{
				++Seen.Blows;
				Seen.Dead += Amount == 1000.f;
				Seen.Dealt += FMath::FloorToFloat(Amount / 3.f);
			}
			Seen.Healed += &Body == Test.Hero ? Amount : 0.f;
		});
		while (Seconds > 0.f)
		{
			Test.Hero->Hits = 5000000.f;
			Test.Run(1.f);
			Seen.Healed += Test.Hero->Hits - 5000000.f;
			Seen.bAlight |= Test.Combat.Alight(*Foe);
			Seconds -= 1.f;
		}
		return Seen;
	};
	FSeen Seen = Strike(Murder, TEXT("squire"), 600.f);
	TestTrue(FString::Printf(TEXT("16 of a hundred blows kill: %d of %d"), Seen.Dead, Seen.Blows), Seen.Blows > 200 && FMath::Abs(100.f * Seen.Dead / Seen.Blows - 16.f) < 6.f);
	Seen = Strike({TEXT("backstab")}, TEXT("squire"), 900.f);
	TestTrue(FString::Printf(TEXT("Backstab: 3, %d of %d"), Seen.Dead, Seen.Blows), FMath::Abs(100.f * Seen.Dead / Seen.Blows - 3.f) < 2.f && Seen.Dead > 0);
	Seen = Strike({}, TEXT("squire"), 300.f);
	TestTrue(TEXT("none without them, and nothing else either"), Seen.Dead == 0 && !Seen.bAlight);
	Seen = Strike(Murder, TEXT("dwarf-hero"), 600.f, 11);
	TestTrue(FString::Printf(TEXT("a hero of Resistance 11: 10, %d of %d"), Seen.Dead, Seen.Blows), FMath::Abs(100.f * Seen.Dead / Seen.Blows - 10.f) < 5.f);
	Seen = Strike(Murder, TEXT("dwarf-hero"), 900.f, 50);
	TestTrue(FString::Printf(TEXT("of Resistance 50: 1, %d of %d"), Seen.Dead, Seen.Blows), 100.f * Seen.Dead / Seen.Blows < 3.f);
	Seen = Strike({TEXT("vampirism")}, TEXT("squire"), 60.f);
	TestTrue(FString::Printf(TEXT("Vampirism: a third of each blow, %.0f of %.0f"), Seen.Healed, Seen.Dealt), Seen.Dealt > 50.f && FMath::Abs(Seen.Healed - Seen.Dealt) < 30.f);
	TestTrue(TEXT("Firestarter sets alight"), Strike({TEXT("firestarter")}, TEXT("squire"), 30.f).bAlight);

	FAbilityWorld Test(TEXT("humans"), TEXT("human-hero"), {TEXT("grand-paladin")});
	FWarFighter Grand = Test.Combat.Fighter(*Test.Hero);
	const FWarFighter Skeleton = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("skeleton"))), Squire = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("squire")));
	const int32 Living = WarRules::BlowDamage(Grand, Squire, EWarBlow::Good), Undead = WarRules::BlowDamage(Grand, Skeleton, EWarBlow::Good);
	Grand.MoreAgainstUndead = 0.f;
	TestEqual(TEXT("Grand Paladin: the living feel nothing of it"), WarRules::BlowDamage(Grand, Squire, EWarBlow::Good), Living);
	Grand.Damage *= 3;
	TestEqual(TEXT("the Undead three times his damage"), Undead, WarRules::BlowDamage(Grand, Skeleton, EWarBlow::Good));
	return true;
}

/** Every ability on sale changes something in a match, so that nobody pays for nothing, and every other says what it waits for. */
WAR_TEST(FWarAbilitiesAllTest, "Hero.Abilities.All")
bool FWarAbilitiesAllTest::RunTest(const FString&)
{
	struct FRace { const TCHAR* Race; const TCHAR* Type; };
	// A minute of a match with a town, a wounded friend and somebody to strike, in words: the dice fall the same each time.
	const auto Look = [&](const FRace& Race, FName Class, TArray<FName> Abilities)
	{
		FAbilityWorld Test(Race.Race, Race.Type, {});
		FWarHero He = Of(TEXT("warrior"), TEXT("fighter"), 0, Abilities);
		He.Class = Class;
		for (const FWarSpell& Each : WarMagic::Spells()) { He.Magic.Spells.Add(Each.Id); }
		Test.Hero->SetLearned(He);
		Test.Hero->MaxHits = Test.Hero->Hits = 1000000.f;
		Test.Side.Cheats |= 1 << int32(EWarCheat::Unlocked);
		const FWarUnitType& Sheet = Test.Hero->UnitType();
		const FWarFighter Now = Test.Combat.Fighter(*Test.Hero);
		FString Text = FString::Printf(TEXT("hits %d combat %d damage %d speed %.1f view %.0f armor"), Sheet.Hits, Now.Combat, Now.Damage, Now.Speed, UWarSight::Of(*Test.Hero));
		for (const int32 Each : Now.Armor) { Text += FString::Printf(TEXT(" %d"), Each); }
		for (const int32 Each : Sheet.Skills) { Text += FString::Printf(TEXT(", %d"), Each); }
		for (const TCHAR* Foe : {TEXT("squire"), TEXT("skeleton")}) { Text += FString::Printf(TEXT(" %d"), WarRules::BlowDamage(Now, WarRules::OnPaper(*FWarCatalog::Get().Unit(Foe)), EWarBlow::Good)); }
		Text += FString::Printf(TEXT(" trade %d"), Test.World->GetSubsystem<UWarTrade>()->Rate(1));
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Each.Key);
			if (Each.Value.Race != Race.Race || (Plan.Trains.IsEmpty() && Plan.Researches.IsEmpty())) { continue; }
			UWarBuilding* School = Test.School(Each.Key);
			for (const FWarButton& Card : WarHud::Products(*Test.Match, *School)) { Text += TEXT("; ") + Card.Name + TEXT(" ") + Card.PriceText() + Card.Text; }
			School->GetOwner()->Destroy();
		}
		for (int32 Page = 0; Page < 5; ++Page)
		{
			for (const FWarButton& Card : WarHud::Spells(*Test.Match, {Test.Hero}, Page)) { Text += TEXT("; ") + Card.Name + TEXT(" ") + Card.Text; }
		}
		const UWarUnit* Daemon = Test.Unit(TEXT("daemon"), 1, 15000.f, 9000.f);
		UWarUnit* Friend = Test.Unit(TEXT("dwarf-infantry"), 1, 15000.f, 0.f);
		Friend->Hits = 1.f;
		UWarUnit* Foe = Test.Unit(TEXT("squire"), 2, 150.f, 0.f);
		Foe->Hits = Foe->MaxHits = 1000000.f;
		Test.Side.Stock = {0, 0, 0, 0};
		Test.Hero->Hits = 500000.f;
		float Worst = 0.f;
		bool bAlight = false;
		Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody*) { Worst = &Body == Foe ? FMath::Max(Worst, Amount) : Worst; });
		for (int32 Second = 0; Second < 60; ++Second)
		{
			Test.Run(1.f);
			bAlight |= Test.Combat.Alight(*Foe);
		}
		const FWarCost& Has = Test.Side.Stock;
		Text += FString::Printf(TEXT("; mana %.1f, a Daemon of Combat %d and Speed %.0f"), Test.Combat.Mana(*Test.Hero), Test.Combat.Fighter(*Daemon).Combat, Test.Combat.Fighter(*Daemon).Speed);
		return Text + FString::Printf(TEXT("; after a minute %d %d %d %d, friend %.0f, foe %.0f, worst %.0f, alight %d, hero %.0f"), Has.Gold, Has.Metal, Has.Stone, Has.Crystal, Friend->Hits, Foe->Hits, Worst, int32(bAlight), Test.Hero->Hits);
	};
	const TSet<FString> Systems = {TEXT("its first spell"), TEXT("the High Elves"), TEXT("the Wood Elves")};
	TSet<FName> Sold, Waiting;
	for (const FRace& Race : {FRace{TEXT("dwarves"), TEXT("dwarf-hero")}, FRace{TEXT("humans"), TEXT("human-hero")}, FRace{TEXT("orcs"), TEXT("orc-hero")}})
	{
		FWarHero Any;
		Any.Level = 3;
		for (const FName Profession : Any.Choices(Race.Race))
		{
			FWarHero Called = Any;
			Called.Choose(Race.Race, Profession);
			for (const FName Class : Called.Choices(Race.Race))
			{
				FWarHero He = Of(TEXT("warrior"), TEXT("fighter"));
				He.Class = Class;
				const TArray<const FWarAbility*> Offers = He.Offered(Race.Race);
				TestEqual(FString::Printf(TEXT("%s, %s: 3 abilities of his race and 4 of his class"), Race.Race, *Class.ToString()), Offers.Num(), 7);
				FString Before;
				for (const FWarAbility* Each : Offers)
				{
					const FString Name = FString::Printf(TEXT("%s, %s: %s"), Race.Race, *Class.ToString(), *Each->Name);
					TestTrue(Name + TEXT(" says what it changes"), FWarGift::All().ContainsByPredicate([&](const FWarGift& One) { return One.Ability == Each->Id; }));
					if (!Each->Waits.IsEmpty())
					{
						TestTrue(Name + TEXT(" waits and is not sold"), Systems.Contains(Each->Waits) && !He.WhyNot(Race.Race, Each->Id).IsEmpty());
						Waiting.Add(Each->Id);
						continue;
					}
					Before = Before.IsEmpty() ? Look(Race, Class, {}) : Before;
					Sold.Add(Each->Id);
					TestNotEqual(Name + TEXT(" changes something"), Look(Race, Class, {Each->Id}), Before);
				}
				if (Class == TEXT("fighter")) { TestEqual(FString(Race.Race) + TEXT(": twice the same without one"), Look(Race, Class, {}), Before); }
			}
		}
	}
	TestTrue(FString::Printf(TEXT("none both: %d sold, %d wait"), Sold.Num(), Waiting.Num()), Sold.Intersect(Waiting).IsEmpty() && Sold.Num() >= 40);
	return true;
}

#endif
