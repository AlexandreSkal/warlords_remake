#include "Game/Magic/WarMagicTest.h"

#include "Game/Combat/WarExperience.h"
#include "Game/Computer/WarComputerHero.h"
#include "Game/Hero/WarHeroes.h"
#include "Game/Hud/WarHudModel.h"
#include "Kismet/GameplayStatics.h"
#include "Components/BoxComponent.h"
#include "Engine/CollisionProfile.h"
#include "NavMesh/NavMeshBoundsVolume.h"

#if WITH_DEV_AUTOMATION_TESTS

// Every number here is of WBC2: its program, where the cards of content/mechanics-map/magic.json say so, or extracted/spells.json.

WAR_TEST(FWarMagicRulesTest, "Magic.Rules")
bool FWarMagicRulesTest::RunTest(const FString&)
{
	const int32 Rune = FMagicWorld::SphereOf(TEXT("rune")), Nature = FMagicWorld::SphereOf(TEXT("nature"));
	TestEqual(TEXT("all spells of WBC2 are there"), WarMagic::Spells().Num(), 103);
	FWarHero Smith = FMagicWorld::Learned(TEXT("runemaster"));
	TestTrue(TEXT("a Runemaster has 10 in Rune, 10 in common spells, none elsewhere"), WarMagic::Skill(Smith, Rune) == 10 && WarMagic::Skill(Smith, 0) == 10 && WarMagic::Skill(Smith, Nature) == 0);
	TestTrue(TEXT("a Ranger 5 in Nature, and 6 in common ones"), WarMagic::Skill(FMagicWorld::Learned(TEXT("ranger")), Nature) == 5 && WarMagic::Skill(FMagicWorld::Learned(TEXT("ranger")), 0) == 6);
	TestEqual(TEXT("a Merchant none"), WarMagic::Skill(FMagicWorld::Learned(TEXT("merchant")), 0), 0);
	FWarHero Priest;
	Priest.Profession = TEXT("priest");
	Priest.Level = 3;
	TestEqual(TEXT("a young Priest 6 in common ones"), WarMagic::Skill(Priest, 0), 6);
	for (const FIntPoint& Each : {FIntPoint(-3, 10), FIntPoint(0, 10), FIntPoint(1, 10), FIntPoint(2, 20), FIntPoint(10, 60), FIntPoint(20, 90), FIntPoint(30, 100), FIntPoint(70, 100)})
	{
		TestEqual(FString::Printf(TEXT("chance at skill %d"), Each.X), WarMagic::Chance(Each.X), Each.Y);
	}
	TestEqual(TEXT("no Mastery without the ability"), WarMagic::Degree(Smith, Rune), 0);
	Smith.Abilities = {TEXT("rune-mastery")};
	TestEqual(TEXT("Mastery with it"), WarMagic::Degree(Smith, Rune), 1);
	Smith.Abilities.Add(TEXT("rune-grandmastery"));
	TestEqual(TEXT("Grand Mastery with it"), WarMagic::Degree(Smith, Rune), 2);
	TestTrue(TEXT("a computer has Mastery at 9 and Grand Mastery at 16"), WarMagic::Degree(FMagicWorld::Learned(TEXT("runemaster"), 8), Rune, true) == 0
		&& WarMagic::Degree(FMagicWorld::Learned(TEXT("runemaster"), 9), Rune, true) == 1 && WarMagic::Degree(FMagicWorld::Learned(TEXT("runemaster"), 16), Rune, true) == 2);
	TestEqual(TEXT("a Ranger only Mastery"), WarMagic::Degree(FMagicWorld::Learned(TEXT("ranger"), 16), Nature, true), 1);
	return true;
}

/** What abilities give to magic (program 0x543aa0, 0x434e10). */
WAR_TEST(FWarMagicAbilitiesTest, "Magic.Abilities")
bool FWarMagicAbilitiesTest::RunTest(const FString&)
{
	const auto With = [](FName Class, TArray<FName> Abilities) { FWarHero Made = FMagicWorld::Learned(Class); Made.Abilities = Abilities; return Made; };
	struct FCase { const TCHAR* Ability; const TCHAR* Class; const TCHAR* Sphere; int32 Skill; const TCHAR* First; };
	for (const FCase& Each : {FCase{TEXT("rune-lore"), TEXT("fighter"), TEXT("rune"), 5, TEXT("stoneskin")}, FCase{TEXT("rune-lore"), TEXT("runemaster"), TEXT("rune"), 15, TEXT("stoneskin")},
		FCase{TEXT("chanting"), TEXT("fighter"), TEXT("chaos"), 5, TEXT("morph-combat")}, FCase{TEXT("herbalism"), TEXT("ranger"), TEXT("healing"), 5, TEXT("heal-self")},
		FCase{TEXT("fires-of-hades"), TEXT("summoner"), TEXT("pyromancy"), 5, TEXT("hand-of-flame")}, FCase{TEXT("disguise"), TEXT("thief"), TEXT("illusion"), 5, TEXT("shadowform")}})
	{
		const FWarHero Hero = With(Each.Class, {Each.Ability});
		TestEqual(FString(Each.Ability) + TEXT(": skill"), WarMagic::Skill(Hero, FMagicWorld::SphereOf(Each.Sphere)), Each.Skill);
		TestTrue(FString(Each.Ability) + TEXT(": its first spell, and no other"), WarMagic::Knows(Hero, *WarMagic::Find(Each.First)) && Hero.Magic.Spells.IsEmpty());
		TestTrue(FString(Each.Ability) + TEXT(": he may learn on"), WarMagic::Lessons(Hero).ContainsByPredicate([&](const FWarLesson& One) { return One.Id == Each.Sphere; }));
	}
	TestTrue(TEXT("a Fighter without one has no spell"), WarMagic::Lessons(With(TEXT("fighter"), {})).IsEmpty());
	for (int32 Sphere = 1; Sphere <= War::Spheres; ++Sphere)
	{
		TestEqual(TEXT("The Tenth Circle: 3 more in each"), WarMagic::Skill(With(TEXT("archmage"), {TEXT("the-tenth-circle")}), Sphere), 6);
	}
	const int32 Healing = FMagicWorld::SphereOf(TEXT("healing")), Alchemy = FMagicWorld::SphereOf(TEXT("alchemy")), Chaos = FMagicWorld::SphereOf(TEXT("chaos"));
	const FWarHero Paladin = With(TEXT("paladin"), {TEXT("spell-mastery")});
	TestTrue(TEXT("Spell Mastery: in both spheres of the Paladin"), WarMagic::Degree(Paladin, Healing) == 1 && WarMagic::Degree(Paladin, Alchemy) == 1 && WarMagic::Degree(Paladin, Chaos) == 0);
	const auto Gives = [&](const TCHAR* Ability, const TCHAR* Spell, int32 Degree) { return WarMagic::Points(With(TEXT("healer"), {Ability}), *WarMagic::Find(Spell), Degree); };
	TestTrue(TEXT("Touch of Purity: 50 more hits from four spells"), Gives(TEXT("touch-of-purity"), TEXT("heal-self"), 0) == 100 && Gives(TEXT("touch-of-purity"), TEXT("heal-group"), 1) == 150
		&& Gives(TEXT("touch-of-purity"), TEXT("sunshine"), 1) == 125 && Gives(TEXT("touch-of-purity"), TEXT("major-healing"), 2) == 550);
	TestTrue(TEXT("and no others"), Gives(TEXT("touch-of-purity"), TEXT("cure"), 2) == 50 && Gives(TEXT("touch-of-purity"), TEXT("cauterize"), 0) == 20);
	TestEqual(TEXT("nothing without it"), Gives(TEXT("healing-potion"), TEXT("heal-self"), 0), 50);

	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(With(TEXT("healer"), {TEXT("touch-of-purity")}));
		Hero->Hits = 100.f;
		Hero->MaxHits = 1000.f;
		const float Before = Hero->Hits;
		for (int32 Try = 0; Try < 40 && Hero->Hits < Before + 50.f; ++Try) { Test.Cast(*Hero, TEXT("heal-self")); }
		TestTrue(FString::Printf(TEXT("Heal Self gives 100: %.0f"), Hero->Hits - Before), FMath::Abs(Hero->Hits - Before - 100.f) <= 6.f);
	}
	{
		FMagicWorld Test;
		const UWarUnit* Plain = Test.Hero(With(TEXT("paladin"), {}));
		const UWarUnit* Calm = Test.Hero(With(TEXT("paladin"), {TEXT("meditation")}), 2, 9000.f);
		const float Begins = Test.Combat.Mana(*Plain);
		Test.Run(20.f);
		const float One = Test.Combat.Mana(*Plain) - Begins, Two = Test.Combat.Mana(*Calm) - Begins;
		TestTrue(FString::Printf(TEXT("Meditation: twice as fast, %.2f and %.2f"), One, Two), One > 1.f && FMath::IsNearlyEqual(Two, 2.f * One, 0.1f));
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(With(TEXT("summoner"), {TEXT("daemonlord")}));
		UWarUnit* Other = Test.Hero(With(TEXT("summoner"), {}), 2, 20000.f);
		// Far from both, so that no morale counts.
		const UWarUnit* Mine = Test.Stander(TEXT("daemon"), 1, 9000.f, 9000.f);
		const UWarUnit* Orc = Test.Stander(TEXT("orc"), 1, 9000.f, 9600.f);
		const UWarUnit* Theirs = Test.Stander(TEXT("daemon"), 2, 20000.f, 9000.f);
		Test.Run(1.5f);
		const auto Has = [&](const UWarUnit& Unit) { const FWarFighter Now = Test.Combat.Fighter(Unit); return FIntPoint(Now.Combat - Unit.UnitType().Combat, FMath::RoundToInt32(Now.Speed - Unit.UnitType().Speed)); };
		const FIntPoint Plain = Has(*Theirs);
		TestTrue(FString::Printf(TEXT("Daemonlord: 4 Combat and 2 Speed more, %d %d over %d %d"), Has(*Mine).X, Has(*Mine).Y, Plain.X, Plain.Y), Has(*Mine) - Plain == FIntPoint(4, 2));
		TestTrue(TEXT("only for Daemons"), Has(*Orc).X - Plain.X < 4 && Has(*Orc).Y - Plain.Y < 2);
		for (UWarUnit* Each : {Hero, Other}) { Each->Hurt(100000.f, nullptr); }
		Test.Run(1.5f);
		TestTrue(TEXT("and while he lives"), Has(*Mine) == Has(*Theirs));
	}
	return true;
}

