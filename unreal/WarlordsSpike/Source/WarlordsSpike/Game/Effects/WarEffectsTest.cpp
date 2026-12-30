#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Combat/WarRules.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Effects/WarShafts.h"
#include "Game/Effects/WarSpells.h"
#include "Game/Effects/WarGaze.h"
#include "Game/Effects/WarStones.h"
#include "Game/Tests/WarTestWorld.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCatalog.h"
#include "HAL/IConsoleManager.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	struct FEffectsWorld : FWarTestWorld
	{
		UWarEffects& Effects = *World->GetSubsystem<UWarEffects>();
		/** Somebody far from the others falls by the hand of Killer. */
		void Kill(FName Type, float X, UWarBody* Killer = nullptr) { Unit(Type, 2, X, 0.f)->Hurt(100000.f, Killer); }
		int32 Blood() const { return Effects.Stains(EWarStain::Blood); }
		int32 Scorched() const { return Effects.Stains(EWarStain::Scorch); }
	};

	/** Puts a console number back when the test is over. */
	struct FBloodSet
	{
		IConsoleVariable* Switch = IConsoleManager::Get().FindConsoleVariable(TEXT("warlords.Blood"));
		int32 Was = Switch ? Switch->GetInt() : 0;
		explicit FBloodSet(int32 Level) { if (Switch) { Switch->Set(Level, ECVF_SetByCode); } }
		~FBloodSet() { if (Switch) { Switch->Set(Was, ECVF_SetByCode); } }
	};
}

WAR_TEST(FWarEffectsBloodTest, "Effects.Blood")
bool FWarEffectsBloodTest::RunTest(const FString&)
{
	const FBloodSet Level(1);
	FEffectsWorld Test;
	Test.Kill(TEXT("dwarf-infantry"), 0.f);
	TestEqual(TEXT("a dead soldier leaves blood"), Test.Blood(), 1);
	Test.Run(35.f);
	TestEqual(TEXT("which is still there when the body is gone"), Test.Blood(), 1);
	Test.Kill(TEXT("skeleton"), 1000.f);
	Test.Kill(TEXT("catapult"), 2000.f);
	Test.Kill(TEXT("earth-elemental"), 3000.f);
	TestEqual(TEXT("bones, wood and stone do not bleed"), Test.Blood(), 1);
	Test.Run(60.f);
	TestEqual(TEXT("after a minute and a half the ground is clean"), Test.Blood(), 0);
	return true;
}

WAR_TEST(FWarEffectsNoBloodTest, "Effects.NoBlood")
bool FWarEffectsNoBloodTest::RunTest(const FString&)
{
	const FBloodSet Level(0);
	FEffectsWorld Test;
	Test.Kill(TEXT("dwarf-infantry"), 0.f);
	TestEqual(TEXT("a player who wants no blood sees none"), Test.Blood(), 0);
	return true;
}

WAR_TEST(FWarEffectsFireTest, "Effects.Fire")
bool FWarEffectsFireTest::RunTest(const FString&)
{
	const FBloodSet Level(1);
	FEffectsWorld Test;
	FWarMissileKind Fire;
	Fire.Id = TEXT("fire");
	Fire.Speed = 1300.f;
	FWarShot Ball;
	Ball.Kind = &Fire;
	Ball.From = FVector(0.f, 5000.f, 150.f);
	Ball.To = FVector(650.f, 5000.f, 0.f);
	Test.World->GetSubsystem<UWarMissiles>()->Launch(Ball);
	Test.Run(0.3f);
	TestEqual(TEXT("nothing is burnt while the ball flies"), Test.Scorched(), 0);
	Test.Run(0.5f);
	TestEqual(TEXT("where it comes down the ground is black"), Test.Scorched(), 1);
	UWarUnit* Burner = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 9000.f);
	FWarUnitType Sheet = *FWarCatalog::Get().Unit(TEXT("dwarf-infantry"));
	const EWarDamage Was = Sheet.DamageType;
	const_cast<FWarUnitType*>(FWarCatalog::Get().Unit(TEXT("dwarf-infantry")))->DamageType = EWarDamage::Fire;
	Test.Kill(TEXT("dwarf-infantry"), 0.f, Burner);
	const_cast<FWarUnitType*>(FWarCatalog::Get().Unit(TEXT("dwarf-infantry")))->DamageType = Was;
	TestEqual(TEXT("who dies by fire does not bleed"), Test.Blood(), 0);
	TestEqual(TEXT("he leaves ashes"), Test.Scorched(), 2);
	UWarUnit* Alight = Test.Unit(TEXT("dwarf-infantry"), 2, 2000.f, 0.f);
	Test.Effects.Burn(*Alight, 5.f);
	Alight->Hurt(100000.f, nullptr);
	TestEqual(TEXT("nor does who is alight when he falls"), Test.Blood(), 0);
	return true;
}

