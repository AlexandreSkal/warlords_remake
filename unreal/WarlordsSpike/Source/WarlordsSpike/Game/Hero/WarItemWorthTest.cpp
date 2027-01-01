#include "Game/Combat/WarExperience.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/Magic/WarMagicTest.h"
#include "Kismet/GameplayStatics.h"

#if WITH_DEV_AUTOMATION_TESTS

// What the items of a hero do in the match (T731). A bonus is as good as a point of the skill itself, but for what 0x512a20, 0x51d280 and 0x51d4a0 leave out.

namespace
{
	FWarItem Ring(FName Power, int32 Value)
	{
		FWarItem Made;
		Made.Kind = TEXT("ring");
		Made.Name = TEXT("The Ring");
		Made.Powers[0] = Power;
		Made.Values[0] = Value;
		return Made;
	}

	FWarHero With(FName Class, FName Power, int32 Value)
	{
		FWarHero Made = FMagicWorld::Learned(Class);
		Made.Items.Put(4, Ring(Power, Value));
		return Made;
	}

	FWarHero Skilled(FName Class, EWarSkill Skill, int32 Value)
	{
		FWarHero Made = FMagicWorld::Learned(Class);
		Made.Extra[int32(Skill)] = Value;
		return Made;
	}

	FWarHero InSet(TArray<FName> Artifacts, FName Class = TEXT("fighter"))
	{
		FWarHero Made = FMagicWorld::Learned(Class);
		for (const FName Each : Artifacts)
		{
			const FWarItem One = WarItems::Artifact(Each);
			Made.Items.Put(Made.Items.PlaceFor(One), One);
		}
		return Made;
	}
}