WAR_TEST(FWarMagicManaTest, "Magic.Mana")
bool FWarMagicManaTest::RunTest(const FString&)
{
	FMagicWorld Test;
	const UWarUnit* Young = Test.Unit(TEXT("dwarf-hero"), 1, 0.f, 0.f); // Magery 10
	TestTrue(TEXT("Magery 10 holds 20 mana; level 1 begins with 1"), Test.Combat.MostMana(*Young) == 20.f && FMath::IsNearlyEqual(Test.Combat.Mana(*Young), 1.f, 0.01f));
	Test.Run(20.f);
	TestTrue(FString::Printf(TEXT("a point in 10 seconds: %.2f"), Test.Combat.Mana(*Young)), FMath::IsNearlyEqual(Test.Combat.Mana(*Young), 3.f, 0.05f));
	FWarHero Wise = FMagicWorld::Learned(TEXT("runemaster"), 7);
	Wise.Extra[int32(EWarSkill::Magery)] = 20; // 30 with Intelligence 5 and what the class gives
	const UWarUnit* Old = Test.Hero(Wise, 2, 9000.f);
	const int32 Magery = Old->UnitType().Skill(EWarSkill::Magery);
	TestTrue(FString::Printf(TEXT("at Magery %d 150 or more, and 7 at level 7"), Magery), Magery >= 30 && Test.Combat.MostMana(*Old) >= 150.f && Test.Combat.Mana(*Old) == 7.f);
	Test.Combat.GiveMana(*Young, 1000.f);
	TestEqual(TEXT("no more than the most"), Test.Combat.Mana(*Young), 20.f);
	return true;
}

WAR_TEST(FWarMagicLearnTest, "Magic.Learn")
bool FWarMagicLearnTest::RunTest(const FString&)
{
	const int32 Rune = FMagicWorld::SphereOf(TEXT("rune"));
	FWarHero Smith = FMagicWorld::Learned(TEXT("runemaster"));
	Smith.Points = 7;
	const auto Knows = [&](FName Spell) { return WarMagic::Knows(Smith, *WarMagic::Find(Spell)); };
	const auto Lesson = [&](FName What) { const TArray<FWarLesson> All = WarMagic::Lessons(Smith); const FWarLesson* Found = All.FindByPredicate([&](const FWarLesson& Each) { return Each.Id == What; }); return Found ? *Found : FWarLesson(); };
	TestTrue(TEXT("with the class come the first of the sphere and the common ones"), Knows(TEXT("stoneskin")) && Knows(TEXT("shield")) && Knows(TEXT("heroism")) && !Knows(TEXT("gem-of-wisdom")) && !Knows(TEXT("heal-self")));
	TestTrue(TEXT("the next three cost 1 each"), Lesson(TEXT("gem-of-wisdom")).Price == 1 && Lesson(TEXT("earthpower")).Price == 1 && Lesson(TEXT("earthpower")).Why.IsEmpty());
	TestTrue(TEXT("the fifth 2, after the second"), Lesson(TEXT("resist-magic")).Price == 2 && !Lesson(TEXT("resist-magic")).Why.IsEmpty() && !WarMagic::Learn(Smith, TEXT("resist-magic")) && Smith.Points == 7);
	TestTrue(TEXT("learned and paid"), WarMagic::Learn(Smith, TEXT("gem-of-wisdom")) && Smith.Points == 6 && Knows(TEXT("gem-of-wisdom")) && WarMagic::Learn(Smith, TEXT("resist-magic")) && Smith.Points == 4);
	TestFalse(TEXT("not twice"), WarMagic::Learn(Smith, TEXT("gem-of-wisdom")));
	TestTrue(TEXT("a point of skill costs 1, the next 2"), WarMagic::Learn(Smith, TEXT("rune")) && Smith.Points == 3 && Lesson(TEXT("rune")).Price == 2 && WarMagic::Learn(Smith, TEXT("rune")) && Smith.Points == 1 && WarMagic::Skill(Smith, Rune) == 12);
	TestTrue(TEXT("no third for 1 point"), !WarMagic::Learn(Smith, TEXT("rune")) && Lesson(TEXT("rune")).Why.Contains(TEXT("2")));
	TestTrue(TEXT("nothing of another sphere"), !WarMagic::Learn(Smith, TEXT("heal-self")) && Lesson(TEXT("heal-self")).Id.IsNone());
	FWarHero Druid = FMagicWorld::Learned(TEXT("druid"));
	Druid.Points = 100;
	TestTrue(TEXT("nothing that waits"), !WarMagic::Learn(Druid, TEXT("summon-treant")) && !WarMagic::Lessons(Druid).ContainsByPredicate([](const FWarLesson& Each) { return Each.Id == TEXT("summon-treant"); }));
	TestTrue(TEXT("a Merchant learns none"), WarMagic::Lessons(FMagicWorld::Learned(TEXT("merchant"))).IsEmpty());
	FWarHero All = FMagicWorld::Learned(TEXT("archmage"), 50);
	All.Points = 10000;
	for (bool bMore = true; bMore;)
	{
		bMore = false;
		for (const FWarLesson& Each : WarMagic::Lessons(All)) { bMore |= FMagicWorld::SphereOf(Each.Id) == 0 && WarMagic::Learn(All, Each.Id); }
	}
	int32 Open = 0, Waits = 0;
	for (const FWarSpell& Each : WarMagic::Spells()) { Open += WarMagic::Knows(All, Each); Waits += !Each.Works(); }
	TestTrue(FString::Printf(TEXT("an Archmage can come to all that work: %d, %d wait"), Open, Waits), Open + Waits == 103 && Open >= 60);

	// Kept from match to match.
	const FString Slot(TEXT("WarlordsTestMagic"));
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	{
		FMagicWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Heroes.Open(1, TEXT("dwarf-hero"), Slot);
		Heroes.Learn(80);
		TestFalse(TEXT("not before he has a class"), Heroes.Study(TEXT("gem-of-wisdom")));
		TestTrue(TEXT("a Priest and Runemaster"), Heroes.Choose(TEXT("priest")) && Heroes.Choose(TEXT("runemaster")) && Heroes.Study(TEXT("gem-of-wisdom")) && Heroes.Study(TEXT("rune")));
	}
	{
		FMagicWorld Test;
		UWarHeroes& Heroes = *Test.World->GetSubsystem<UWarHeroes>();
		Heroes.Open(1, TEXT("dwarf-hero"), Slot);
		TestTrue(TEXT("he still has it"), Heroes.Own()->Magic.Spells == TArray<FName>({TEXT("gem-of-wisdom")}) && Heroes.Own()->Magic.Bought[Rune - 1] == 1);
		TestTrue(TEXT("and can cast it"), Test.Magic.Knows(*Test.Match->SpawnUnit(TEXT("dwarf-hero"), 1, FVector::ZeroVector, 0.f, Heroes.Own()), *WarMagic::Find(TEXT("gem-of-wisdom"))));
	}
	UGameplayStatics::DeleteGameInSlot(Slot, 0);
	return true;
}