WAR_TEST(FWarEffectsMagicTest, "Effects.Magic")
bool FWarEffectsMagicTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	TestTrue(TEXT("each mage has his colour"), Test.Effects.MagicOf(TEXT("white-mage")) == EWarMagic::White && Test.Effects.MagicOf(TEXT("black-mage")) == EWarMagic::Black
		&& Test.Effects.MagicOf(TEXT("archmage")) == EWarMagic::Blue);
	const FWarSheet* Mage = FWarCatalog::Get().Unit(TEXT("white-mage"));
	FWarShot Shot;
	Shot.Kind = FWarArms::Of(*Mage).Missile;
	TestTrue(TEXT("he throws magic"), Shot.Kind && Shot.Kind->Id == TEXT("magic"));
	Shot.By.Sheet = Mage;
	Shot.From = FVector(0.f, 5000.f, 150.f);
	Shot.To = Shot.From + FVector(Shot.Kind->Speed * 0.5f, 0.f, -60.f);
	Shot.bHarmless = true;
	Test.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	Test.Run(0.3f);
	TestEqual(TEXT("no flash while it flies"), Test.Effects.Lights(), 0);
	Test.Run(0.35f);
	TestEqual(TEXT("one where it strikes"), Test.Effects.Lights(), 1);
	TestEqual(TEXT("it burns no ground"), Test.Scorched(), 0);
	return true;
}

WAR_TEST(FWarEffectsBreathTest, "Effects.Breath")
bool FWarEffectsBreathTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	UWarUnit* Dragon = Test.Unit(TEXT("dragon"), 1, 0.f, 5000.f);
	UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	FWarMissileKind Fire;
	Fire.Id = TEXT("breath");
	Fire.Speed = 2600.f;
	FWarShot Shot;
	Shot.Kind = &Fire;
	Shot.Shooter = Dragon;
	Shot.By.Speed = Dragon->SpeedPoints();
	Shot.From = FVector(130.f, 5000.f, 240.f);
	Shot.To = FVector(910.f, 5000.f, 60.f);
	Shot.bHarmless = true;
	Missiles.Launch(Shot);
	Test.Run(0.1f);
	TestEqual(TEXT("the fire pours out of its mouth"), Test.Effects.Jets(), 1);
	TestEqual(TEXT("the ground burns only when it gets there"), Test.Scorched(), 0);
	Test.Run(0.3f);
	TestEqual(TEXT("it still pours when the first of it has arrived"), Test.Effects.Jets(), 1);
	TestTrue(TEXT("where the ground is black"), Test.Scorched() > 0);
	Test.Run(0.5f);
	TestEqual(TEXT("then it takes breath"), Test.Effects.Jets(), 0);
	// It may not go on when the mouth is shut (frames 18 to 37 of 44), nor look wider than what it burns.
	TestTrue(TEXT("the jet stops before the mouth shuts"), Test.Effects.PourSeconds() <= WarRules::ClipSeconds(Dragon->SpeedPoints()) * 19.f / 43.f + 0.005f);
	TestTrue(TEXT("the burst stays within what it burns"), Test.Effects.BurstWidth() <= 2.f * FWarCatalog::Get().Number(TEXT("splash-damage"), TEXT("radius")) * War::Cell);
	Missiles.Launch(Shot);
	Test.Run(0.1f);
	Dragon->Hurt(100000.f, nullptr);
	Test.Run(0.1f);
	TestEqual(TEXT("a dead one breathes no fire"), Test.Effects.Jets(), 0);
	return true;
}

WAR_TEST(FWarEffectsManyTest, "Effects.Many")
bool FWarEffectsManyTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	for (int32 Index = 0; Index < 1000; ++Index)
	{
		Test.Effects.Stain(EWarStain::Blood, FVector(Index * 10.f, 0.f, 0.f), 60.f);
	}
	TestEqual(TEXT("a long battle keeps the newest 400 stains"), Test.Blood(), 400);
	return true;
}

