#include "Game/Sound/WarClash.h"

#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Sound/WarVolume.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarCameraPawn.h"
#include "Game/WarPlayerController.h"
#include "HAL/FileManager.h"
#include "Misc/ScopeExit.h"

#if WITH_DEV_AUTOMATION_TESTS

namespace
{
	/** A player who looks at the middle; what is heard is written down. */
	struct FClashWorld : FWarHudWorld
	{
		AWarPlayerController* Player;
		AWarCameraPawn* Eye;
		UWarClash& Clash;
		TArray<TPair<FName, float>> Heard;

		FClashWorld() : Clash(*World->GetSubsystem<UWarClash>())
		{
			Player = World->SpawnActor<AWarPlayerController>();
			Eye = World->SpawnActor<AWarCameraPawn>();
			Player->Possess(Eye);
			Clash.Listen(*Player);
			Clash.OnHeard.AddLambda([this](FName Sound, float Loud) { Heard.Emplace(Sound, Loud); });
		}

		void Attack(UWarUnit* By, UWarBody* Target)
		{
			FWarOrder Order;
			Order.Kind = EWarOrder::Attack;
			Order.Target = Target;
			Match->Order(1, {By}, Order, false);
		}

		TSet<FName> Names() const
		{
			TSet<FName> All;
			for (const auto& Each : Heard) { All.Add(Each.Key); }
			return All;
		}
	};
}

WAR_TEST(FWarClashWhoseTest, "Sound.Attack.Whose")
bool FWarClashWhoseTest::RunTest(const FString&)
{
	FClashWorld Test;
	const auto Is = [&](const TCHAR* By, const UWarBody* On, const TCHAR* Sound)
	{
		TestEqual(FString::Printf(TEXT("%s on %s"), By, On ? *On->Type.ToString() : TEXT("nobody")), Test.Clash.StrikeOf(*Test.Unit(By, 1, 0.f, 0.f), On), FName(Sound));
	};
	const UWarUnit* Armoured = Test.Unit(TEXT("dwarf-infantry"), 2, 3000.f, 0.f);
	const UWarUnit* Bare = Test.Unit(TEXT("dwarven-smith"), 2, 3000.f, 500.f);
	const UWarBuilding* House = Test.Building(TEXT("armory"), 2, -3000.f, 0.f);
	const UWarBuilding* Stones = Test.Building(TEXT("wall"), 2, -3000.f, 2000.f);
	const UWarBuilding* Logs = Test.Building(TEXT("rampart"), 2, -3000.f, 3000.f);
	Is(TEXT("dwarf-infantry"), Armoured, TEXT("Attack01"));
	Is(TEXT("dwarf-infantry"), Bare, TEXT("Attack00"));
	Is(TEXT("dwarf-infantry"), House, TEXT("Attack03"));
	Is(TEXT("dwarf-infantry"), Stones, TEXT("Attack03"));
	Is(TEXT("dwarf-infantry"), Logs, TEXT("Attack05"));
	Is(TEXT("battering-ram"), House, TEXT("Attack23"));
	Is(TEXT("dwarf-crossbow"), Armoured, TEXT("Attack70"));
	Is(TEXT("dragon"), nullptr, TEXT("Attack30"));
	Is(TEXT("griffon"), Bare, TEXT("Attack80"));
	TestEqual(TEXT("a tower shoots with bows"), Test.Clash.StrikeOf(*Test.Building(TEXT("tower"), 1, 0.f, 3000.f), Bare), FName(TEXT("Attack70")));
	TestTrue(TEXT("an arrow in a unit and in a wall"), Test.Clash.ImpactOf(TEXT("arrow"), false) == TEXT("Missile0") && Test.Clash.ImpactOf(TEXT("arrow"), true) == TEXT("Missile18"));

	// Nobody and no missile without a sound.
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(FWarCatalog::ContentFolder() / TEXT("balance/units/*.json")), true, false);
	TestTrue(TEXT("all units are asked"), Files.Num() > 100);
	for (const FString& File : Files)
	{
		const FName Type(*FPaths::GetBaseFilename(File));
		UWarUnit* Unit = Test.Unit(Type, 1, 0.f, 0.f);
		TestTrue(Type.ToString() + TEXT(" is heard on anything"), Unit && !Test.Clash.StrikeOf(*Unit, Armoured).IsNone() && !Test.Clash.StrikeOf(*Unit, House).IsNone());
		if (Unit) { Unit->GetOwner()->Destroy(); }
	}
	for (const TPair<FName, FWarBuildingType>& Each : FWarCatalog::Get().Buildings)
	{
		UWarBuilding* Tower = Test.Building(Each.Key, 1, 0.f, 6000.f);
		TestTrue(Each.Key.ToString() + TEXT(" is heard if it shoots"), Test.World->GetSubsystem<UWarCombat>()->Fighter(*Tower).Range <= 0 || !Test.Clash.StrikeOf(*Tower, Bare).IsNone());
		Tower->GetOwner()->Destroy();
	}
	const FWarTable* Kinds = FWarCatalog::Get().Table(TEXT("missile-flight"), TEXT("kinds"));
	for (const TArray<FString>& Row : Kinds->Rows)
	{
		TestFalse(Row[0] + TEXT(" strikes with a sound"), Test.Clash.ImpactOf(FName(*Row[0]), false).IsNone() || Test.Clash.ImpactOf(FName(*Row[0]), true).IsNone());
	}
	return true;
}