WAR_TEST(FWarMagicCastTest, "Magic.Cast")
bool FWarMagicCastTest::RunTest(const FString&)
{
	FMagicWorld Test;
	FWarHero Smith = FMagicWorld::Learned(TEXT("runemaster"));
	UWarUnit* Hero = Test.Hero(Smith);
	const FWarSpell& Skin = *WarMagic::Find(TEXT("stoneskin"));
	const int32 Bonus = WarMagic::Mana(Hero->UnitType().Skill(EWarSkill::Magery)).Bonus;
	TestEqual(TEXT("10 of the class, 4 of the spell and the bonus of Magery"), Test.Magic.Skill(*Hero, Skin), 14 + Bonus);
	TestEqual(TEXT("Shield has no 4"), Test.Magic.Skill(*Hero, *WarMagic::Find(TEXT("shield"))), 10 + Bonus);

	const FWarOrder Order = [] { FWarOrder Made; Made.Kind = EWarOrder::Cast; Made.What = TEXT("stoneskin"); return Made; }();
	const int32 Armor = Test.Combat.Fighter(*Hero).Armor[0];
	Hero->Give(Order);
	Test.Run(0.2f);
	TestTrue(TEXT("4 mana are not 12, and he is told"), Test.Combat.Mana(*Hero) >= 4.f && Test.Combat.Fighter(*Hero).Armor[0] == Armor && Test.Told == TArray<FString>({TEXT("Stoneskin: needs 8 mana more")}));

	// So often it works, and each time it is paid.
	int32 Works = 0;
	Test.Told.Reset();
	const int32 Chance = Test.Magic.Chance(*Hero, Skin);
	for (int32 Try = 0; Try < 200; ++Try)
	{
		Test.Combat.GiveMana(*Hero, 1000.f);
		const float Before = Test.Combat.Mana(*Hero);
		const int32 Failed = Test.Told.Num();
		Hero->Give(Order);
		Test.Run(0.1f);
		Works += Test.Told.Num() == Failed;
		if (!FMath::IsNearlyEqual(Before - Test.Combat.Mana(*Hero), 12.f, 0.1f)) { AddError(FString::Printf(TEXT("try %d cost %.2f"), Try, Before - Test.Combat.Mana(*Hero))); break; }
	}
	TestTrue(FString::Printf(TEXT("%d of 200 at %d in 100"), Works, Chance), Chance == WarMagic::Chance(14 + Bonus) && FMath::Abs(Works / 2 - Chance) <= 9);
	TestTrue(TEXT("a failure is told"), Test.Told.Contains(TEXT("Stoneskin has failed")));

	UWarUnit* Merchant = Test.Hero(FMagicWorld::Learned(TEXT("merchant")), 2, 9000.f);
	Test.Combat.GiveMana(*Merchant, 100.f);
	const float Full = Test.Combat.Mana(*Merchant);
	Merchant->Give(Order);
	Test.Run(0.1f);
	TestTrue(TEXT("who does not know it does nothing"), Test.Combat.Mana(*Merchant) >= Full && Test.Magic.Known(*Merchant).IsEmpty());
	return true;
}

