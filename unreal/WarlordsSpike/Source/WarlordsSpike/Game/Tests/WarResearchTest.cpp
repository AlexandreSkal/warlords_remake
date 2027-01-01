#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Economy/WarEconomy.h"
#include "Game/Economy/WarTrade.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Hud/WarScreen.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarPlayerController.h"

#if WITH_DEV_AUTOMATION_TESTS

// What the researches do, as in WBC2 (T725). Numbers: content/mechanics/research.json and the cards of content/mechanics-map.

namespace
{
	struct FResearchWorld : FWarHudWorld
	{
		AWarSide& Side;
		UWarBuildings& Works;
		UWarCombat& Combat;

		explicit FResearchWorld(FName Race) : Side(*Match->Side(1)), Works(*World->GetSubsystem<UWarBuildings>()), Combat(*World->GetSubsystem<UWarCombat>())
		{
			Side.Race = Race;
			Side.StockLimit = 9000;
			Side.Stock = {9000, 9000, 9000, 9000};
		}

		/** All that somebody could notice about a unit, in words. */
		FString Of(const UWarUnit& Unit) const
		{
			const FWarFighter Now = Combat.Fighter(Unit);
			FString Text = FString::Printf(TEXT("combat %d damage %d range %d speed %.1f armor"), Now.Combat, Now.Damage, Now.Range, Unit.SpeedPoints());
			for (const int32 Each : Now.Armor) { Text += FString::Printf(TEXT(" %d"), Each); }
			Text += FString::Printf(TEXT(" view %.0f disease %d"), UWarSight::Of(Unit), Now.Disease);
			for (const TCHAR* Foe : {TEXT("dwarf-infantry"), TEXT("squire"), TEXT("skeleton")})
			{
				const FWarFighter Them = WarRules::OnPaper(*FWarCatalog::Get().Unit(Foe));
				Text += FString::Printf(TEXT(" %s %d"), Foe, Now.Range > 0 ? WarRules::ShotDamage(Now, Them) : WarRules::BlowDamage(Now, Them, EWarBlow::Good));
			}
			FWarFighter Archer = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("squire")));
			Text += FString::Printf(TEXT(" arrow %d"), WarRules::ShotDamage(Archer, Now));
			if (Unit.Has(TEXT("hero")))
			{
				Text += FString::Printf(TEXT(" converts %.0f"), World->GetSubsystem<UWarEconomy>()->ConvertSeconds(Unit));
			}
			return Text;
		}

		/** And about the side: what its buildings and mines do, and what it may have and do. */
		FString OfSide(const TArray<UWarBuilding*>& Town, const UWarMine& Mine, const TArray<UWarUnit*>& Army) const
		{
			FString Text = FString::Printf(TEXT("mine %.2f school %d"), World->GetSubsystem<UWarEconomy>()->IncomePerSecond(Mine), World->GetSubsystem<UWarExperience>()->Start(1));
			for (UWarBuilding* Each : Town)
			{
				Text += FString::Printf(TEXT("; %s hits %.0f repair %d view %.0f"), *Each->Type.ToString(), Each->MaxHits, Works.RepairPrice(*Each, false).Gold + Works.RepairPrice(*Each, false).Metal, UWarSight::Of(*Each));
				for (const FWarOffer& Offer : Each->Plan().Trains) { Text += TEXT(", ") + Offer.Id.ToString() + Works.WhyNotTrain(*Each, Offer.Id); }
				for (const FWarButton& Button : WarHud::Grid(*Match, 1, {Each})) { Text += TEXT(", ") + Button.Id.ToString() + Button.Why; }
			}
			for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
			{
				if (Each.Value.Race == Side.Race) { Text += TEXT("; ") + Each.Key.ToString() + Works.WhyNotBuild(1, Each.Key); }
			}
			for (const UWarUnit* Each : Army)
			{
				for (const FWarButton& Button : WarHud::Grid(*Match, 1, {const_cast<UWarUnit*>(Each)})) { Text += TEXT("; ") + Button.Id.ToString() + Button.Why; }
				Text += Each->Has(TEXT("builder")) ? FString::Printf(TEXT(" builds in %.0f"), Works.BuildSeconds(*Each, Town[0]->Type)) : FString();
			}
			return Text;
		}
	};
}