WAR_TEST(FWarEffectsTrailTest, "Effects.Trail")
bool FWarEffectsTrailTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	FWarMissileKind Arrow, Stone;
	Arrow.Id = TEXT("arrow");
	Stone.Id = TEXT("stone");
	Arrow.Speed = Stone.Speed = 1000.f;
	const auto Shoot = [&](const FWarMissileKind& Kind, float Y, float Wait)
	{
		FWarShot Shot;
		Shot.Kind = &Kind;
		Shot.From = FVector(0.f, Y, 100.f);
		Shot.To = FVector(1000.f, Y, 50.f);
		Shot.bHarmless = true;
		Shot.Wait = Wait;
		Test.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	};
	Shoot(Arrow, 5000.f, 0.f);
	Shoot(Arrow, 5200.f, 0.5f);
	Shoot(Stone, 5400.f, 0.f);
	Test.Run(0.3f);
	TestEqual(TEXT("only the arrow that has left draws a line"), Test.Effects.Trails(), 1);
	Test.Run(0.4f);
	TestEqual(TEXT("one line for each arrow, however long it flies"), Test.Effects.Trails(), 2);
	Test.Run(1.5f);
	TestEqual(TEXT("gone soon after the arrow"), Test.Effects.Trails(), 0);
	return true;
}

WAR_TEST(FWarEffectsShaftsTest, "Effects.Shafts")
bool FWarEffectsShaftsTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	const UWarShafts& Shafts = *Test.World->GetSubsystem<UWarShafts>();
	FWarMissileKind Arrow, Bolt, Stone;
	Arrow.Id = TEXT("arrow");
	Bolt.Id = TEXT("bolt");
	Stone.Id = TEXT("stone");
	Arrow.Speed = Bolt.Speed = Stone.Speed = 4000.f;
	const auto Shoot = [&](const FWarMissileKind& Kind, float Y, float Z = 0.f)
	{
		FWarShot Shot;
		Shot.Kind = &Kind;
		Shot.Side = 1;
		Shot.By = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("dwarf-crossbow")));
		Shot.From = FVector(0.f, Y, 150.f);
		Shot.To = FVector(1000.f, Y, Z);
		Test.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	};
	Shoot(Arrow, 5000.f);
	Shoot(Stone, 5400.f);
	Test.Run(0.1f);
	TestEqual(TEXT("nothing sticks while it flies"), Shafts.Stuck(), 0);
	Test.Run(0.4f);
	TestEqual(TEXT("an arrow that misses stays in the ground, a stone does not"), Shafts.Stuck(), 1);
	Shoot(Bolt, 5200.f, 80.f);
	Test.Run(0.5f);
	TestEqual(TEXT("one that ends over the ground goes on into it"), Shafts.Stuck(), 2);
	Test.Unit(TEXT("dwarf-infantry"), 2, 1000.f, 6000.f);
	Shoot(Arrow, 6000.f, 80.f);
	Test.Run(0.5f);
	TestEqual(TEXT("who is struck carries it away"), Shafts.Stuck(), 2);
	UWarBuilding* House = Test.World->GetSubsystem<UWarBuildings>()->SpawnBuilding(TEXT("armory"), 2, FVector(1000.f, -5000.f, 0.f), 0, true);
	Shoot(Arrow, -5000.f, 150.f);
	Test.Run(0.5f);
	TestEqual(TEXT("in a wall it can be seen"), Shafts.Stuck(), 3);
	House->Hurt(100000.f, nullptr);
	TestEqual(TEXT("until the wall falls"), Shafts.Stuck(), 2);
	FWarShot Ballista, Bow;
	Ballista.Kind = &Bolt;
	Bow.Kind = &Arrow;
	TestTrue(TEXT("the bolt of a machine is longer than an arrow"), Shafts.LengthOf(Ballista) > Shafts.LengthOf(Bow));
	Test.Run(30.f);
	TestEqual(TEXT("in the end the ground is clean"), Shafts.Stuck(), 0);
	for (int32 Index = 0; Index < 700; ++Index) { Shoot(Arrow, 8000.f + Index * 10.f); }
	Test.Run(0.5f);
	TestTrue(TEXT("a long battle keeps only the newest"), Shafts.Stuck() > 100 && Shafts.Stuck() <= 400);
	return true;
}