/** Each spell for himself and his friends. */
WAR_TEST(FWarMagicFriendsTest, "Magic.Friends")
bool FWarMagicFriendsTest::RunTest(const FString&)
{
	const auto Of = [](const FMagicWorld& Test, const UWarBody* Who) { return Test.Combat.Fighter(*Who); };
	const int32 Fire = int32(EWarDamage::Fire), Spell = int32(EWarDamage::Magic);
	for (const int32 Degree : {0, 1, 2})
	{
		const auto By = [Degree](int32 Normal, int32 Mastery, int32 Grand) { return Degree == 0 ? Normal : Degree == 1 ? Mastery : Grand; };
		const FString At = FString::Printf(TEXT(", degree %d"), Degree);
		{
			FMagicWorld Test;
			FWarHero Who = FMagicWorld::Master(TEXT("healing"), Degree);
			UWarUnit* Hero = Test.Hero(Who);
			Hero->MaxHits = 5000.f;
			Hero->Hits = 1000.f;
			Test.Cast(*Hero, TEXT("heal-self"));
			TestTrue(TEXT("Heal Self 50, 150, 250") + At, FMath::IsNearlyEqual(Hero->Hits, 1000.f + By(50, 150, 250), 1.5f));
			UWarUnit* Pike = Test.Stander(TEXT("pikeman"), 1, 400.f);
			Pike->Hits = 1000.f;
			Test.Cast(*Hero, TEXT("heal-group"));
			TestTrue(TEXT("Heal Group 50, 100, 200") + At, FMath::IsNearlyEqual(Pike->Hits, 1000.f + By(50, 100, 200), 1.5f));
			const float Resists = Test.Combat.Resistance(*Pike), Speed = Pike->SpeedPoints();
			const int32 Brave = Test.Combat.MoraleOf(*Hero);
			Test.Cast(*Hero, TEXT("blessing"), 1.2f);
			TestEqual(TEXT("Blessing: Morale 2, 4, 6") + At, Test.Combat.MoraleOf(*Hero), Brave + By(2, 4, 6));
			Test.Cast(*Hero, TEXT("white-ward"));
			TestTrue(TEXT("White Ward: Resistance 8, 10, 12") + At, FMath::IsNearlyEqual(Test.Combat.Resistance(*Pike), Resists + By(8, 10, 12), 0.01f) || Resists > 10.f);
			const float Steps = Pike->SpeedPoints();
			Test.Cast(*Hero, TEXT("invigorate"));
			TestTrue(TEXT("Invigorate: Speed 2, 3, 4") + At, Pike->SpeedPoints() == Steps + By(2, 3, 4));
			Test.Run(61.f);
			TestTrue(TEXT("for a minute") + At, Pike->SpeedPoints() == Steps);
			Test.Cast(*Hero, TEXT("life-ward"));
			Hero->Hurt(100000.f, nullptr);
			TestTrue(TEXT("Life Ward: up again with all") + At, Hero->IsAlive() && Hero->Hits == Hero->MaxHits);
			Hero->Hurt(100000.f, nullptr);
			TestFalse(TEXT("once") + At, Hero->IsAlive());
			(void)Speed;
		}
		{
			FMagicWorld Test;
			UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("rune"), Degree));
			const FWarFighter Before = Of(Test, Hero);
			Test.Cast(*Hero, TEXT("stoneskin"));
			TestTrue(TEXT("Stoneskin: armor 2, 3, 4 against all") + At, Of(Test, Hero).Armor[0] == Before.Armor[0] + By(2, 3, 4) && Of(Test, Hero).Armor[Spell] == Before.Armor[Spell] + By(2, 3, 4));
			Test.Cast(*Hero, TEXT("stoneskin"));
			TestEqual(TEXT("not twice") + At, Of(Test, Hero).Armor[0], Before.Armor[0] + By(2, 3, 4));
			Test.Run(By(60, 120, 120) - 1.f);
			TestTrue(TEXT("as long as WBC2 says") + At, Of(Test, Hero).Armor[0] > Before.Armor[0]);
			Test.Run(2.f);
			TestEqual(TEXT("and no longer") + At, Of(Test, Hero).Armor[0], Before.Armor[0]);
			Test.Cast(*Hero, TEXT("resist-magic"));
			TestTrue(TEXT("Resist Magic: 5 against magic only") + At, Of(Test, Hero).Armor[Spell] == FMath::Min(Before.Armor[Spell] + 5, 8) && Of(Test, Hero).Armor[0] == Before.Armor[0]);
			Test.Cast(*Hero, TEXT("resist-missile"));
			TestTrue(TEXT("Resist Missile") + At, !Before.bResistsMissiles && Of(Test, Hero).bResistsMissiles);
			const UWarBuildings& Works = *Test.World->GetSubsystem<UWarBuildings>();
			const UWarUnit* Smith = Test.Unit(TEXT("dwarven-smith"), 1, 8000.f, 0.f);
			const float Builds = Works.BuildSeconds(*Smith, TEXT("armory"));
			Test.Cast(*Hero, TEXT("dig"));
			TestTrue(TEXT("Dig: a quarter, a third, half less") + At, FMath::IsNearlyEqual(Works.BuildSeconds(*Smith, TEXT("armory")) / Builds, By(75, 67, 50) / 100.f, 0.001f));
			UWarBuilding* House = Test.Building(TEXT("armory"), 1, 600.f, 0.f);
			House->MaxHits = 5000.f;
			House->Hits = 1000.f;
			Test.Cast(*Hero, TEXT("earthpower"));
			TestEqual(TEXT("Earthpower 200, 400, 800") + At, House->Hits, 1000.f + By(200, 400, 800));
			const int32 Units = Test.Match->Bodies().Num();
			Test.Cast(*Hero, TEXT("stonecall"));
			const UWarBody* Called = Test.Match->Bodies().Last();
			TestTrue(TEXT("Stonecall: an Earth Elemental with 0, 40, 80 experience") + At, Test.Match->Bodies().Num() == Units + 1 && Called->Type == TEXT("earth-elemental") && CastChecked<UWarUnit>(Called)->Experience == By(0, 40, 80) && CastChecked<UWarUnit>(Called)->bSummoned);
			Test.Match->Side(1)->ArmyLimit = 0;
			Test.Run(1.1f);
			Test.Match->Side(1)->ArmyLimit = 0;
			Test.Cast(*Hero, TEXT("stonecall"), 0.05f);
			TestTrue(TEXT("none without room") + At, Test.Told.Contains(TEXT("You have no room for new units")));
		}
		{
			FMagicWorld Test;
			UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("pyromancy"), Degree));
			UWarUnit* Pike = Test.Stander(TEXT("pikeman"), 1, 400.f);
			const FWarFighter Before = Of(Test, Pike), His = Of(Test, Hero);
			Test.Cast(*Hero, TEXT("firebreath"));
			const FWarFighter Now = Of(Test, Pike);
			TestTrue(TEXT("Firebreath: 20, 25, 30 fire damage, range 5, 5, 8, not he") + At, Now.Damage == By(20, 25, 30) && Now.Range == By(5, 5, 8) && Now.DamageType == EWarDamage::Fire && Of(Test, Hero).Range == 0);
			UWarUnit* Foe = Test.Stander(TEXT("pikeman"), 2, 850.f);
			Test.Run(8.f);
			TestTrue(TEXT("and it flies") + At, Foe->Hits < Foe->MaxHits - 15.f);
			Foe->GetOwner()->SetActorLocation(FVector(20000.f, 0.f, 90.f));
			Test.Cast(*Hero, TEXT("resist-fire"));
			TestTrue(TEXT("Resist Fire") + At, Test.Combat.Fireproof(*Pike) && Test.Combat.Fireproof(*Hero));
			const int32 Calm = Of(Test, Pike).Combat;
			Test.Cast(*Hero, TEXT("berserker"));
			TestTrue(TEXT("Berserker: Combat 6, 8, 10") + At, Test.Combat.Berserk(*Pike) && Of(Test, Pike).Combat == Calm + By(6, 8, 10));
			Pike->Experience = 0;
			Test.Cast(*Hero, TEXT("soul-flame"));
			TestEqual(TEXT("Soul Flame: 10, 15, 20 experience") + At, Pike->Experience, By(10, 15, 20));
			Test.Cast(*Hero, TEXT("soul-flame"));
			TestEqual(TEXT("up to 10, 20, 30") + At, Pike->Experience, By(10, 20, 30));
			(void)Before; (void)His;
		}
		{
			FMagicWorld Test;
			UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("common"), Degree));
			const int32 Armor = Of(Test, Hero).Armor[Fire];
			Test.Cast(*Hero, TEXT("shield"));
			TestEqual(TEXT("Shield: armor 1; a common spell has no Mastery") + At, Of(Test, Hero).Armor[Fire], Armor + 1);
			Test.Cast(*Hero, TEXT("silver-arrow"));
			TestTrue(TEXT("Silver Arrow: 30 damage, range 6") + At, Of(Test, Hero).Damage == 30 && Of(Test, Hero).Range == 6 && Of(Test, Hero).DamageType == EWarDamage::Piercing);
			UWarUnit* Flier = Test.Stander(TEXT("griffon"), 2, 600.f);
			TestTrue(TEXT("at fliers too") + At, Test.Combat.CanAttack(*Hero, *Flier));
			const float Reach = Test.Combat.SpellReach(*Hero, *WarMagic::Find(TEXT("calm")), 0);
			Test.Cast(*Hero, TEXT("heroism"));
			TestTrue(TEXT("Heroism: 2 cells farther") + At, FMath::IsNearlyEqual(Test.Combat.SpellReach(*Hero, *WarMagic::Find(TEXT("calm")), 0), Reach + 2.f * War::Cell, 0.1f));
		}
	}
	return true;
}