/** Every research on sale does something, for who lives and for who comes, so that nobody pays for nothing. */
WAR_TEST(FWarResearchAllTest, "Research.All")
bool FWarResearchAllTest::RunTest(const FString&)
{
	int32 Walked = 0;
	for (const TCHAR* Race : {TEXT("dwarves"), TEXT("humans"), TEXT("orcs")})
	{
		TArray<FName> Houses, Types = {FName(FString(Race) == TEXT("dwarves") ? TEXT("dwarf-hero") : FString(Race) == TEXT("humans") ? TEXT("human-hero") : TEXT("orc-hero"))};
		for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
		{
			const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(Each.Key);
			if (Each.Value.Race == Race && (!Plan.Trains.IsEmpty() || !Plan.Researches.IsEmpty()))
			{
				Houses.Insert(Each.Key, Plan.bBase ? 0 : Houses.Num());
				for (const FWarOffer& Offer : Plan.Trains) { Types.AddUnique(Offer.Id); }
			}
		}
		for (const FName House : Houses)
		{
			for (const FWarOffer& Offer : FWarBuildingPlan::Of(House).Researches)
			{
				if (UWarTrade::IsNeedless(House, Race, Offer.Id))
				{
					continue;
				}
				const FString Name = FString(Race) + TEXT(", ") + Offer.Name;
				++Walked;
				FResearchWorld Test(Race);
				TArray<UWarBuilding*> Town;
				UWarBuilding* School = nullptr;
				for (const FName Each : Houses)
				{
					Town.Add(Test.Building(Each, 1, -30000.f + 3000.f * Town.Num(), 12000.f));
					Town.Last()->Level = Town.Last()->Plan().Levels.Num();
					Town.Last()->Hits = Town.Last()->MaxHits * 0.5f;
					School = Each == House ? Town.Last() : School;
				}
				// All that comes before it, in whatever building.
				for (TArray<FName> Needs = Offer.Requires; !Needs.IsEmpty();)
				{
					const FName Id = Needs.Pop();
					for (const FName Each : Houses)
					{
						if (const FWarOffer* Before = FWarBuildingPlan::Of(Each).Research(Id))
						{
							Test.Side.Known.AddUnique(Id);
							Needs.Append(Before->Requires);
							break;
						}
					}
				}
				const UWarMine& Mine = *Test.Mine(EWarResource::Gold, 1, 1, 30000.f, 0.f);
				const auto Recruit = [&](float Y)
				{
					TArray<UWarUnit*> Made;
					for (const FName Each : Types) { Made.Add(Test.Unit(Each, 1, 200.f * Made.Num() - 1500.f, Y)); }
					return Made;
				};
				const auto Look = [&](const TArray<UWarUnit*>& Who)
				{
					TArray<FString> Seen;
					for (const UWarUnit* Each : Who) { Seen.Add(Each->Type.ToString() + TEXT(": ") + Test.Of(*Each)); }
					return Seen;
				};
				const auto Spirit = [&](const TArray<UWarUnit*>& Who)
				{
					TArray<float> Seen;
					for (const UWarUnit* Each : Who) { Seen.Add(FMath::RoundToFloat(Test.Combat.Mana(*Each))); }
					return Seen;
				};
				const TArray<UWarUnit*> Old = Recruit(0.f);
				Test.Run(1.5f); // the hero lifts them
				const TArray<FString> Before = Look(Old);
				const FString SideBefore = Test.OfSide(Town, Mine, Old);
				const TArray<float> ManaBefore = Spirit(Old);

				FWarCommand Command;
				Command.Verb = TEXT("research");
				Command.What = Offer.Id;
				Command.Subject = School;
				TestEqual(Name + TEXT(" may be researched"), Test.Match->Command(1, Command), FString());
				if (!School->Queue.IsEmpty()) { School->Queue[0].Seconds = War::StepSeconds; }
				Test.Run(1.5f);
				if (!TestTrue(Name + TEXT(" is known"), Test.Side.Known.Contains(Offer.Id)))
				{
					continue;
				}
				const TArray<FString> After = Look(Old);
				const TArray<float> ManaAfter = Spirit(Old);
				const FString SideAfter = Test.OfSide(Town, Mine, Old);
				bool bMana = false;
				for (int32 Index = 0; Index < Old.Num(); ++Index) { bMana |= ManaAfter[Index] - ManaBefore[Index] > 5.f; }
				TestTrue(Name + TEXT(" changes something"), After != Before || SideAfter != SideBefore || bMana);

				// Who comes afterwards has the same.
				for (UWarUnit* Each : Old)
				{
					Each->GetOwner()->SetActorLocation(Each->GetOwner()->GetActorLocation() + FVector(0.f, 30000.f, 0.f));
				}
				const TArray<UWarUnit*> New = Recruit(0.f);
				Test.Run(1.5f);
				const TArray<FString> Later = Look(New);
				for (int32 Index = 0; Index < Types.Num(); ++Index)
				{
					if (After[Index] != Before[Index])
					{
						TestEqual(Name + TEXT(", one who comes later"), Later[Index], After[Index]);
					}
				}
			}
		}
	}
	TestTrue(FString::Printf(TEXT("all were walked: %d"), Walked), Walked >= 50);
	return true;
}