WAR_TEST(FWarItemsCountTest, "Hero.Items.Count")
bool FWarItemsCountTest::RunTest(const FString&)
{
	const FName Smith(TEXT("runemaster"));
	// The same number of one of these worlds, as it is asked of it: of a hero with an item, with the skill, and with neither.
	const auto Same = [&](const TCHAR* What, EWarSkill Skill, int32 Value, TFunctionRef<double(FMagicWorld&, UWarUnit&)> Ask)
	{
		double Is[3];
		const FWarHero Heroes[] = {With(Smith, War::Name(Skill), Value), Skilled(Smith, Skill, Value), FMagicWorld::Learned(Smith)};
		for (int32 Index = 0; Index < 3; ++Index)
		{
			FMagicWorld Test;
			UWarUnit* Hero = Test.Hero(Heroes[Index]);
			Test.Building(TEXT("citadel"), 1, 9000.f, 9000.f);
			Test.Run(1.1f);
			Is[Index] = Ask(Test, *Hero);
		}
		TestTrue(FString::Printf(TEXT("%s: %.3f with the item, %.3f with the skill, %.3f with neither"), What, Is[0], Is[1], Is[2]), FMath::IsNearlyEqual(Is[0], Is[1], 0.001) && !FMath::IsNearlyEqual(Is[0], Is[2], 0.001));
	};
	const auto Economy = [](FMagicWorld& Test) -> UWarEconomy& { return *Test.World->GetSubsystem<UWarEconomy>(); };
	const FWarSpell& Group = *WarMagic::Find(TEXT("heal-group"));
	Same(TEXT("Combat"), EWarSkill::Combat, 4, [](FMagicWorld& Test, UWarUnit& Hero) { return Test.Combat.Fighter(Hero).Combat; });
	Same(TEXT("Speed"), EWarSkill::Speed, 4, [](FMagicWorld&, UWarUnit& Hero) { return Hero.SpeedPoints(); });
	Same(TEXT("Resistance"), EWarSkill::Resistance, 4, [](FMagicWorld& Test, UWarUnit& Hero) { return Test.Combat.Resistance(Hero); });
	Same(TEXT("Resistance that helps his army"), EWarSkill::Resistance, 15, [](FMagicWorld& Test, UWarUnit&) { const UWarUnit* Friend = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f); return Test.Combat.Resistance(*Friend); });
	Same(TEXT("Morale"), EWarSkill::Morale, 4, [](FMagicWorld& Test, UWarUnit& Hero) { return Test.Combat.MoraleOf(Hero); });
	Same(TEXT("Morale in the fight"), EWarSkill::Morale, 12, [](FMagicWorld& Test, UWarUnit&) { const UWarUnit* Friend = Test.Unit(TEXT("dwarf-infantry"), 1, 300.f, 0.f); Test.Run(1.1f); return Test.Combat.Fighter(*Friend).Combat; });
	Same(TEXT("Magery: mana"), EWarSkill::Magery, 6, [](FMagicWorld& Test, UWarUnit& Hero) { return Test.Combat.MostMana(Hero); });
	Same(TEXT("Magery: casting"), EWarSkill::Magery, 20, [&](FMagicWorld& Test, UWarUnit& Hero) { return Test.Magic.Skill(Hero, *WarMagic::Find(TEXT("stoneskin"))); });
	Same(TEXT("Command: how far he converts"), EWarSkill::Command, 3, [&](FMagicWorld& Test, UWarUnit& Hero) { return Economy(Test).Reach(Hero); });
	Same(TEXT("Command: how far his spells go"), EWarSkill::Command, 3, [&](FMagicWorld& Test, UWarUnit& Hero) { return Test.Combat.SpellReach(Hero, Group, 0); });
	Same(TEXT("Command: his army"), EWarSkill::Command, 6, [](FMagicWorld& Test, UWarUnit&) { return Test.Match->Side(1)->ArmyLimit; });
	Same(TEXT("Conversion"), EWarSkill::Conversion, 5, [&](FMagicWorld& Test, UWarUnit& Hero) { return Economy(Test).ConvertSeconds(Hero); });
	Same(TEXT("Conversion by his generals"), EWarSkill::Conversion, 25, [&](FMagicWorld& Test, UWarUnit&) { return Economy(Test).ConvertSeconds(*Test.Unit(TEXT("dwarf-lord"), 1, 400.f, 0.f)); });
	Same(TEXT("Merchant"), EWarSkill::Merchant, 5, [](FMagicWorld& Test, UWarUnit&) { return Test.World->GetSubsystem<UWarBuildings>()->Price(1, FWarCost{1000, 0, 0, 0})[EWarResource::Gold]; });
	Same(TEXT("Training: new units"), EWarSkill::Training, 15, [](FMagicWorld& Test, UWarUnit&) { return Test.World->GetSubsystem<UWarExperience>()->Start(1); });
	Same(TEXT("Health: how fast his army recovers"), EWarSkill::Health, 10, [](FMagicWorld& Test, UWarUnit&)
	{
		UWarUnit* Friend = Test.Stander(TEXT("dwarf-infantry"), 1, 300.f);
		Friend->Hits = 100.f;
		Test.Run(40.f);
		return Friend->Hits;
	});

	{
		FMagicWorld Test;
		const UWarUnit* Plain = Test.Hero(FMagicWorld::Learned(Smith));
		const UWarUnit* Strong = Test.Hero(With(Smith, TEXT("combat"), 5), 2, 9000.f);
		const UWarUnit* Healthy = Test.Hero(With(Smith, TEXT("health"), 5), 2, 9000.f, 9000.f);
		TestTrue(TEXT("Combat of an item does no more damage"), Test.Combat.Fighter(*Strong).Damage == Test.Combat.Fighter(*Plain).Damage);
		TestTrue(TEXT("Health of an item gives no more hits"), Healthy->MaxHits == Plain->MaxHits);
		const FWarSpell& Stone = *WarMagic::Find(TEXT("stoneskin"));
		const FWarSpell& Berry = *WarMagic::Find(TEXT("gemberry"));
		const UWarUnit* Learned = Test.Hero(With(Smith, TEXT("spells"), 4), 2, 9000.f, -9000.f);
		TestTrue(TEXT("Spells: 4 more in a sphere he has"), Test.Magic.Skill(*Learned, Stone) - Test.Magic.Skill(*Plain, Stone) == 4);
		TestTrue(TEXT("none in the others"), Test.Magic.Skill(*Learned, Berry) == Test.Magic.Skill(*Plain, Berry));
		const auto Value = [](const TArray<TPair<FString, FString>>& Lines, const TCHAR* Of) { const auto* Found = Lines.FindByPredicate([&](const TPair<FString, FString>& Each) { return Each.Key == Of; }); return Found ? Found->Value : FString(); };
		const FWarHeroPanel Panel = WarHud::Hero(*Test.Match, *Strong), Without = WarHud::Hero(*Test.Match, *Plain);
		TestEqual(TEXT("his sheet shows it beside his own"), Value(Panel.Skills, TEXT("Combat")), Value(Without.Skills, TEXT("Combat")) + TEXT(" +5"));
		TestEqual(TEXT("and so for the others"), Value(WarHud::Hero(*Test.Match, *Healthy).Skills, TEXT("Health")), Value(Without.Skills, TEXT("Health")) + TEXT(" +5"));
		TestTrue(TEXT("his own Combat stays"), Strong->UnitType().Combat == Plain->UnitType().Combat);
	}
	return true;
}