/** Nature, alchemy, summoning, illusion and ice for friends. */
WAR_TEST(FWarMagicOthersTest, "Magic.Others")
bool FWarMagicOthersTest::RunTest(const FString&)
{
	const auto Near = [](float A, float B) { return FMath::IsNearlyEqual(A, B, 1.5f); };
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("nature")));
		const int32 Combat = Test.Combat.Fighter(*Hero).Combat;
		Test.Cast(*Hero, TEXT("shillelagh"));
		TestEqual(TEXT("Shillelagh: Combat 3"), Test.Combat.Fighter(*Hero).Combat, Combat + 3);
		Hero->MaxHits = 1000.f;
		Hero->Hits = 100.f;
		Test.Cast(*Hero, TEXT("gemberry"));
		TestTrue(TEXT("Gemberry: 50 hits"), Near(Hero->Hits, 150.f));
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("alchemy")));
		const UWarBuildings& Works = *Test.World->GetSubsystem<UWarBuildings>();
		FWarCost Price;
		Price.Gold = 1000;
		const int32 Before = Works.Price(1, Price).Gold;
		Test.Cast(*Hero, TEXT("charm"));
		TestTrue(TEXT("Charm: Merchant 2 more, so all is cheaper"), Works.Price(1, Price).Gold < Before);
		UWarMine* Near2 = Test.Mine(EWarResource::Gold, 1, 2, 400.f, 0.f);
		UWarMine* Free = Test.Mine(EWarResource::Stone, 1, War::Neutral, 0.f, 400.f);
		UWarMine* Far = Test.Mine(EWarResource::Metal, 1, 2, 3000.f, 0.f);
		Test.Cast(*Hero, TEXT("acquire"));
		TestTrue(TEXT("Acquire: the mines within 5 cells"), Near2->GetSide() == 1 && Free->GetSide() == 1 && Far->GetSide() == 2);
	}
	{
		FMagicWorld Test;
		Test.Match->Side(1)->StartPoint = FVector(-8000.f, 500.f, 0.f);
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("summoning"), 1));
		UWarUnit* Rider = Test.Stander(TEXT("mercenary"), 1, 300.f);
		UWarUnit* Foot = Test.Stander(TEXT("pikeman"), 1, 0.f, 300.f);
		Test.Run(1.5f); // the hero lifts them
		const float Speed = Rider->SpeedPoints(), Walks = Foot->SpeedPoints();
		const int32 Armor = Test.Combat.Fighter(*Rider).Armor[0];
		Test.Cast(*Hero, TEXT("phantom-steed"));
		TestTrue(TEXT("Phantom Steed, Mastery: riders 3 faster, armor 2"), Rider->SpeedPoints() == Speed + 3.f && Foot->SpeedPoints() == Walks && Test.Combat.Fighter(*Rider).Armor[0] == Armor + 2);
		Test.Cast(*Hero, TEXT("blink"));
		const float Went = FVector::Dist2D(Hero->Place(), FVector::ZeroVector);
		TestTrue(FString::Printf(TEXT("Blink: somewhere else, %.0f cm away"), Went), Went > 50.f && Went <= Test.Combat.SpellReach(*Hero, *WarMagic::Find(TEXT("blink")), 1) + 60.f);
		Test.Cast(*Hero, TEXT("home-portal"));
		TestTrue(TEXT("Home Portal"), FVector::Dist2D(Hero->Place(), FVector(-8000.f, 500.f, 0.f)) < 150.f);
		const int32 Bodies = Test.Match->Bodies().Num();
		Test.Cast(*Hero, TEXT("daemongate"));
		TestTrue(TEXT("Daemongate, Mastery: a Daemon with 80 experience"), Test.Match->Bodies().Num() == Bodies + 1 && Test.Match->Bodies().Last()->Type == TEXT("daemon") && CastChecked<UWarUnit>(Test.Match->Bodies().Last())->Experience == 80);
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("illusion"), 2));
		const float Speed = Hero->SpeedPoints(), Resists = Test.Combat.Resistance(*Hero);
		Test.Cast(*Hero, TEXT("shadowform"), 1.2f);
		TestTrue(TEXT("Shadowform, Grand Mastery: Speed 4, Resistance 6"), Hero->SpeedPoints() == Speed + 4.f && Near(Test.Combat.Resistance(*Hero), Resists + 6.f));
		UWarWeather& Sky = *Test.World->GetSubsystem<UWarWeather>();
		const bool bNight = Sky.IsNight();
		Test.Cast(*Hero, TEXT("light-darkness"));
		TestNotEqual(TEXT("Light/Darkness"), Sky.IsNight(), bNight);
	}
	{
		FMagicWorld Test;
		UWarWeather& Sky = *Test.World->GetSubsystem<UWarWeather>();
		Sky.SetSky(EWarSky::Turns);
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("necromancy")));
		Test.Cast(*Hero, TEXT("darkstorm"));
		TestTrue(TEXT("Darkstorm: night and a storm"), Sky.IsNight() && Sky.Rain() == EWarRain::Storm);
		UWarUnit* Healer = Test.Hero(FMagicWorld::Master(TEXT("healing")), 2, 9000.f);
		Test.Cast(*Healer, TEXT("sunshine"));
		TestTrue(TEXT("Sunshine ends both"), !Sky.IsNight() && Sky.Rain() == EWarRain::None);
		UWarUnit* Pike = Test.Stander(TEXT("pikeman"), 1, 400.f);
		UWarUnit* Foe = Test.Stander(TEXT("pikeman"), 2, 400.f, 130.f);
		Test.Cast(*Hero, TEXT("vampirism"));
		Pike->Hits = 1000.f;
		Foe->Hurt(40.f, Pike);
		TestTrue(TEXT("Vampirism: a hit for every 4"), Near(Pike->Hits, 1010.f));
	}
	{
		FMagicWorld Test;
		UWarWeather& Sky = *Test.World->GetSubsystem<UWarWeather>();
		Sky.SetSky(EWarSky::Turns);
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("ice"), 1));
		UWarUnit* Rune = Test.Hero(FMagicWorld::Master(TEXT("rune")), 2, 9000.f);
		Test.Cast(*Hero, TEXT("storm"));
		TestTrue(TEXT("Storm, without the night"), Sky.Rain() == EWarRain::Storm && !Sky.IsNight());
		const int32 Armor = Test.Combat.Fighter(*Hero).Armor[0];
		Test.Cast(*Hero, TEXT("ice-armor"));
		TestEqual(TEXT("Ice Armor, Mastery: 3"), Test.Combat.Fighter(*Hero).Armor[0], Armor + 3);
		Test.Cast(*Hero, TEXT("calm"));
		TestEqual(TEXT("Calm takes it away"), Test.Combat.Fighter(*Hero).Armor[0], Armor);
		Test.Cast(*Hero, TEXT("ice-floe"));
		const FWarFighter Now = Test.Combat.Fighter(*Hero);
		TestTrue(TEXT("Ice Floe, Mastery: 60 magic damage, range 12, flies on"), Now.Damage == 60 && Now.Range == 12 && Now.DamageType == EWarDamage::Magic && Now.Missile->bPierces);
		const int32 Skill = Test.Magic.Skill(*Hero, *WarMagic::Find(TEXT("freeze")));
		Test.Cast(*Hero, TEXT("freeze-magic"));
		TestEqual(TEXT("Freeze Magic, Mastery: ice 8 better"), Test.Magic.Skill(*Hero, *WarMagic::Find(TEXT("freeze"))), Skill + 8);
		const float Mana = Test.Combat.Mana(*Rune);
		Test.Run(5.f);
		TestTrue(TEXT("and nobody regains mana"), Test.Combat.Mana(*Rune) == Mana);
		Test.Run(240.f);
		TestTrue(TEXT("for four minutes"), Test.Combat.Mana(*Rune) > Mana);
	}
	{
		FMagicWorld Test;
		FWarHero Poor = FMagicWorld::Learned(TEXT("runemaster"));
		Poor.Magic.Spells = {TEXT("gem-of-wisdom")};
		Poor.Extra[int32(EWarSkill::Magery)] = 2;
		UWarUnit* Hero = Test.Hero(Poor);
		const FWarSpell& Skin = *WarMagic::Find(TEXT("stoneskin"));
		const int32 Chance = Test.Magic.Chance(*Hero, Skin);
		for (int32 Try = 0; Try < 30 && Test.Magic.Chance(*Hero, Skin) == Chance; ++Try) { Test.Cast(*Hero, TEXT("gem-of-wisdom")); }
		TestEqual(TEXT("Gem of Wisdom: 20 more"), Test.Magic.Chance(*Hero, Skin), FMath::Min(Chance + 20, 100));
		Test.Cast(*Hero, TEXT("stoneskin"));
		TestEqual(TEXT("for one spell"), Test.Magic.Chance(*Hero, Skin), Chance);
	}
	return true;
}