WAR_TEST(FWarClashFightTest, "Sound.Attack.Fight")
bool FWarClashFightTest::RunTest(const FString&)
{
	ON_SCOPE_EXIT { War::ResetVolumes(); };
	War::ResetVolumes();
	{
		FClashWorld Test;
		UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
		UWarBuilding* House = Test.Building(TEXT("armory"), 2, 500.f, 0.f);
		int32 Blows = 0;
		Test.Match->OnHurt.AddLambda([&](UWarBody& Body, float, UWarBody*) { Blows += &Body == House; });
		Test.Attack(Axe, House);
		Test.Run(12.f);
		if (!TestTrue(FString::Printf(TEXT("every blow is heard: %d of %d"), Test.Heard.Num(), Blows), Blows >= 4 && Test.Heard.Num() == Blows))
		{
			return false;
		}
		TestTrue(TEXT("an axe on stone"), Test.Names().Num() == 1 && Test.Names().Contains(TEXT("Attack03")));
		const float Loud = Test.Heard.Last().Value;

		War::SetVolume(EWarVolume::Attacks, 25);
		Test.Run(3.f);
		TestTrue(TEXT("half as loud by its slider"), FMath::IsNearlyEqual(Test.Heard.Last().Value, Loud / 2.f, 0.001f));
		War::SetVolume(EWarVolume::Attacks, 0);
		Test.Heard.Reset();
		Test.Run(4.f);
		TestEqual(TEXT("silent when the player wants it"), Test.Heard.Num(), 0);
		War::ResetVolumes();
		Test.Eye->GoTo(FVector(30000.f, 0.f, 0.f));
		Test.Run(4.f);
		TestEqual(TEXT("nothing is heard from far away"), Test.Heard.Num(), 0);
	}
	FClashWorld Test;
	Test.Attack(Test.Unit(TEXT("dwarf-crossbow"), 1, 0.f, 0.f), Test.Building(TEXT("armory"), 2, 1200.f, 0.f));
	Test.Run(10.f);
	TestTrue(TEXT("a shot leaves with one sound and strikes with another"), Test.Names().Num() == 2 && Test.Heard[0].Key == TEXT("Attack70") && Test.Heard[1].Key == TEXT("Missile18"));
	return true;
}

WAR_TEST(FWarClashCrowdTest, "Sound.Attack.Crowd")
bool FWarClashCrowdTest::RunTest(const FString&)
{
	FClashWorld Test;
	UWarCombat& Combat = *Test.World->GetSubsystem<UWarCombat>();
	UWarUnit* Axe = Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarUnit* Club = Test.Unit(TEXT("minotaur"), 1, 0.f, 500.f);
	UWarUnit* Foe = Test.Unit(TEXT("dwarven-smith"), 2, 5000.f, 0.f);
	for (int32 Index = 0; Index < 50; ++Index) { Combat.OnBlow.Broadcast(*Axe, *Foe); Combat.OnBlow.Broadcast(*Club, *Foe); }
	TestEqual(TEXT("fifty alike in one moment are one, and one of another weapon"), Test.Heard.Num(), Test.Clash.Nearness(Foe->Place()) > 0.f ? 2 : 0);

	Test.Eye->GoTo(Foe->Place());
	Test.Heard.Reset();
	const TCHAR* Kinds[] = {TEXT("dwarf-infantry"), TEXT("minotaur"), TEXT("peasant"), TEXT("dragon"), TEXT("griffon"), TEXT("wyvern"), TEXT("wisp"), TEXT("titan-dwarf")};
	TArray<UWarUnit*> Crowd;
	for (const TCHAR* Kind : Kinds) { Crowd.Add(Test.Unit(Kind, 1, 0.f, 0.f)); }
	int32 Moments = 0;
	for (; Moments < 10; ++Moments)
	{
		Test.Run(0.1f);
		for (UWarUnit* Each : Crowd) { Combat.OnBlow.Broadcast(*Each, *Foe); }
	}
	if (!TestTrue(FString::Printf(TEXT("not more than so many at once: %d"), Test.Heard.Num()), Test.Heard.Num() >= 20 && Test.Heard.Num() <= 24))
	{
		return false;
	}
	TestTrue(TEXT("and each less loud than one alone"), Test.Heard.Last().Value < Test.Heard[0].Value * 0.6f);

	Test.Run(3.f);
	Test.Heard.Reset();
	Test.Clash.Try();
	TestTrue(TEXT("one to try"), Test.Heard.Num() == 1);
	return true;
}

WAR_TEST(FWarClashFogTest, "Sound.Attack.Fog")
bool FWarClashFogTest::RunTest(const FString&)
{
	FClashWorld Test;
	Test.Player->Side = 1;
	Test.Unit(TEXT("dwarf-infantry"), 1, 0.f, 0.f);
	UWarSight& Sight = *Test.World->GetSubsystem<UWarSight>();
	Sight.LookAs(1);
	Sight.Begin(EWarFog::Hidden, 20000.f);
	Sight.Work();
	const FVector Dark(8000.f, 0.f, 0.f);
	Test.Eye->GoTo(Dark);
	TestEqual(TEXT("a fight in the fog is not told by its sound"), Test.Clash.Nearness(Dark), 0.f);
	Test.Eye->GoTo(FVector::ZeroVector);
	TestEqual(TEXT("one that is seen is heard"), Test.Clash.Nearness(FVector::ZeroVector), 1.f);
	return true;
}

#endif