/** Weaponsmith I and II and Mithril: +5 each to who strikes by hand on the ground. */
WAR_TEST(FWarResearchMeleeTest, "Research.Melee")
bool FWarResearchMeleeTest::RunTest(const FString&)
{
	FResearchWorld Test(TEXT("dwarves"));
	const auto Now = [&](FName Type) { return Test.Combat.Fighter(*Test.Unit(Type, 1, 0.f, 0.f)); };
	const TCHAR* const Hand[] = {TEXT("dwarf-infantry"), TEXT("dwarf-lord"), TEXT("knight"), TEXT("titan-dwarf"), TEXT("titan-orc")};
	// Who flies or carries a missile, and heroes, get nothing.
	const TCHAR* const Others[] = {TEXT("griffon"), TEXT("eagle"), TEXT("pegasus"), TEXT("harpy"), TEXT("dwarf-crossbow"), TEXT("dwarf-hero"), TEXT("human-hero"), TEXT("giant")};
	TMap<FName, FWarFighter> Before;
	for (const TCHAR* Each : Hand) { Before.Add(Each, Now(Each)); }
	for (const TCHAR* Each : Others) { Before.Add(Each, Now(Each)); }
	int32 More = 0;
	for (const TCHAR* Each : {TEXT("weaponsmith-1"), TEXT("weaponsmith-2"), TEXT("mithril")})
	{
		Test.Side.Known.Add(Each);
		More += 5;
		for (const TCHAR* Type : Hand) { TestEqual(FString::Printf(TEXT("%s: %s +%d in all"), Each, Type, More), Now(Type).Damage - Before[Type].Damage, More); }
		for (const TCHAR* Type : Others) { TestEqual(FString::Printf(TEXT("%s: %s as before"), Each, Type), Now(Type).Damage, Before[Type].Damage); }
	}
	TestEqual(TEXT("the armor of Mithril is for heroes too"), Now(TEXT("dwarf-hero")).Armor[0], FMath::Min(Before[TEXT("dwarf-hero")].Armor[0] + 1, 8));
	return true;
}