WAR_TEST(FWarEffectsStonesTest, "Effects.Stones")
bool FWarEffectsStonesTest::RunTest(const FString&)
{
	const FBloodSet Level(1);
	FEffectsWorld Test;
	const UWarStones& Stones = *Test.World->GetSubsystem<UWarStones>();
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	const FWarMissileKind* Rune = FWarArms::Of(*FWarCatalog::Get().Unit(TEXT("runelord"))).Missile;
	const FWarMissileKind* Fire = FWarArms::Of(*FWarCatalog::Get().Unit(TEXT("red-mage"))).Missile;
	TestTrue(TEXT("the RuneLord throws stones, a Red Mage fire"), Rune && UWarStones::IsStone(Rune->Id) && Fire && !UWarStones::IsStone(Fire->Id));
	TestTrue(TEXT("which the rules fly alike"), Rune && Fire && Rune->Speed == Fire->Speed && Rune->Arc == Fire->Arc && Rune->bBursts == Fire->bBursts && Rune->bPierces == Fire->bPierces);
	UWarUnit* Lord = Test.Unit(TEXT("runelord"), 1, 0.f, 0.f);
	UWarUnit* Foe = Test.Unit(TEXT("dwarf-infantry"), 2, 1200.f, 0.f);
	Foe->Hits = Foe->MaxHits = 100000.f;
	Lord->Stance = Foe->Stance = EWarStance::StandGround;
	const float Before = Foe->Hits;
	Test.Until([&] { return Stones.Raised() > 0; }, 5.f);
	TestEqual(TEXT("a rock rises while he winds up"), Stones.Raised(), 1);
	TestTrue(TEXT("and nothing flies yet"), Missiles.InTheAir().IsEmpty());
	Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 5.f);
	TestEqual(TEXT("that is the one he throws"), Stones.Raised(), 0);
	TestTrue(TEXT("it is seen on its way"), Stones.Seen() > 0);
	TestEqual(TEXT("it hurts only where it strikes"), Foe->Hits, Before);
	Test.Until([&] { return Missiles.InTheAir().IsEmpty(); }, 5.f);
	Test.Until([&] { return Stones.Raised() > 0; }, 5.f);
	Test.Kill(TEXT("dwarf-infantry"), 9000.f, Lord);
	TestTrue(TEXT("a rock sets nobody alight"), Test.Blood() == 1 && Test.Scorched() == 0);
	Lord->Hurt(100000.f, nullptr);
	Test.Run(2.f);
	TestEqual(TEXT("when he falls, so does his rock"), Stones.Raised(), 0);
	Test.Run(8.f);
	TestEqual(TEXT("in the end no splinter is left"), Stones.Seen(), 0);
	return true;
}

WAR_TEST(FWarEffectsGazeTest, "Effects.Gaze")
bool FWarEffectsGazeTest::RunTest(const FString&)
{
	const FBloodSet Level(1);
	FEffectsWorld Test;
	const UWarGaze& Gaze = *Test.World->GetSubsystem<UWarGaze>();
	const UWarStones& Stones = *Test.World->GetSubsystem<UWarStones>();
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	TestTrue(TEXT("the look of the Titan of the Orcs and of the Basilisk is a gaze, that of a mage is not"),
		Test.Effects.GazerOf(TEXT("titan-orc")) && Test.Effects.GazerOf(TEXT("basilisk")) && !Test.Effects.GazerOf(TEXT("white-mage")));
	const FWarMissileKind* His = FWarArms::Of(*FWarCatalog::Get().Unit(TEXT("titan-orc"))).Missile;
	TestTrue(TEXT("for the rules it is magic as before"), His && His->Id == TEXT("magic"));
	UWarUnit* Titan = Test.Unit(TEXT("titan-orc"), 1, 0.f, 0.f);
	UWarUnit* Foe = Test.Unit(TEXT("earth-elemental"), 2, 1000.f, 0.f); // who knows no fear
	Foe->Hits = Foe->MaxHits = 100000.f;
	Titan->Stance = Foe->Stance = EWarStance::StandGround;
	const float Before = Foe->Hits;
	Test.Until([&] { return Gaze.Flaring() > 0; }, 8.f);
	TestEqual(TEXT("its eyes flare while it winds up"), Gaze.Flaring(), 1);
	TestTrue(TEXT("and nothing flies yet"), Missiles.InTheAir().IsEmpty() && Gaze.Streaks() == 0);
	Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 8.f);
	Test.Run(0.1f);
	TestEqual(TEXT("then there is one streak"), Gaze.Streaks(), 1);
	TestEqual(TEXT("it hurts only where it strikes"), Foe->Hits, Before);
	TestEqual(TEXT("and breaks no stone before"), Stones.Seen(), 0);
	Test.Until([&] { return Missiles.InTheAir().IsEmpty(); }, 5.f);
	Test.Run(0.05f);
	TestTrue(TEXT("there chips fly"), Stones.Seen() > 0 && Stones.Seen() < 20);
	Test.Run(0.4f);
	TestEqual(TEXT("and the streak goes out"), Gaze.Streaks(), 0);
	UWarUnit* Victim = Test.Unit(TEXT("dwarf-infantry"), 2, 9000.f, 0.f);
	const TWeakObjectPtr<AActor> Figure = Victim->GetOwner();
	Victim->Hurt(100000.f, Titan);
	TestTrue(TEXT("who it kills is stone and no body"), Figure.IsValid() && Figure->IsHidden() && Stones.Seen() >= 16);
	TestEqual(TEXT("and does not bleed"), Test.Blood(), 0);
	UWarUnit* Friend = Test.Unit(TEXT("dwarf-infantry"), 1, 12000.f, 0.f);
	const TWeakObjectPtr<AActor> Own = Friend->GetOwner();
	Friend->Hurt(100000.f, Titan);
	TestTrue(TEXT("one of his own stays flesh, as for the rule"), Own.IsValid() && !Own->IsHidden() && Test.Blood() == 1);
	Titan->Hurt(1000000.f, nullptr);
	Test.Run(14.f);
	TestTrue(TEXT("in the end nothing is left of it"), Stones.Seen() == 0 && Gaze.Flaring() == 0);
	return true;
}