WAR_TEST(FWarItemsSetPowersTest, "Hero.Items.SetPowers")
bool FWarItemsSetPowersTest::RunTest(const FString&)
{
	constexpr int32 Fire = int32(EWarDamage::Fire), Magic = int32(EWarDamage::Magic);
	{
		FMagicWorld Test;
		const UWarUnit* Plain = Test.Hero(InSet({}));
		const UWarUnit* Flame = Test.Hero(InSet({TEXT("flamestaff"), TEXT("flametorc"), TEXT("flamecrown")}), 1, 2000.f);
		const UWarUnit* Ice = Test.Hero(InSet({TEXT("iceblade"), TEXT("iceshield"), TEXT("icehelm")}), 1, 4000.f);
		const UWarUnit* Two = Test.Hero(InSet({TEXT("iceblade"), TEXT("iceshield")}), 1, 6000.f);
		TestTrue(TEXT("Fire: no fire hurts him"), Test.Combat.Fighter(*Flame).Armor[Fire] == 9 && Test.Combat.Fighter(*Flame).Armor[Magic] == Test.Combat.Fighter(*Plain).Armor[Magic]);
		TestTrue(TEXT("Ice: no magic"), Test.Combat.Fighter(*Ice).Armor[Magic] == 9 && Test.Combat.Fighter(*Ice).Armor[Fire] == Test.Combat.Fighter(*Plain).Armor[Fire]);
		TestTrue(TEXT("two are not enough"), Test.Combat.Fighter(*Two).Armor[Magic] == Test.Combat.Fighter(*Plain).Armor[Magic]);
		FWarHero Sly = InSet({TEXT("snakeblade"), TEXT("snakeskin-boots"), TEXT("snakestone-gem")});
		TestEqual(TEXT("the Snake: 10 in 100 kill outright"), Test.Combat.Fighter(*Test.Hero(Sly, 1, 8000.f)).Assassin, 10);
		FWarHero Pale = InSet({TEXT("vampiric-blade"), TEXT("vampiric-standard"), TEXT("vampiric-medallion")});
		TestTrue(TEXT("the Vampire: a third of his damage heals him"), FMath::IsNearlyEqual(Test.Combat.Fighter(*Test.Hero(Pale, 1, 10000.f)).Drain, 1.f / 3.f, 0.001f));
		Pale.Abilities = {TEXT("vampirism")};
		TestTrue(TEXT("a half with the ability"), FMath::IsNearlyEqual(Test.Combat.Fighter(*Test.Hero(Pale, 1, 12000.f)).Drain, 0.5f, 0.001f));
	}
	{
		// 6, 2, 20 and 2 of a hero, three times over (0x520520, 0x520800, 0x523d50).
		FMagicWorld Test;
		UWarBuilding* Tower = Test.Building(TEXT("tower"), 1, 3000.f, 0.f);
		const FWarFighter Alone = Test.Combat.Fighter(*Tower);
		Tower->Crew.Add(Test.Hero(InSet({TEXT("dwarven-shortblade"), TEXT("dwarven-emblem"), TEXT("dwarven-mail")})));
		const FWarFighter Now = Test.Combat.Fighter(*Tower);
		TestTrue(FString::Printf(TEXT("the Dwarves: 18 Combat, 6 Speed, 60 damage, 6 range: %d %.0f %d %d"), Now.Combat - Alone.Combat, Now.Speed - Alone.Speed, Now.Damage - Alone.Damage, Now.Range - Alone.Range),
			Now.Combat - Alone.Combat == 18 && FMath::RoundToInt32(Now.Speed - Alone.Speed) == 6 && Now.Damage - Alone.Damage == 60 && Now.Range - Alone.Range == 6);
	}
	{
		FMagicWorld Test;
		const UWarUnit* Plain = Test.Hero(InSet({}, TEXT("runemaster")));
		FWarHero Elf = InSet({TEXT("staff-of-elvenkind"), TEXT("boots-of-elvenkind"), TEXT("crown-of-elvenkind")}, TEXT("runemaster"));
		Elf.Extra[int32(EWarSkill::Magery)] = -6; // what the staff gives
		const UWarUnit* Quick = Test.Hero(Elf, 2, 20000.f);
		const float One = Test.Combat.Mana(*Plain), Two = Test.Combat.Mana(*Quick);
		Test.Run(18.f);
		const float Had = Test.Combat.Mana(*Plain) - One, Has = Test.Combat.Mana(*Quick) - Two;
		TestTrue(FString::Printf(TEXT("the Elves: mana three times as fast, %.2f and %.2f"), Had, Has), Had > 1.f && FMath::IsNearlyEqual(Has, 3.f * Had, 0.1f));
	}
	{
		FMagicWorld Test;
		UWarUnit* Elcor = Test.Hero(InSet({TEXT("elcors-wand"), TEXT("elcors-amulet"), TEXT("elcors-standard")}), 2, 20000.f);
		UWarUnit* Friend = Test.Stander(TEXT("dwarf-infantry"), 2, 20000.f, 300.f);
		UWarUnit* Foe = Test.Hero(FMagicWorld::Master(TEXT("necromancy")), 1, 20000.f, -400.f);
		Test.Run(1.1f);
		for (UWarUnit* Each : {Elcor, Friend}) { Each->MaxHits = 1000.f; Each->Hits = 100.f; }
		Test.Run(60.f);
		const float Has = Elcor->Hits - 100.f, Army = Friend->Hits - 100.f;
		TestTrue(FString::Printf(TEXT("Elcor: he recovers three times as fast as his army, %.0f and %.0f"), Has, Army), Army >= 5.f && FMath::Abs(Has - 3.f * Army) <= 2.f);
		for (int32 Try = 0; Try < 12; ++Try) { Test.Cast(*Foe, TEXT("poison-cloud")); }
		TestTrue(TEXT("and no poison takes him"), Test.Combat.Illness(*Elcor).IsNone());
		TestFalse(TEXT("but his army"), Test.Combat.Illness(*Friend).IsNone());
	}
	{
		// The same match won by two heroes: 11 points, 25 in 100 for Training, and for Sirian all of it twice.
		for (const bool bSirian : {false, true})
		{
			FMagicWorld Test;
			UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
			Test.Match->Side(2)->bComputer = true;
			Heroes.Open(1, TEXT("dwarf-hero"), FString());
			Heroes.Across = 110.f;
			Heroes.Keep(1, bSirian ? InSet({TEXT("sirians-greatsword"), TEXT("sirians-shield"), TEXT("sirians-breastplate")}).Items : FWarHeroItems());
			TestEqual(TEXT("Sirian: twice the experience"), Heroes.Worth(*Test.Match->Side(1), true), bSirian ? 26 : 13);
		}
	}
	return true;
}