/** What goes against enemies, or changes all. */
WAR_TEST(FWarMagicFoesTest, "Magic.Foes")
bool FWarMagicFoesTest::RunTest(const FString&)
{
	// Damage at the three degrees; a Pikeman has armor against it, so it is worked out by the rule of every blow.
	const struct { const TCHAR* Sphere; const TCHAR* Spell; int32 By[3]; EWarDamage Type; bool bHouses; float Wait; } Strikes[] = {
		{TEXT("pyromancy"), TEXT("hand-of-flame"), {20, 30, 40}, EWarDamage::Fire, false, 0.2f},
		{TEXT("pyromancy"), TEXT("ring-of-fire"), {60, 120, 240}, EWarDamage::Fire, false, 4.f},
		{TEXT("pyromancy"), TEXT("pillar-of-fire"), {160, 320, 640}, EWarDamage::Fire, false, 0.2f},
		{TEXT("pyromancy"), TEXT("armageddon"), {100, 200, 350}, EWarDamage::Fire, true, 0.2f},
		{TEXT("nature"), TEXT("call-lightning"), {40, 60, 120}, EWarDamage::Magic, false, 0.2f},
		{TEXT("rune"), TEXT("doomstones"), {30, 50, 80}, EWarDamage::Crushing, true, 0.2f},
		{TEXT("ice"), TEXT("hand-of-ice"), {20, 30, 40}, EWarDamage::Magic, false, 4.f},
		{TEXT("ice"), TEXT("ring-of-ice"), {80, 160, 320}, EWarDamage::Magic, false, 4.f},
		{TEXT("necromancy"), TEXT("ring-of-death"), {80, 160, 320}, EWarDamage::Magic, false, 4.f},
		{TEXT("ice"), TEXT("ice-storm"), {100, 200, 300}, EWarDamage::Magic, true, 0.2f},
		{TEXT("chaos"), TEXT("wildfire"), {50, 100, 150}, EWarDamage::Magic, true, 0.2f}};
	for (const auto& Each : Strikes)
	{
		for (const int32 Degree : {0, 1, 2})
		{
			FMagicWorld Test;
			UWarUnit* Hero = Test.Hero(FMagicWorld::Master(Each.Sphere, Degree));
			UWarUnit* Foe = Test.Stander(TEXT("pikeman"), 2, 250.f);
			UWarUnit* Far = Test.Stander(TEXT("pikeman"), 2, 2600.f);
			UWarUnit* Friend = Test.Stander(TEXT("pikeman"), 1, 0.f, 1500.f);
			UWarBuilding* House = Test.Building(TEXT("armory"), 2, -700.f, 0.f);
			const float Stands = House->Hits;
			const int32 Takes = WarRules::Through(Each.By[Degree], Test.Combat.Fighter(*Foe).Armor[int32(Each.Type)]);
			TArray<int32> Took;
			Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float Amount, UWarBody* By) { if (By == Hero && &Body == Foe) { Took.Add(FMath::RoundToInt32(Amount)); } });
			Test.Cast(*Hero, Each.Spell, Each.Wait);
			const FString Name = FString::Printf(TEXT("%s, degree %d"), Each.Spell, Degree);
			TestTrue(Name + FString::Printf(TEXT(": %d, through armor %d"), Each.By[Degree], Takes), Took.Contains(Takes));
			TestTrue(Name + TEXT(": nobody else"), Far->Hits == Far->MaxHits && Friend->Hits == Friend->MaxHits);
			TestEqual(Name + TEXT(": buildings"), House->Hits < Stands, Each.bHouses);
		}
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("nature")));
		UWarUnit* Foe = Test.Stander(TEXT("knight"), 2, 500.f);
		UWarUnit* Flier = Test.Stander(TEXT("griffon"), 2, 0.f, 500.f);
		const float Speed = Foe->SpeedPoints(), Flies = Flier->SpeedPoints();
		Test.Cast(*Hero, TEXT("entangle"));
		TestTrue(TEXT("Entangle: 4 slower on the ground"), Foe->SpeedPoints() == Speed - 4.f && Flier->SpeedPoints() == Flies);
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("ice")));
		UWarUnit* Foe = Test.Stander(TEXT("knight"), 2, 500.f);
		const float Speed = Foe->SpeedPoints();
		Test.Cast(*Hero, TEXT("freeze"));
		TestEqual(TEXT("Freeze: 6 slower"), Foe->SpeedPoints(), FMath::Max(Speed - 6.f, 1.f));
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("illusion")));
		UWarUnit* Foe = Test.Stander(TEXT("pikeman"), 2, 500.f);
		UWarUnit* Dead = Test.Stander(TEXT("skeleton"), 2, 0.f, 500.f);
		Test.Cast(*Hero, TEXT("scare"));
		TestTrue(TEXT("Scare: fear, but not for the Undead"), Test.Combat.Dread(*Foe) == TEXT("fear") && Test.Combat.Dread(*Dead).IsNone());
		Test.Run(46.f);
		TestTrue(TEXT("for 45 seconds"), Test.Combat.Dread(*Foe).IsNone());
		Test.Cast(*Hero, TEXT("awe"));
		TestEqual(TEXT("Awe"), Test.Combat.Dread(*Foe), FName(TEXT("awe")));
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("necromancy")));
		UWarUnit* Foe = Test.Stander(TEXT("pikeman"), 2, 500.f);
		UWarUnit* Orc = Test.Stander(TEXT("orc"), 2, 0.f, 500.f);
		Test.Cast(*Hero, TEXT("poison-cloud"));
		TestTrue(TEXT("Poison Cloud, but Orcs are immune"), Test.Combat.Illness(*Foe) == TEXT("poison") && Test.Combat.Illness(*Orc).IsNone());
		UWarUnit* Healer = Test.Hero(FMagicWorld::Master(TEXT("healing")), 2, 600.f, 300.f);
		Test.Cast(*Healer, TEXT("cure"));
		TestTrue(TEXT("Cure ends it"), Test.Combat.Illness(*Foe).IsNone());
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("chaos"), 1));
		UWarUnit* Foe = Test.Stander(TEXT("pikeman"), 2, 500.f);
		UWarUnit* Lord = Test.Unit(TEXT("runelord"), 2, 0.f, 600.f);
		Lord->Stance = EWarStance::StandGround;
		Test.Combat.GiveMana(*Lord, 100.f);
		const float Mana = Test.Combat.Mana(*Lord);
		Test.Cast(*Hero, TEXT("drain-mana"));
		TestTrue(TEXT("Drain Mana, Mastery: 75 at most"), Test.Combat.Mana(*Lord) <= FMath::Max(Mana - 75.f, 0.f) + 1.f);
		Foe->Hits = 1000.f;
		Test.Cast(*Hero, TEXT("chaos-plague"));
		TestTrue(TEXT("Chaos Plague, Mastery: 40 of 100 hits, and ill"), FMath::IsNearlyEqual(Foe->Hits, 400.f, 2.f) && Test.Combat.Illness(*Foe) == TEXT("disease"));
		for (const TCHAR* Spell : {TEXT("morph-combat"), TEXT("morph-damage"), TEXT("morph-health"), TEXT("morph-speed")})
		{
			FMagicWorld Other;
			UWarUnit* Mage = Other.Hero(FMagicWorld::Master(TEXT("chaos")));
			UWarUnit* A = Other.Stander(TEXT("knight"), 2, 500.f);
			UWarUnit* B = Other.Stander(TEXT("knight"), 1, 0.f, 500.f);
			Other.Run(1.5f); // the hero lifts his own
			const FWarFighter Was = Other.Combat.Fighter(*A);
			const float Hits = A->MaxHits, Speed = A->SpeedPoints();
			const int32 OfB = Other.Combat.Fighter(*B).Combat;
			Other.Cast(*Mage, Spell);
			const FString Id(Spell);
			const int32 By = Id == TEXT("morph-combat") ? Other.Combat.Fighter(*A).Combat - Was.Combat : Id == TEXT("morph-damage") ? Other.Combat.Fighter(*A).Damage - Was.Damage : Id == TEXT("morph-health") ? int32(A->MaxHits - Hits) / 10 : int32(A->SpeedPoints() - Speed);
			TestTrue(FString::Printf(TEXT("%s: %d"), Spell, By), By != 0 && FMath::Abs(By) <= (Id == TEXT("morph-damage") ? 5 : 3));
			TestTrue(TEXT("the same for friend and foe"), Id != TEXT("morph-combat") || Other.Combat.Fighter(*B).Combat - OfB == By);
			Other.Run(300.f);
			TestTrue(TEXT("and for good"), Id != TEXT("morph-damage") || Other.Combat.Fighter(*A).Damage - Was.Damage == By);
		}
		UWarBuilding* Tower = Test.Building(TEXT("tower"), 2, -700.f, 0.f);
		const FWarFighter Was = Test.Combat.Fighter(*Tower);
		const float Hits = Tower->MaxHits;
		Test.Cast(*Hero, TEXT("morph-tower"));
		const FWarFighter Now = Test.Combat.Fighter(*Tower);
		TestTrue(TEXT("Morph Tower: one of four"), (Now.Combat != Was.Combat) + (Now.Damage != Was.Damage) + (Now.Speed != Was.Speed) + (Tower->MaxHits != Hits) == 1);
		const int32 Knew = Test.Magic.Known(*Hero).Num();
		Test.Cast(*Hero, TEXT("learn-spell"));
		const bool bTold = Test.Told.ContainsByPredicate([](const FString& Each) { return Each.Contains(TEXT("in this battle")) || Each.Contains(TEXT("for this battle")); });
		TestTrue(TEXT("Learn Spell: one more, or one better"), bTold && Test.Magic.Known(*Hero).Num() >= Knew);
	}
	return true;
}