WAR_TEST(FWarEffectsSpellsTest, "Effects.Spells")
bool FWarEffectsSpellsTest::RunTest(const FString&)
{
	const FBloodSet Level(1);
	FEffectsWorld Test;
	const UWarSpells& Spells = *Test.World->GetSubsystem<UWarSpells>();
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	const auto Say = [&](UWarUnit& Who, FName Spell)
	{
		Combat.GiveMana(Who, 100.f);
		FWarOrder Cast;
		Cast.Kind = EWarOrder::Cast;
		Cast.What = Spell;
		Test.Match->Order(Who.GetSide(), {&Who}, Cast, false);
		Test.Run(0.15f);
	};
	const auto Still = [&](FName Type, int32 Side, float X)
	{
		UWarUnit* Made = Test.Unit(Type, Side, X, 0.f);
		Made->Hits = Made->MaxHits = 100000.f;
		Made->Stance = EWarStance::StandGround;
		return Made;
	};
	UWarUnit* White = Still(TEXT("white-mage"), 1, 0.f);
	UWarUnit* Friend = Still(TEXT("pikeman"), 1, 900.f);
	Friend->Hits -= 500.f;
	Say(*White, TEXT("heal-group"));
	TestEqual(TEXT("light flies to the wounded"), Spells.Strands(), 1);
	Test.Run(1.f);
	TestTrue(TEXT("and lies round him when it is there"), Spells.Strands() == 0 && Test.Effects.Stains(EWarStain::GoldLight) == 1);

	UWarUnit* Red = Still(TEXT("red-mage"), 1, 200.f);
	Say(*Red, TEXT("resist-fire"));
	TestEqual(TEXT("embers to each of three friends"), Spells.Strands(), 3);
	Test.Run(1.f);
	TestEqual(TEXT("and they stay"), Spells.Warded(), 3);
	Test.Run(121.f);
	TestEqual(TEXT("as long as it works"), Spells.Warded(), 0);

	UWarUnit* Foe = Still(TEXT("dwarf-infantry"), 2, 1100.f);
	Say(*Red, TEXT("ring-of-fire"));
	TestTrue(TEXT("a ring rolls out over the ground"), Spells.Rings() == 1 && Test.Scorched() == 1);
	Test.Run(1.5f);
	TestEqual(TEXT("to its end"), Spells.Rings(), 0);

	UWarUnit* Black = Still(TEXT("black-mage"), 1, 400.f);
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	Test.Until([&] { return Missiles.InTheAir().IsEmpty(); }, 5.f);
	Say(*Black, TEXT("hand-of-ice"));
	TestEqual(TEXT("a shard forms for each enemy"), Spells.Held(), 1);
	Test.Run(0.5f);
	TestEqual(TEXT("and that one flies"), Spells.Held(), 0);
	Test.Run(1.f);
	TestTrue(TEXT("it bursts into splinters"), Spells.Seen() > 3);
	Test.Run(4.f);
	TestEqual(TEXT("which melt"), Spells.Seen(), 0);
	Say(*Black, TEXT("hand-of-ice"));
	Black->Hurt(1000000.f, nullptr);
	Test.Run(4.f);
	TestTrue(TEXT("when he falls, so do his shards"), Spells.Held() == 0 && Spells.Seen() == 0 && Foe->IsAlive());

	UWarUnit* Dark = Still(TEXT("black-mage"), 1, 400.f);
	UWarUnit* Lord = Still(TEXT("runelord"), 2, 1500.f);
	Combat.GiveMana(*Lord, 80.f);
	Say(*Dark, TEXT("drain-mana"));
	TestEqual(TEXT("a shadow flies to him who has mana"), Spells.Strands(), 1);
	Test.Run(0.5f);
	TestTrue(TEXT("his light comes back out of him"), Spells.Strands() >= 2);
	Test.Run(3.f);
	TestEqual(TEXT("and is gone"), Spells.Strands(), 0);
	return true;
}