/** Dwarven Brew: 20 gold each, 4 more Combat and Speed for 120 s and no fear; by command, key and button. */
WAR_TEST(FWarResearchBrewTest, "Research.Brew")
bool FWarResearchBrewTest::RunTest(const FString&)
{
	const FName Brew(TEXT("dwarven-brew"));
	for (const int32 By : {0, 1, 2})
	{
		FResearchWorld Test(TEXT("dwarves"));
		AWarPlayerController* Player = Test.World->SpawnActor<AWarPlayerController>();
		Player->Possess(Test.World->SpawnActor<AWarCameraPawn>());
		FActorSpawnParameters How;
		How.Owner = Player;
		AWarScreen& Screen = *Test.World->SpawnActor<AWarScreen>(How);
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		UWarUnit* Bow = Test.Unit(TEXT("dwarf-crossbow"), 1, 400.f, 0.f);
		UWarUnit* Griffon = Test.Unit(TEXT("griffon"), 1, 800.f, 0.f);
		UWarUnit* Engine = Test.Unit(TEXT("ballista"), 1, 1200.f, 0.f);
		UWarUnit* Hero = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 20000.f);
		UWarUnit* Other = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 1000.f); // not asked
		const TArray<UWarUnit*> Group = {Axe, Bow, Griffon, Engine, Hero};
		Player->Select(TArray<UWarBody*>(Group));
		const auto Drink = [&]
		{
			if (By == 0)
			{
				FWarCommand Command;
				Command.Verb = TEXT("brew");
				Command.Units.Append(Group);
				(void)Test.Match->Command(1, Command);
			}
			else if (By == 1) { Screen.PressKey(EKeys::L); }
			else { Screen.Press(TEXT("brew")); }
			Test.Run(0.2f);
		};
		Test.Run(0.2f);
		TMap<UWarUnit*, FIntPoint> Sober;
		const auto Now = [&](UWarUnit* Who) { return FIntPoint(Test.Combat.Fighter(*Who).Combat, FMath::RoundToInt32(Who->SpeedPoints())); };
		for (UWarUnit* Each : {Axe, Bow, Griffon, Engine, Hero, Other}) { Sober.Add(Each, Now(Each)); }
		Test.Side.Stock.Gold = 100;
		Drink();
		TestTrue(TEXT("before the research there is none"), Test.Side.Stock.Gold == 100 && Now(Axe) == Sober[Axe]);
		UWarBody* const Thirsty[] = {Axe};
		const auto Shows = [&] { return WarHud::Grid(*Test.Match, 1, Thirsty).ContainsByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("brew"); }); };
		TestFalse(TEXT("nor its button"), Shows());
		Test.Side.Cheats |= 1 << int32(EWarCheat::Unlocked);
		TestTrue(TEXT("but with everything unlocked"), Shows());
		Test.Side.Cheats = 0;
		Test.Side.Known = {Brew};
		Test.Side.Stock.Gold = 39;
		Drink();
		TestTrue(TEXT("two Dwarves want 40 gold"), Test.Side.Stock.Gold == 39 && Now(Axe) == Sober[Axe]);
		Test.Side.Stock.Gold = 100;
		Drink();
		TestEqual(TEXT("which they take"), Test.Side.Stock.Gold, 60);
		UWarBody* const Shown[] = {Axe};
		TestEqual(TEXT("the panel says it"), WarHud::Panel(*Test.Match, 1, Shown).Doing, FString(TEXT("Drunk")));
		for (UWarUnit* Each : {Axe, Bow}) { TestEqual(Each->Type.ToString() + TEXT(" has 4 more Combat and Speed"), Now(Each), Sober[Each] + FIntPoint(4, 4)); }
		for (UWarUnit* Each : {Griffon, Engine, Hero, Other}) { TestEqual(Each->Type.ToString() + TEXT(" drinks nothing"), Now(Each), Sober[Each]); }
		Test.Run(60.f);
		Drink();
		TestEqual(TEXT("who is drunk does not pay again"), Test.Side.Stock.Gold, 60);
		Test.Run(58.f);
		TestEqual(TEXT("still after 118 s"), Now(Axe), Sober[Axe] + FIntPoint(4, 4));
		Test.Run(3.f);
		TestEqual(TEXT("sober after 120, whatever he asked meanwhile"), Now(Axe), Sober[Axe]);
		TestEqual(TEXT("and no hits lost"), Axe->Hits, Axe->MaxHits);
	}

	int32 Afraid[2] = {0, 0};
	for (const bool bDrunk : {false, true})
	{
		FResearchWorld Test(TEXT("dwarves"));
		Test.Side.Known = {Brew};
		FWarCommand Command;
		Command.Verb = TEXT("brew");
		TSet<UWarBody*> Shaken;
		for (int32 Index = 0; Index < 12; ++Index) { Command.Units.Add(Test.Unit(TEXT("dwarf-crossbow"), 1, 250.f * (Index % 4), 250.f * (Index / 4))); }
		if (bDrunk) { TestEqual(TEXT("all drink"), Test.Match->Command(1, Command), FString()); }
		UWarUnit* Giant = Test.Unit(TEXT("titan-human"), 2, 700.f, 300.f);
		Giant->Hits = Giant->MaxHits = 1000000.f;
		Test.Until([&]
		{
			for (UWarBody* Each : Command.Units)
			{
				Each->Hits = Each->MaxHits = 10000.f;
				if (!Test.Combat.Dread(*Each).IsNone()) { Shaken.Add(Each); }
			}
			return false;
		}, 100.f);
		Afraid[bDrunk] = Shaken.Num();
	}
	TestTrue(FString::Printf(TEXT("a Titan frightens the sober, %d of 12"), Afraid[0]), Afraid[0] > 0);
	TestEqual(TEXT("not the drunk"), Afraid[1], 0);

	FResearchWorld Computer(TEXT("dwarves"));
	Computer.Side.bComputer = true;
	Computer.Side.Known = {Brew};
	UWarUnit* Guard = Computer.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	const int32 Plain = Computer.Combat.Fighter(*Guard).Combat;
	Guard->Hurt(1.f, nullptr);
	Computer.Run(0.1f);
	TestTrue(TEXT("units of a computer drink by themselves when they are hit, for nothing"), Computer.Combat.Fighter(*Guard).Combat == Plain + 4 && Computer.Side.Stock.Gold == 9000);
	return true;
}