/** What a spell may not do by the way (review of 2027-01-01). */
WAR_TEST(FWarMagicLimitsTest, "Magic.Limits")
bool FWarMagicLimitsTest::RunTest(const FString&)
{
	for (const TCHAR* Engine : {TEXT("ballista"), TEXT("catapult")})
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("pyromancy")));
		const UWarUnit* Made = Test.Stander(Engine, 1, 300.f);
		Test.Cast(*Hero, TEXT("firebreath"));
		const FWarFighter Now = Test.Combat.Fighter(*Made);
		TestTrue(FString::Printf(TEXT("Firebreath: a %s can strike within its 5 cells"), Engine), Now.Range == 5 && Now.DamageType == EWarDamage::Fire && WarRules::LeastReach(Now) == 0.f);
		Test.Run(61.f);
		TestTrue(FString::Printf(TEXT("afterwards a %s needs its distance again"), Engine), WarRules::LeastReach(Test.Combat.Fighter(*Made)) > 0.f);
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("chaos")));
		UWarBuilding* Tower = Test.Building(TEXT("tower"), 1, -700.f, 0.f);
		const float Hits = Tower->MaxHits;
		for (int32 Try = 0; Try < 60 && Tower->MaxHits == Hits; ++Try) { Test.Cast(*Hero, TEXT("morph-tower")); }
		const float More = Tower->MaxHits - Hits;
		TestTrue(TEXT("Morph Tower changes the hits at some time"), More != 0.f);
		Test.World->GetSubsystem<UWarBuildings>()->SetKnown(*Test.Match->Side(1), {TEXT("masonry")});
		const UWarBuilding* Other = Test.Building(TEXT("tower"), 1, -700.f, 1500.f);
		TestEqual(TEXT("they stay when a research ends"), Tower->MaxHits, Other->MaxHits + More);
	}
	{
		FMagicWorld Test;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("rune")));
		Test.Run(1.1f);
		Test.Match->Side(1)->ArmyLimit = 0;
		Test.Combat.GiveMana(*Hero, 1000.f);
		const float Mana = Test.Combat.Mana(*Hero);
		TArray<FWarButton> Cards = WarHud::Spells(*Test.Match, {Hero});
		Cards.Append(WarHud::Spells(*Test.Match, {Hero}, 1));
		const FWarButton* Card = Cards.FindByPredicate([](const FWarButton& Each) { return Each.Id == TEXT("stonecall"); });
		TestTrue(TEXT("the card of Stonecall says that there is no room"), Card && Card->Why.Contains(TEXT("no room")));
		Test.Cast(*Hero, TEXT("stonecall"), 0.05f);
		TestTrue(TEXT("without room it costs no mana"), Test.Combat.Mana(*Hero) >= Mana && Test.Told.Contains(TEXT("You have no room for new units")));
	}
	return true;
}