WAR_TEST(FWarEffectsShamanTest, "Effects.Shaman")
bool FWarEffectsShamanTest::RunTest(const FString&)
{
	const FBloodSet Level(1);
	FEffectsWorld Test;
	const UWarSpells& Spells = *Test.World->GetSubsystem<UWarSpells>();
	const UWarMissiles& Missiles = *Test.World->GetSubsystem<UWarMissiles>();
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	const auto Say = [&](UWarUnit& Who, FName Spell)
	{
		Combat.GiveMana(Who, 100.f);
		FWarOrder Cast;
		Cast.Kind = EWarOrder::Cast;
		Cast.What = Spell;
		Test.Match->Order(Who.GetSide(), {&Who}, Cast, false);
		Test.Run(0.15f);
	};
	const auto Still = [&](FName Type, int32 Side, float X, float Y = 0.f)
	{
		UWarUnit* Made = Test.Unit(Type, Side, X, Y);
		Made->Hits = Made->MaxHits = 100000.f;
		Made->Stance = EWarStance::StandGround;
		return Made;
	};
	UWarUnit* Shaman = Still(TEXT("goblin-shaman"), 1, 0.f);
	UWarUnit* Orc = Still(TEXT("orc"), 1, 0.f, 500.f);
	Say(*Shaman, TEXT("berserker"));
	TestEqual(TEXT("embers fly to him and to his friend"), Spells.Strands(), 2);
	Test.Run(1.f);
	TestTrue(TEXT("and the rage stays on them"), Spells.Strands() == 0 && Spells.Raging() == 2 && Combat.Berserk(*Orc) && Spells.Warded() == 0);
	Say(*Shaman, TEXT("berserker"));
	Test.Run(1.f);
	TestEqual(TEXT("once, however often it is cast"), Spells.Raging(), 2);
	Orc->Hurt(1000000.f, nullptr);
	Test.Run(0.2f);
	TestEqual(TEXT("not on the dead"), Spells.Raging(), 1);
	Test.Run(181.f);
	TestEqual(TEXT("and not after it is over"), Spells.Raging(), 0);

	Say(*Shaman, TEXT("light-darkness"));
	TestEqual(TEXT("a light of the sky stands over him"), Test.Effects.Stains(EWarStain::GoldLight), 1);
	Test.Run(3.f);
	TestEqual(TEXT("for a moment"), Test.Effects.Stains(EWarStain::GoldLight), 0);

	UWarUnit* Calm = Still(TEXT("goblin-shaman"), 1, 20000.f); // the first ran about in his rage
	Still(TEXT("dwarf-infantry"), 2, 20900.f);
	Still(TEXT("dwarf-infantry"), 2, 19100.f);
	const int32 Marks = Test.Scorched();
	Say(*Calm, TEXT("lightning"));
	TestEqual(TEXT("a bolt from the sky for each enemy, and its mark"), Test.Scorched(), Marks + 2);
	TestEqual(TEXT("nothing flies from him to them"), Spells.Strands(), 0);

	Test.Until([&] { return !Missiles.InTheAir().IsEmpty(); }, 10.f);
	if (TestFalse(TEXT("he throws magic"), Missiles.InTheAir().IsEmpty()))
	{
		const FWarShot& Shot = Missiles.InTheAir()[0];
		const FVector Way = (Shot.To - Shot.From).GetSafeNormal2D(), First = Test.Effects.SeenAt(Shot, 0.f) - Shot.From;
		TestTrue(TEXT("which is seen to leave the head of his staff"), (First | Way) > 90.f && FMath::Abs(First.Z) < 80.f);
		TestTrue(TEXT("and to strike where it does"), Test.Effects.SeenAt(Shot, Shot.Seconds).Equals(Shot.At(Shot.Seconds), 1.f));
		FWarShot Close = Shot;
		Close.To = Close.From + Way * 60.f;
		TestTrue(TEXT("never beyond one who stands close"), ((Test.Effects.SeenAt(Close, 0.f) - Close.From) | Way) <= 60.f);
	}
	return true;
}