/** Mysticism: each level gives who casts 15 more mana, at the most and at once. */
WAR_TEST(FWarResearchManaTest, "Research.Mana")
bool FWarResearchManaTest::RunTest(const FString&)
{
	FResearchWorld Test(TEXT("humans"));
	for (const TCHAR* Each : {TEXT("mysticism"), TEXT("advanced-mysticism")})
	{
		TestNotNull(FString(Each) + TEXT(" is sold"), FWarBuildingPlan::Of(TEXT("library")).Research(Each));
	}
	const UWarUnit* Mage = Test.Unit(TEXT("white-mage"), 1, 0.f, 0.f);
	TestEqual(TEXT("a White Mage begins with 25"), Test.Combat.Mana(*Mage), 25.f);
	Test.Side.Known = {TEXT("mysticism")};
	Test.Run(War::StepSeconds * 4.f);
	TestEqual(TEXT("he has 15 more"), Test.Combat.Mana(*Mage), 40.f, 0.3f);
	Test.Combat.GiveMana(*Mage, 1000.f);
	TestEqual(TEXT("and may hold 65"), Test.Combat.Mana(*Mage), 65.f);
	Test.Side.Known.Add(TEXT("advanced-mysticism"));
	const UWarUnit* New = Test.Unit(TEXT("red-mage"), 1, 900.f, 0.f);
	const UWarUnit* Pike = Test.Unit(TEXT("pikeman"), 1, 1800.f, 0.f);
	Test.Run(War::StepSeconds * 4.f);
	TestEqual(TEXT("80 with the second"), Test.Combat.Mana(*Mage), 80.f, 0.3f);
	TestEqual(TEXT("a new Red Mage 20 and 30"), Test.Combat.Mana(*New), 50.f, 0.3f);
	TestEqual(TEXT("a Pikeman none"), Test.Combat.Mana(*Pike), 0.f);
	Test.Combat.GiveMana(*Mage, 1000.f);
	TestTrue(TEXT("the panel says so"), WarHud::Panel(*Test.Match, 1, {const_cast<UWarUnit*>(Mage)}).Lines.ContainsByPredicate([](const auto& Line) { return Line.Value == TEXT("80 / 80"); }));
	return true;
}

#endif