/** Blink never puts him where he cannot walk out. */
WAR_TEST(FWarMagicBlinkTest, "Magic.Blink")
bool FWarMagicBlinkTest::RunTest(const FString&)
{
	FMagicWorld Test;
	UNavigationSystemV1* Nav = FNavigationSystem::GetCurrent<UNavigationSystemV1>(Test.World);
	// A court of 8 m without a gate, 2 m from him.
	for (const double Way : {-1.0, 1.0})
	{
		for (const bool bAcross : {false, true})
		{
			const FVector Middle(600.0 + (bAcross ? 0.0 : Way * 400.0), bAcross ? Way * 400.0 : 0.0, 300.0);
			AStaticMeshActor* Made = Test.World->SpawnActor<AStaticMeshActor>(Middle, FRotator::ZeroRotator);
			Made->SetMobility(EComponentMobility::Movable);
			Made->GetStaticMeshComponent()->SetStaticMesh(WarStandIn::Shape(TEXT("Cube")));
			Made->SetActorScale3D(bAcross ? FVector(9.0, 1.0, 6.0) : FVector(1.0, 9.0, 6.0));
		}
	}
	ANavMeshBoundsVolume* Bounds = Test.World->SpawnActor<ANavMeshBoundsVolume>();
	UBoxComponent* Box = NewObject<UBoxComponent>(Bounds); // a volume gets its brush only in the editor
	Box->SetBoxExtent(FVector(4000.f, 4000.f, 1000.f));
	Box->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	Box->RegisterComponent();
	Nav->OnNavigationBoundsUpdated(Bounds);
	FNavLocation Inside;
	if (!TestTrue(TEXT("the nav mesh is there, in the court too"), Test.Until([&]
		{
			FPlatformProcess::Sleep(0.002f);
			return Test.Match->Seconds() > 1.0 && !Nav->IsNavigationBuildInProgress() && Nav->ProjectPointToNavigation(FVector(600.f, 0.f, 0.f), Inside, FVector(50.f, 50.f, 200.f));
		}, 60.f) >= 0.f))
	{
		return false;
	}
	UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("summoning"), 1));
	int32 Shut = 0, Gone = 0;
	for (int32 Try = 0; Try < 40; ++Try)
	{
		Hero->Leave(FVector(0.f, 0.f, 0.f));
		Test.Cast(*Hero, TEXT("blink"));
		const FVector At = Hero->Place();
		Shut += FMath::Abs(At.X - 600.0) < 400.0 && FMath::Abs(At.Y) < 400.0;
		Gone += At.Size2D() > 50.0;
	}
	TestEqual(TEXT("never in the court"), Shut, 0);
	TestTrue(FString::Printf(TEXT("he still goes: %d of 40"), Gone), Gone >= 38);
	return true;
}

/** Spell Research and Arcane Research of the Humans. */
WAR_TEST(FWarMagicResearchTest, "Magic.Research")
bool FWarMagicResearchTest::RunTest(const FString&)
{
	TSet<FName> Seen;
	for (const bool bArcane : {false, true})
	{
		const FName Research = bArcane ? TEXT("arcane-research") : TEXT("spell-research");
		for (int32 Try = 0; Try < 12; ++Try)
		{
			FMagicWorld Test;
			Test.Match->Dice.Initialize(100 + Try);
			Test.Match->Side(1)->Race = TEXT("humans");
			const UWarUnit* Hero = Test.Hero(FWarHero(), 1, 0.f, 0.f, TEXT("human-hero"));
			TestTrue(TEXT("he knows none"), Test.Magic.Known(*Hero).IsEmpty());
			Test.World->GetSubsystem<UWarBuildings>()->SetKnown(*Test.Match->Side(1), {Research});
			Test.Run(1.1f);
			const TArray<const FWarSpell*> Known = Test.Magic.Known(*Hero);
			if (!TestEqual(TEXT("then one"), Known.Num(), 1)) { continue; }
			const int32 Level = Known[0]->Level();
			TestTrue(FString::Printf(TEXT("%s of level %d"), *Known[0]->Name, Level), bArcane ? Level == 3 || Level == 4 : Level == 1 || Level == 2);
			TestEqual(TEXT("with 10 more skill, and no more"), Test.Magic.Skill(*Hero, *Known[0]), Known[0]->Modifier + 10);
			TestTrue(TEXT("and he is told"), Test.Told.Num() == 1 && Test.Told[0] == FString::Printf(TEXT("Your hero has learned %s for this battle"), *Known[0]->Name));
			Seen.Add(Known[0]->Id);
			Test.Run(3.f);
			TestEqual(TEXT("once"), Test.Magic.Known(*Hero).Num(), 1);
		}
	}
	TestTrue(FString::Printf(TEXT("not always the same: %d"), Seen.Num()), Seen.Num() > 6);
	FMagicWorld Test;
	Test.Match->Side(1)->Known = {TEXT("spell-research")};
	Test.Run(1.1f);
	const UWarUnit* Late = Test.Hero(FWarHero(), 1, 0.f, 0.f, TEXT("human-hero"));
	Test.Run(1.1f);
	TestTrue(TEXT("without a hero it is lost"), Test.Magic.Known(*Late).IsEmpty() && Test.Told == TArray<FString>({TEXT("You have no hero who could learn the spell")}));
	return true;
}

/** The heroes of computers: what they know, and that they use it. */
WAR_TEST(FWarMagicComputerTest, "Magic.Computer")
bool FWarMagicComputerTest::RunTest(const FString&)
{
	int32 Young = 0, Old = 0;
	for (int32 Seed = 0; Seed < 40; ++Seed)
	{
		FRandomStream Dice(Seed);
		FWarHero Low = FMagicWorld::Learned(TEXT("runemaster"), 4), High = FMagicWorld::Learned(TEXT("runemaster"), 30);
		WarMagic::Teach(Low, TEXT("dwarves"), Dice);
		WarMagic::Teach(High, TEXT("dwarves"), Dice);
		Young += Low.Magic.Spells.Num();
		Old += High.Magic.Spells.Num();
	}
	TestTrue(FString::Printf(TEXT("at level 30 all of his sphere, at 4 few: %d and %d"), Young, Old), Old == 40 * 8 && Young < 40 * 4);
	FWarHero Warrior = FMagicWorld::Learned(TEXT("fighter"), 6);
	FRandomStream Dice(3);
	WarMagic::Teach(Warrior, TEXT("dwarves"), Dice);
	TestEqual(TEXT("from level 6 on the sphere of his race, with 5"), WarMagic::Skill(Warrior, FMagicWorld::SphereOf(TEXT("rune"))), 5);

	for (const bool bComputer : {true, false})
	{
		FMagicWorld Test;
		Test.Match->Side(1)->bComputer = bComputer;
		UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("healing")));
		UWarUnit* Foe = Test.Stander(TEXT("pikeman"), 2, 5000.f);
		Hero->MaxHits = 1000.f;
		Hero->Hits = 300.f;
		Test.Combat.GiveMana(*Hero, 1000.f);
		Test.Run(6.5f);
		TestEqual(bComputer ? TEXT("the computer heals itself") : TEXT("the player does it by hand"), Hero->Hits > 320.f, bComputer);
		const float Mana = Test.Combat.Mana(*Hero);
		Hero->Hits = 1000.f;
		Test.Run(7.f);
		TestTrue(TEXT("nobody casts for nothing"), Test.Combat.Mana(*Hero) >= Mana);
		if (bComputer) { Foe->GetOwner()->SetActorLocation(FVector(500.f, 0.f, 90.f)); Test.Run(7.f); TestTrue(TEXT("but with an enemy near"), Test.Combat.Mana(*Hero) < Mana); }
	}
	FMagicWorld Test;
	UWarUnit* Hero = Test.Hero(FMagicWorld::Master(TEXT("healing")));
	Hero->Stance = EWarStance::Magic;
	Hero->MaxHits = 1000.f;
	Hero->Hits = 300.f;
	Test.Combat.GiveMana(*Hero, 1000.f);
	Test.Run(6.5f);
	TestTrue(TEXT("the hero of a player does too in the Magic attitude"), Hero->Hits > 320.f);
	return true;
}

#endif