WAR_TEST(FWarEffectsLevelTest, "Effects.Level")
bool FWarEffectsLevelTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	const UWarExperience& Lessons = *Test.World->GetSubsystem<UWarExperience>();
	UWarUnit* Pupil = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	const auto Lights = [&] { return Test.Effects.Stains(EWarStain::GoldLight); };
	Lessons.Give(*Pupil, UWarExperience::Next(*Pupil) - 1);
	TestEqual(TEXT("points alone give no light"), Lights(), 0);
	Lessons.Give(*Pupil, 1);
	TestEqual(TEXT("a level does"), Lights(), 1);
	Test.Run(4.f);
	TestEqual(TEXT("for a moment"), Lights(), 0);
	const int32 Before = Pupil->Level;
	Lessons.Give(*Pupil, 100);
	TestTrue(TEXT("two levels at once are one light"), Pupil->Level > Before + 1 && Lights() == 1);
	return true;
}

WAR_TEST(FWarEffectsTitanTest, "Effects.Titan")
bool FWarEffectsTitanTest::RunTest(const FString&)
{
	const FBloodSet Level(1);
	FEffectsWorld Test;
	Test.Kill(TEXT("titan-dwarf"), 0.f);
	TestEqual(TEXT("lightning leaves no blood"), Test.Blood(), 0);
	TestEqual(TEXT("the orb grows round him"), Test.Effects.Orbs(), 1);
	Test.Run(1.f);
	TestEqual(TEXT("nothing is burnt before it bursts"), Test.Scorched(), 0);
	Test.Run(0.3f);
	TestEqual(TEXT("then the orb is gone"), Test.Effects.Orbs(), 0);
	TestEqual(TEXT("and has left its mark and its ring"), Test.Scorched() + Test.Effects.Rings(), 2);
	int32 Most = 0;
	for (int32 Step = 0; Step < 80; ++Step)
	{
		Test.Run(0.05f);
		Most = FMath::Max(Most, Test.Effects.Rings());
	}
	TestTrue(TEXT("rings open where the balls come down"), Most >= 3);
	TestEqual(TEXT("a mark for each of the ten and one for him"), Test.Scorched(), 11);
	TestEqual(TEXT("no ring stays"), Test.Effects.Rings(), 0);
	return true;
}

WAR_TEST(FWarEffectsTitanFogTest, "Effects.TitanInFog")
bool FWarEffectsTitanFogTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	UWarSight& Sight = *Test.World->GetSubsystem<UWarSight>();
	UWarUnit* Titan = Test.Unit(TEXT("titan-dwarf"), 1, 0.f, 0.f);
	Sight.Begin(EWarFog::Hidden, 12000.f);
	Sight.LookAs(1);
	Test.Run(0.5f);
	Titan->Hurt(100000.f, nullptr); // nobody else of his side is there to see it
	Test.Run(0.8f);
	TestFalse(TEXT("the fog comes back over his place"), Sight.Sees(1, FVector::ZeroVector));
	Test.Run(4.2f);
	TestEqual(TEXT("still his player sees all of his end: a mark for each ball and one for him"), Test.Scorched(), 11);
	UWarUnit* Other = Test.Unit(TEXT("titan-dwarf"), 2, 8000.f, 0.f);
	Other->Hurt(100000.f, nullptr);
	Test.Run(5.f);
	TestEqual(TEXT("and nothing of one that dies unseen"), Test.Scorched(), 11);
	return true;
}