WAR_TEST(FWarItemsKeptTest, "Hero.Items.Kept")
bool FWarItemsKeptTest::RunTest(const FString&)
{
	const FString Slot(TEXT("WarlordsItemTest"));
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	FWarHeroItems His;
	FWarItem Sword = Ring(TEXT("combat"), 2);
	Sword.Kind = TEXT("sword");
	Sword.Name = TEXT("The Steel Sword");
	His.Put(2, Sword);
	His.Put(9, WarItems::Artifact(TEXT("icehelm")));
	{
		FMagicWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Heroes.Open(1, TEXT("dwarf-hero"), Slot);
		TestTrue(TEXT("a new hero has nothing"), Heroes.Own()->Items.IsEmpty());
		Heroes.Keep(2, His);
		TestTrue(TEXT("what others have is not his"), Heroes.Own()->Items.IsEmpty());
		Heroes.Keep(1, His);
		TestTrue(TEXT("he has it at once"), Heroes.Own()->Items.At(2).Name == TEXT("The Steel Sword"));
		TestFalse(TEXT("but it is saved with the end of the match"), UGameplayStatics::DoesSaveGameExist(Slot, 0));
		Heroes.Learn(5);
	}
	{
		FMagicWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Heroes.Open(1, TEXT("dwarf-hero"), Slot);
		const FWarHeroItems& Now = Heroes.Own()->Items;
		TestTrue(TEXT("the next match knows what he wears and carries"), Now.At(2).Name == TEXT("The Steel Sword") && Now.Bonus(EWarSkill::Combat) == 2 && Now.At(9).Artifact == TEXT("icehelm") && Now.Room() == 7);
		const UWarUnit* Hero = Test.Match->SpawnUnit(TEXT("dwarf-hero"), 1, FVector::ZeroVector, 0.f, Heroes.Own());
		TestEqual(TEXT("and he fights with it"), Test.Combat.Fighter(*Hero).Combat, 14);
	}
	// A hero saved before there were items: the same file, without that name in it.
	TArray<uint8> File;
	if (TestTrue(TEXT("the file is there"), UGameplayStatics::LoadDataFromSlot(File, Slot, 0)))
	{
		const ANSICHAR Name[] = "Items";
		int32 Found = 0;
		for (int32 Index = 0; Index + int32(sizeof(Name)) <= File.Num(); ++Index)
		{
			if (FMemory::Memcmp(&File[Index], Name, sizeof(Name)) == 0) { File[Index] = 'X'; ++Found; }
		}
		TestTrue(TEXT("with the name of the items"), Found > 0);
		UGameplayStatics::SaveDataToSlot(File, Slot, 0);
		FMagicWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Heroes.Open(1, TEXT("dwarf-hero"), Slot);
		TestTrue(TEXT("an old hero loads as he was, with nothing on him"), Heroes.Own()->Experience == 5 && Heroes.Own()->Items.IsEmpty());
	}
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	return true;
}

#endif
