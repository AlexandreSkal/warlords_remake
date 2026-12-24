#include "Game/Combat/WarMissiles.h"
#include "Game/Combat/WarRules.h"
#include "Game/Effects/WarEffects.h"
#include "Game/Tests/WarTestWorld.h"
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
	Test.Run(15.f);
	TestEqual(TEXT("which is still there when the body is gone"), Test.Blood(), 1);
	Test.Kill(TEXT("skeleton"), 1000.f);
	Test.Kill(TEXT("catapult"), 2000.f);
	Test.Kill(TEXT("earth-elemental"), 3000.f);
	TestEqual(TEXT("bones, wood and stone do not bleed"), Test.Blood(), 1);
	Test.Run(80.f);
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

#endif