WAR_TEST(FWarEffectsLightningTest, "Effects.Lightning")
bool FWarEffectsLightningTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	static FWarMissileKind Lightning;
	Lightning.Id = TEXT("lightning");
	Lightning.Speed = 2600.f;
	FWarShot Shot;
	Shot.Kind = &Lightning;
	Shot.From = FVector(0.f, 0.f, 210.f);
	Shot.To = FVector(1300.f, 0.f, 90.f);
	Shot.bHarmless = true;
	Test.World->GetSubsystem<UWarMissiles>()->Launch(Shot);
	Test.Run(0.3f);
	TestEqual(TEXT("nothing is burnt on its way"), Test.Scorched(), 0);
	Test.Run(0.4f);
	TestEqual(TEXT("the ground is burnt where it strikes"), Test.Scorched(), 1);
	const auto EndsOver = [&](FName Type, bool bKills = false) // the ground, in parts of the height of whom it strikes
	{
		UWarUnit* Struck = Test.Unit(Type, 2, 5000.f, 5000.f);
		Shot.Struck = {Struck};
		const float Ground = UWarCombat::GroundOf(*Struck), High = UWarCombat::TopOf(*Struck) - Ground;
		if (bKills)
		{
			Struck->Hurt(100000.f, nullptr);
		}
		return (UWarEffects::BeamEnd(Shot, FVector(5000.f, 5000.f, Ground + High / 2.f)).Z - Ground) / High;
	};
	TestTrue(TEXT("one on foot is struck in the middle"), FMath::IsNearlyEqual(EndsOver(TEXT("dwarf-infantry")), 0.5f, 0.02f));
	TestTrue(TEXT("a flier in its body and not under its feet"), EndsOver(TEXT("griffon")) > 0.6f);
	TestTrue(TEXT("also by the blow that kills it"), EndsOver(TEXT("griffon"), true) > 0.6f);
	// Its end stays in the body for as long as it is seen, wherever the flier goes, and when it falls.
	UWarUnit* Goes = Test.Unit(TEXT("griffon"), 2, 8000.f, 0.f);
	Test.Effects.Beam(FVector(7000.f, 0.f, 520.f), UWarEffects::Chest(*Goes), Goes);
	for (int32 Step = 0; Step < 4; ++Step)
	{
		Goes->GetOwner()->SetActorLocation(Goes->GetOwner()->GetActorLocation() + FVector(0.f, 60.f, Step % 2 ? 50.f : -30.f));
		if (Step == 2)
		{
			Goes->Hurt(100000.f, nullptr);
		}
		Test.Run(0.1f);
		const TArray<FVector> Held = Test.Effects.Held();
		TestTrue(FString::Printf(TEXT("the beam holds the flier, step %d"), Step), Held.Num() == 1 && FVector::Dist(Held[0], UWarEffects::Chest(*Goes)) < 40.f);
	}
	Test.Run(0.4f);
	TestEqual(TEXT("and lets go when it goes out"), Test.Effects.Held().Num(), 0);
	// One that misses goes on past the flier into the ground.
	Shot.Struck.Reset();
	Shot.Meant = Test.Unit(TEXT("griffon"), 2, 1000.f, 0.f);
	Shot.From = FVector(0.f, 0.f, 520.f);
	const float Ground = UWarCombat::GroundOf(*Shot.Meant);
	const FVector Missed = UWarEffects::BeamEnd(Shot, FVector(900.f, 0.f, Ground + 180.f));
	TestTrue(FString(TEXT("no flash in the empty air: ")) + Missed.ToString(), Missed.X > 1000.f && FMath::Abs(Missed.Z - Ground) < 30.f);
	return true;
}

WAR_TEST(FWarEffectsColourTest, "Effects.BloodColour")
bool FWarEffectsColourTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	const auto Of = [&](FName Type) { return Test.Effects.BloodOf(*Test.Unit(Type, 2, 0.f, 5000.f)); };
	TestTrue(TEXT("a Dwarf bleeds red"), Of(TEXT("dwarf-infantry")) == EWarBlood::Red);
	TestTrue(TEXT("a Quasit black, as all Daemons"), Of(TEXT("quasit")) == EWarBlood::Black);
	TestTrue(TEXT("so does the Daemon itself, whose race is Common"), Of(TEXT("daemon")) == EWarBlood::Black);
	TestTrue(TEXT("a Spider green"), Of(TEXT("spider")) == EWarBlood::Green);
	return true;
}

WAR_TEST(FWarEffectsBodiesTest, "Effects.Bodies")
bool FWarEffectsBodiesTest::RunTest(const FString&)
{
	FEffectsWorld Test;
	const TWeakObjectPtr<UWarUnit> First(Test.Unit(TEXT("dwarf-infantry"), 2, 0.f, 0.f));
	First->Hurt(100000.f, nullptr);
	Test.Run(25.f);
	TestTrue(TEXT("the dead lie on the field"), First.IsValid());
	TestFalse(TEXT("but the rules have long forgotten them"), Test.Match->Bodies().Contains(First.Get()));
	Test.Run(8.f);
	TestFalse(TEXT("for half a minute"), First.IsValid());
	TArray<TWeakObjectPtr<UWarUnit>> Fallen;
	for (int32 Index = 0; Index < 205; ++Index)
	{
		Fallen.Add(Test.Unit(TEXT("dwarf-infantry"), 2, Index * 60.f, 0.f));
		Fallen.Last()->Hurt(100000.f, nullptr);
	}
	Test.Run(1.f);
	TestFalse(TEXT("in a great battle the oldest make room"), Fallen[4].IsValid());
	TestTrue(TEXT("for the last 200"), Fallen[5].IsValid() && Fallen.Last().IsValid());
	return true;
}

#endif
