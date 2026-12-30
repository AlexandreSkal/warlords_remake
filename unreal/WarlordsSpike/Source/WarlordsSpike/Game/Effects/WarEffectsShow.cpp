// Small scenes to look at the effects (T280):
//   warlords.Effect <blood|colours|death|field|arrows|arrows-slow|arrows-wall|bolts|fireball|stone|troll|orc-tower|gobshooter|runelord|doomstones|stonecall|heal-group|cure|ring-of-fire|resist-fire|hand-of-ice|drain-mana|shaman|lightning|berserker|light-darkness|level|breath|dragon|titan|titan-death|totem|human-titan-death|humans> [x y]
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Combat/WarExperience.h"
#include "Game/Combat/WarMissiles.h"
#include "Game/Combat/WarRules.h"
#include "Game/Effects/WarEffects.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"
#include "RTSUnitClips.h"
#include "HAL/IConsoleManager.h"
#include "TimerManager.h"

#if !UE_BUILD_SHIPPING

namespace
{
	struct FEffectScene
	{
		UWorld* World;
		UWarMatch* Match;
		UWarEffects* Effects;
		FVector Middle;

		FVector Ground(float X, float Y) const
		{
			FVector At = Middle + FVector(X, Y, 0.f);
			FHitResult Hit;
			if (World->LineTraceSingleByChannel(Hit, At + FVector(0.f, 0.f, 5000.f), At - FVector(0.f, 0.f, 5000.f), ECC_WorldStatic))
			{
				At.Z = Hit.Location.Z;
			}
			return At;
		}
		UWarUnit* Unit(FName Type, int32 Side, float X, float Y, float Yaw) const { return Match->SpawnUnit(Type, Side, Ground(X, Y), Yaw); }
		void Later(float Seconds, TFunction<void()> Do) const
		{
			FTimerHandle Timer;
			World->GetTimerManager().SetTimer(Timer, FTimerDelegate::CreateLambda(MoveTemp(Do)), FMath::Max(Seconds, 0.01f), false);
		}
		/** Everybody of Side within Radius burns and falls. */
		void Scorch(const FVector& At, float Radius, int32 Side) const
		{
			TArray<UWarBody*> Near;
			for (UWarBody* Body : Match->Bodies())
			{
				if (Body->GetSide() == Side && Body->IsAlive() && Body->DistanceTo(At) < Radius) { Near.Add(Body); }
			}
			for (UWarBody* Body : Near)
			{
				const TWeakObjectPtr<UWarBody> Kept(Body);
				Effects->Burn(*Body, 4.f);
				Later(FMath::FRandRange(0.2f, 0.9f), [Kept] { if (Kept.IsValid()) { Kept->Hurt(100000.f, nullptr); } });
			}
		}
		void Throw(const FWarMissileKind& Kind, const FVector& From, const FVector& To) const
		{
			FWarShot Shot;
			Shot.Kind = &Kind;
			Shot.From = From;
			Shot.To = To;
			Shot.bHarmless = true;
			Shot.Side = 1;
			World->GetSubsystem<UWarMissiles>()->Launch(Shot);
		}
		void Group(FName Type, int32 Side, float X, float Y, float Yaw, int32 Wide, int32 Deep, float Gap = 130.f) const
		{
			for (int32 Index = 0; Index < Wide * Deep; ++Index)
			{
				Unit(Type, Side, X + (Index / Wide) * Gap, Y + (Index % Wide - (Wide - 1) / 2.f) * Gap, Yaw);
			}
		}
	};
}

/** Who casts it; None for another scene. */
static FName MageOf(FName Spell)
{
	const FWarTable* Table = FWarCatalog::Get().Table(TEXT("spellcaster"), TEXT("unit-spells"));
	const TArray<FString>* Row = Table ? Table->Rows.FindByPredicate([&](const TArray<FString>& Each) { return FName(*Each[1]) == Spell; }) : nullptr;
	return Row && ((*Row)[0].EndsWith(TEXT("-mage")) || (*Row)[0] == TEXT("goblin-shaman")) ? FName(*(*Row)[0]) : FName();
}

static FAutoConsoleCommandWithWorldAndArgs EffectCommand(TEXT("warlords.Effect"), TEXT("Shows an effect: <blood|colours|death|field|arrows|arrows-slow|arrows-wall|bolts|fireball|mages|gaze|stone|troll|orc-tower|gobshooter|runelord|doomstones|stonecall|heal-group|cure|ring-of-fire|resist-fire|hand-of-ice|drain-mana|shaman|lightning|berserker|light-darkness|level|breath|dragon|titan|titan-death|totem|human-titan-death|humans> [x y]"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	UWarMatch* Match = World->GetSubsystem<UWarMatch>();
	UWarEffects* Effects = World->GetSubsystem<UWarEffects>();
	if (!Match || !Effects || Args.IsEmpty())
	{
		return;
	}
	const FEffectScene Scene{World, Match, Effects, Args.Num() > 2 ? FVector(FCString::Atof(*Args[1]), FCString::Atof(*Args[2]), 0.f) : FVector::ZeroVector};
	const FName Infantry(TEXT("dwarf-infantry"));
	Match->AddSide(1);
	Match->AddSide(2);
	static FWarMissileKind Fire, Stone;
	Fire.Id = TEXT("fire");
	Fire.Speed = 1300.f;
	Fire.bBursts = true;
	Stone.Id = TEXT("stone");
	Stone.Speed = 700.f;
	Stone.Arc = 0.4f;
	Stone.bBursts = true;
	if (Args[0] == TEXT("blood"))
	{
		Scene.Group(Infantry, 1, -330.f, 0.f, 0.f, 5, 2);
		Scene.Group(Infantry, 2, 200.f, 0.f, 180.f, 5, 2);
		for (UWarBody* Body : Match->Bodies()) { Body->Hits = FMath::Min(Body->Hits, 28.f); } // or it lasts a minute
		Match->Begin();
	}
	else if (Args[0] == TEXT("colours"))
	{
		// Red, black and green, each as its unit bleeds; those without a model are plain figures.
		const FName Types[] = {Infantry, TEXT("quasit"), TEXT("spider")};
		for (int32 Index = 0; Index < 3; ++Index)
		{
			const TWeakObjectPtr<UWarBody> Victim(Scene.Unit(Types[Index], 2, 0.f, (Index - 1) * 280.f, 180.f));
			Scene.Later(1.f, [=] { if (Victim.IsValid()) { Victim->Hurt(100000.f, nullptr); } });
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("arrows-wall"))
	{
		// At a tower, by the rules; those that miss go into the ground.
		World->GetSubsystem<UWarBuildings>()->SpawnBuilding(TEXT("tower"), 2, Scene.Ground(200.f, 0.f), 0, true);
		Match->Begin();
		const FWarFighter Bow = WarRules::OnPaper(*FWarCatalog::Get().Unit(TEXT("dwarf-crossbow")));
		for (int32 Index = 0; Index < 60; ++Index)
		{
			FWarShot Shot;
			Shot.Kind = Bow.Missile;
			Shot.By = Bow;
			Shot.Side = 1;
			Shot.From = Scene.Ground(1300.f + Index % 5 * 90.f, Index % 7 * 130.f - 900.f) + FVector(0.f, 0.f, 110.f);
			Shot.To = Scene.Ground(200.f, 0.f) + FVector(FMath::FRandRange(-90.f, 90.f), FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(80.f, 420.f));
			Scene.Later(0.6f + Index * 0.04f, [=] { World->GetSubsystem<UWarMissiles>()->Launch(Shot); });
		}
	}
	else if (Args[0].StartsWith(TEXT("arrows")))
	{
		// No unit of ours shoots arrows yet: the Crossbows stand in, the volley is staged.
		static FWarMissileKind Arrow;
		Arrow.Id = TEXT("arrow");
		Arrow.Speed = Args[0] == TEXT("arrows") ? 5600.f : 3000.f; // 28 cells a second, content/mechanics/missile-flight.json; or 15, to compare (T611)
		Arrow.Arc = 0.12f;
		Scene.Group(TEXT("dwarf-crossbow"), 1, -900.f, 0.f, 0.f, 8, 2);
		Scene.Group(Infantry, 2, 700.f, 0.f, 180.f, 6, 3);
		for (UWarBody* Body : Match->Bodies())
		{
			if (UWarUnit* Unit = Cast<UWarUnit>(Body)) { Unit->Stance = EWarStance::StandGround; }
		}
		Match->Begin();
		for (int32 Index = 0; Index < 64; ++Index)
		{
			const FVector From = Scene.Ground(-770.f - (Index % 2) * 130.f, (Index / 2 % 8 - 3.5f) * 130.f) + FVector(0.f, 0.f, 110.f);
			const FVector To = Scene.Ground(FMath::FRandRange(650.f, 1000.f), FMath::FRandRange(-380.f, 380.f));
			Scene.Later(0.6f + Index / 16 * 1.4f + FMath::FRand() * 0.35f, [=] { Scene.Throw(Arrow, From, To); });
		}
	}
	else if (Args[0] == TEXT("bolts"))
	{
		// A real fight: Crossbows against Infantry, by the rules.
		Scene.Group(TEXT("dwarf-crossbow"), 1, -800.f, 0.f, 0.f, 8, 2);
		Scene.Group(Infantry, 2, 750.f, 0.f, 180.f, 7, 2);
		Match->Begin();
	}
	else if (Args[0] == TEXT("field"))
	{
		// As many dead as may lie at once, to time what they cost.
		Scene.Group(Infantry, 2, -650.f, 0.f, 180.f, 20, 10);
		Match->Begin();
		Scene.Later(1.f, [=] { for (UWarBody* Body : TArray<TObjectPtr<UWarBody>>(Match->Bodies())) { if (Body->GetSide() == 2) { Body->Hurt(100000.f, nullptr); } } });
	}
	else if (Args[0] == TEXT("death"))
	{
		UWarUnit* Falls = Scene.Unit(Infantry, 2, 0.f, 0.f, 180.f);
		UWarUnit* Strikes = Scene.Unit(Infantry, 1, -130.f, 0.f, 0.f);
		Falls->Hits = Falls->MaxHits = 1000.f; // his end comes when the film wants it
		const TWeakObjectPtr<UWarBody> Victim(Falls), Killer(Strikes);
		Scene.Later(3.f, [=] { if (Victim.IsValid()) { Victim->Hurt(100000.f, Killer.Get()); } });
		Falls->Stance = EWarStance::StandGround;
		Match->Begin();
	}
	else if (Args[0] == TEXT("humans")) // They run in, strike by the rules, and fall (T607)
	{
		const FName Types[] = {TEXT("titan-human"), TEXT("human-hero"), TEXT("mercenary"), TEXT("knight"), TEXT("knight-lord"), TEXT("pegasus")};
		for (int32 Index = 0; Index < 6; ++Index)
		{
			const float Y = (Index - 2.5f) * 420.f;
			UWarUnit* Human = Scene.Unit(Types[Index], 1, -800.f, Y, 0.f);
			UWarUnit* Target = Scene.Unit(Infantry, 2, 200.f, Y, 180.f);
			Human->Hits = Human->MaxHits = Target->Hits = Target->MaxHits = 100000.f;
			Target->Stance = EWarStance::StandGround;
			const TWeakObjectPtr<UWarBody> Falls(Human);
			Scene.Later(7.f, [=] { if (Falls.IsValid()) { Falls->Hurt(1000000.f, nullptr); } });
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("fireball"))
	{
		Scene.Unit(TEXT("red-mage"), 1, -750.f, 0.f, 0.f);
		Scene.Group(Infantry, 1, 250.f, 0.f, 180.f, 4, 2);
		const FVector From = Scene.Ground(-690.f, 0.f) + FVector(0.f, 0.f, 130.f), To = Scene.Ground(310.f, 0.f);
		Match->Begin();
		Scene.Later(1.f, [=] { Scene.Throw(Fire, From, To); });
		Scene.Later(1.f + FVector::Dist2D(From, To) / Fire.Speed, [=] { Scene.Scorch(To, 170.f, 1); });
	}
	else if (Args[0] == TEXT("mages")) // White, Red and Black Mage throw by the rules (T607)
	{
		const FName Mages[] = {TEXT("white-mage"), TEXT("red-mage"), TEXT("black-mage")};
		for (int32 Index = 0; Index < 3; ++Index)
		{
			const float Y = (Index - 1) * 330.f;
			UWarUnit* Mage = Scene.Unit(Mages[Index], 1, -420.f, Y, 0.f);
			UWarUnit* Target = Scene.Unit(Infantry, 2, 330.f, Y, 180.f);
			Target->Hits = Target->MaxHits = 100000.f;
			Mage->Stance = Target->Stance = EWarStance::StandGround;
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("shaman")) // he throws by the rules, at one far off and one nearer (T680)
	{
		for (int32 Index = 0; Index < 2; ++Index)
		{
			const float Y = (Index - 0.5f) * 420.f;
			UWarUnit* Shaman = Scene.Unit(TEXT("goblin-shaman"), 1, -420.f, Y, 0.f);
			UWarUnit* Target = Scene.Unit(Infantry, 2, Index ? 80.f : 420.f, Y, 180.f);
			Target->Hits = Target->MaxHits = 100000.f;
			Shaman->Stance = Target->Stance = EWarStance::StandGround;
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("gaze")) // the Titan of the Orcs by the rules (T676): one can take it, two before him fall apart
	{
		UWarUnit* Titan = Scene.Unit(TEXT("titan-orc"), 1, -520.f, 0.f, 0.f);
		Titan->Stance = EWarStance::StandGround;
		for (int32 Index = 0; Index < 4; ++Index)
		{
			UWarUnit* Foe = Scene.Unit(TEXT("earth-elemental"), 2, 330.f + Index * 170.f, (Index % 2 ? 1.f : -1.f) * (60.f + 40.f * Index), 180.f);
			Foe->Hits = Foe->MaxHits = Index == 1 ? 100000.f : 60.f;
			Foe->Stance = EWarStance::StandGround;
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("stone"))
	{
		Scene.Group(Infantry, 1, 0.f, 0.f, 180.f, 4, 3);
		const FVector From = Scene.Ground(-1500.f, 0.f) + FVector(0.f, 0.f, 100.f), To = Scene.Ground(130.f, 0.f);
		Match->Begin();
		Scene.Later(0.3f, [=] { Scene.Throw(Stone, From, To); });
		Scene.Later(0.3f + FVector::Dist2D(From, To) / Stone.Speed, [=]
		{
			TArray<UWarBody*> Near;
			for (UWarBody* Body : Match->Bodies()) { if (Body->IsAlive() && Body->DistanceTo(To) < 110.f) { Near.Add(Body); } }
			for (UWarBody* Body : Near) { Body->Hurt(100000.f, nullptr); }
		});
	}
	else if (Args[0] == TEXT("troll")) // two throw by the rules, each at one of three who stand together (T679)
	{
		for (int32 Index = 0; Index < 2; ++Index)
		{
			const float Y = (Index - 0.5f) * 560.f;
			UWarUnit* Troll = Scene.Unit(TEXT("troll"), 1, -400.f, Y, 0.f);
			Troll->Stance = EWarStance::StandGround;
			for (int32 Each = -1; Each <= 1; ++Each)
			{
				UWarUnit* Target = Scene.Unit(Infantry, 2, 300.f + FMath::Abs(Each) * 60.f, Y + Each * 130.f, 180.f);
				Target->Hits = Target->MaxHits = 100000.f;
				Target->Stance = EWarStance::StandGround;
				if (Index) { Target->AddSpeed(TEXT("show"), 26.f); } // quick ones are missed now and then, to see that too
			}
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("orc-tower")) // throws by the rules at some who come to it and can take it (T690)
	{
		World->GetSubsystem<UWarBuildings>()->SpawnBuilding(TEXT("orc-tower"), 1, Scene.Ground(-450.f, 0.f), 0, true);
		for (int32 Each = -1; Each <= 1; ++Each)
		{
			UWarUnit* Target = Scene.Unit(Infantry, 2, 450.f + FMath::Abs(Each) * 90.f, Each * 170.f, 180.f);
			Target->Hits = Target->MaxHits = 100000.f;
			Target->Stance = EWarStance::StandGround;
			const TWeakObjectPtr<UWarBody> Gone(Target);
			Scene.Later(5.f, [Gone] { if (Gone.IsValid()) { Gone->Hurt(1000000.f, nullptr); } });
		}
		Scene.Later(5.2f, [Scene, Infantry] // then at one who stands at its foot, over its rim
		{
			UWarUnit* Close = Scene.Unit(Infantry, 2, -215.f, 40.f, 180.f);
			Close->Hits = Close->MaxHits = 100000.f;
			Close->Stance = EWarStance::StandGround;
		});
		Match->Begin();
	}
	else if (Args[0] == TEXT("gobshooter")) // by the rules, two machines against a crowd that can take it (T675)
	{
		UWarUnit* Machines[2];
		for (int32 Index = 0; Index < 2; ++Index)
		{
			Machines[Index] = Scene.Unit(TEXT("gobshooter"), 1, -650.f, Index ? 260.f : -260.f, 0.f);
			Machines[Index]->Stance = EWarStance::StandGround;
		}
		for (int32 Index = 0; Index < 8; ++Index)
		{
			UWarUnit* Foe = Scene.Unit(Infantry, 2, 1350.f + Index / 4 * 190.f, (Index % 4 - 1.5f) * 210.f, 180.f);
			Foe->Hits = Foe->MaxHits = 100000.f;
			Foe->Stance = EWarStance::StandGround;
			if (Index % 3 == 0 && Index < 4) // each at an end of the row, or both goblins fall on one heap
			{
				FWarOrder Shoot;
				Shoot.Kind = EWarOrder::Attack;
				Shoot.Target = Foe;
				Machines[Index / 3]->Give(Shoot);
			}
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("runelord")) // by the rules, against some who can take it (T640)
	{
		for (int32 Index = 0; Index < 3; ++Index)
		{
			const float Y = (Index - 1) * 330.f;
			UWarUnit* Lord = Scene.Unit(TEXT("runelord"), 1, -560.f, Y, 0.f);
			UWarUnit* Target = Scene.Unit(Infantry, 2, 480.f, Y, 180.f);
			Target->Hits = Target->MaxHits = 100000.f;
			Lord->Stance = Target->Stance = EWarStance::StandGround;
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("doomstones") || Args[0] == TEXT("stonecall"))
	{
		// The spell itself, with mana he would not have yet. Two files of three: the stones strike the one in front (T656).
		const FName Spell(*Args[0]);
		const TWeakObjectPtr<UWarUnit> Lord(Scene.Unit(TEXT("runelord"), 1, -550.f, 0.f, 0.f));
		if (Spell == TEXT("doomstones"))
		{
			for (int32 Index = 0; Index < 3; ++Index)
			{
				UWarUnit* Foe = Scene.Unit(Infantry, 2, 250.f + Index * 260.f, 0.f, 180.f);
				Foe->Hits = Foe->MaxHits = 100.f;
				Foe->Stance = EWarStance::StandGround;
			}
		}
		Lord->Stance = EWarStance::StandGround;
		Match->Begin();
		Scene.Later(0.8f, [=]
		{
			if (!Lord.IsValid()) { return; }
			World->GetSubsystem<UWarCombat>()->GiveMana(*Lord, 100.f);
			if (AWarSide* Side = Match->Side(1)) { Side->ArmyLimit = 100; } // the match counts it anew every second
			FWarOrder Cast;
			Cast.Kind = EWarOrder::Cast;
			Cast.What = Spell;
			Match->Order(1, {Lord.Get()}, Cast, false);
		});
	}
	else if (const FName Caster = MageOf(FName(*Args[0])); !Caster.IsNone())
	{
		// The spell itself, by the rules, with mana he would not have yet (T662).
		const FName Spell(*Args[0]);
		const bool bFriends = Spell == TEXT("heal-group") || Spell == TEXT("cure") || Spell == TEXT("resist-fire") || Spell == TEXT("berserker") || Spell == TEXT("light-darkness");
		const bool bOrcs = Caster == TEXT("goblin-shaman");
		const TWeakObjectPtr<UWarUnit> Mage(Scene.Unit(Caster, 1, bFriends ? -100.f : -250.f, 0.f, bFriends ? 180.f : 0.f));
		const FVector2D Places[] = {{-520.f, -330.f}, {-560.f, 300.f}, {260.f, -420.f}, {330.f, 330.f}, {470.f, -60.f}, {120.f, 560.f}};
		const FName Friends[] = {TEXT("pikeman"), TEXT("knight"), TEXT("pikeman"), TEXT("mercenary"), TEXT("pikeman"), TEXT("knight")}, Orcs[] = {TEXT("orc"), TEXT("goblin"), TEXT("orc"), TEXT("troll"), TEXT("goblin"), TEXT("orc")};
		TArray<TWeakObjectPtr<UWarUnit>> Others;
		for (int32 Index = 0; Index < 6; ++Index)
		{
			const bool bRow = Spell == TEXT("hand-of-ice"), bDrain = Spell == TEXT("drain-mana"); // two files of three; two with mana
			if (bDrain && Index > 1) { break; }
			const FVector2D At = bRow ? FVector2D(330.f + Index / 2 * 230.f, Index % 2 ? 330.f : -230.f) : bDrain ? FVector2D(480.f, Index ? 260.f : -230.f) : Places[Index] * (bFriends ? 1.f : 1.25f) - FVector2D(bFriends ? 0.f : 250.f, 0.f);
			UWarUnit* Made = Scene.Unit(bFriends ? (bOrcs ? Orcs : Friends)[Index] : bDrain ? FName(TEXT("runelord")) : Infantry, bFriends ? 1 : 2, At.X, At.Y, bFriends ? 180.f : FMath::RadiansToDegrees(float(FMath::Atan2(-At.Y, -250.0 - At.X))));
			Others.Add(Made);
			if (!bFriends) { Made->Hits = Made->MaxHits = 500.f; }
			if (bFriends) { Made->Hits = Made->MaxHits * 0.3f; }
		}
		if (Spell == TEXT("cure")) // so many Daemons, out of the picture, that somebody loses his head at once
		{
			for (int32 Index = 0; Index < 14; ++Index) { Others.Add(Scene.Unit(TEXT("daemon"), 2, -1150.f - Index / 7 * 60.f, (Index % 7 - 3) * 160.f, 0.f)); }
		}
		Match->Teach(EWarOrder::Garrison, [](UWarUnit&, FWarOrder&, float) { return EWarStep::Going; });
		FWarOrder Wait;
		Wait.Kind = EWarOrder::Garrison;
		for (const TWeakObjectPtr<UWarUnit>& Each : Others) { Each->Give(Wait); }
		Mage->Give(Wait);
		Match->Begin();
		Scene.Later(0.8f, [=]
		{
			if (!Mage.IsValid()) { return; }
			UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();
			Combat.GiveMana(*Mage, 100.f);
			for (const TWeakObjectPtr<UWarUnit>& Each : Others) { if (Each.IsValid()) { Combat.GiveMana(*Each, 60.f); } }
			FWarOrder Cast;
			Cast.Kind = EWarOrder::Cast;
			Cast.What = Spell;
			Match->Order(1, {Mage.Get()}, Cast, false);
			Mage->Give(Wait, true);
		});
	}
	else if (Args[0] == TEXT("level")) // small, large, and one on a horse (T657)
	{
		const FName Types[] = {TEXT("dwarf-infantry"), TEXT("runelord"), TEXT("knight"), TEXT("pikeman")};
		for (int32 Index = 0; Index < 4; ++Index)
		{
			const TWeakObjectPtr<UWarUnit> Pupil(Scene.Unit(Types[Index], 1, 0.f, (Index - 1.5f) * 330.f, 150.f));
			Scene.Later(0.7f + Index * 0.45f, [=] { if (Pupil.IsValid()) { World->GetSubsystem<UWarExperience>()->Give(*Pupil, UWarExperience::Next(*Pupil) - Pupil->Experience); } });
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("breath"))
	{
		Scene.Group(Infantry, 1, -120.f, 0.f, 180.f, 9, 3);
		const FVector From = Scene.Ground(-900.f, -500.f) + FVector(0.f, 0.f, 900.f), To = Scene.Ground(0.f, -560.f), End = Scene.Ground(0.f, 560.f);
		Match->Begin();
		Scene.Later(0.8f, [=] { Effects->Breathe(From, To, End, 2.4f); });
		for (int32 Index = 0; Index <= 12; ++Index)
		{
			const float Part = Index / 12.f;
			Scene.Later(0.8f + 0.55f + Part * 2.4f, [=] { Scene.Scorch(FMath::Lerp(To, End, Part), 170.f, 1); });
		}
	}
	else if (Args[0] == TEXT("titan"))
	{
		// By the rules too, against some who can take a few blows.
		Match->Teach(EWarOrder::Garrison, [](UWarUnit&, FWarOrder&, float) { return EWarStep::Going; });
		UWarUnit* King = Scene.Unit(TEXT("titan-dwarf"), 1, -480.f, 330.f, -30.f);
		Scene.Group(Infantry, 2, 330.f, -200.f, 150.f, 4, 2);
		for (UWarBody* Body : Match->Bodies())
		{
			if (UWarUnit* Unit = Cast<UWarUnit>(Body); Unit && Unit != King)
			{
				Unit->Hits = Unit->MaxHits = 150.f;
				FWarOrder Wait;
				Wait.Kind = EWarOrder::Garrison;
				Unit->Give(Wait);
			}
		}
		Match->Begin();
	}
	else if (Args[0] == TEXT("totem")) // by the rules, at fliers where the camera sees the beam: right, left and before it, two strikes each (T691)
	{
		World->GetSubsystem<UWarBuildings>()->SpawnBuilding(TEXT("totem"), 1, Scene.Ground(0.f, 0.f), Args.Num() > 3 ? FCString::Atoi(*Args[3]) : 0, true);
		for (const FVector2D& Place : {FVector2D(-320.f, -480.f), FVector2D(480.f, 330.f), FVector2D(210.f, -420.f)})
		{
			UWarUnit* Bird = Scene.Unit(TEXT("griffon"), 2, Place.X, Place.Y, FMath::RadiansToDegrees(FMath::Atan2(-Place.Y, -Place.X)));
			Bird->Hits = Bird->MaxHits = 90.f;
		}
		Scene.Group(Infantry, 2, 950.f, -900.f, 180.f, 2, 2); // nothing happens to who walks
		for (UWarBody* Body : Match->Bodies())
		{
			if (UWarUnit* Each = Cast<UWarUnit>(Body)) { Each->Stance = EWarStance::StandGround; }
		}
		Match->Begin();
	}
	else if (Args[0].EndsWith(TEXT("titan-death")))
	{
		const TWeakObjectPtr<UWarBody> King(Scene.Unit(Args[0] == TEXT("titan-death") ? TEXT("titan-dwarf") : TEXT("titan-human"), 2, 0.f, 0.f, -45.f));
		Scene.Group(Infantry, 1, 1150.f, 800.f, 225.f, 3, 2);
		Scene.Group(Infantry, 2, -1000.f, 1000.f, -45.f, 3, 2);
		for (UWarBody* Body : Match->Bodies())
		{
			if (UWarUnit* Unit = Cast<UWarUnit>(Body)) { Unit->Stance = EWarStance::StandGround; }
		}
		Match->Begin();
		Scene.Later(0.8f, [=] { if (King.IsValid()) { King->Hurt(100000.f, nullptr); } });
	}
	else if (Args[0] == TEXT("dragon"))
	{
		// A real fight by the rules: what stands there takes the fire and does not run.
		Match->Teach(EWarOrder::Garrison, [](UWarUnit&, FWarOrder&, float) { return EWarStep::Going; });
		UWarUnit* Beast = Scene.Unit(TEXT("dragon"), 1, -420.f, -420.f, 45.f);
		Scene.Group(Infantry, 2, 200.f, 250.f, 225.f, 4, 3);
		for (UWarBody* Body : Match->Bodies())
		{
			if (UWarUnit* Unit = Cast<UWarUnit>(Body); Unit && Unit != Beast)
			{
				Unit->Hits = Unit->MaxHits = 160.f;
				FWarOrder Wait;
				Wait.Kind = EWarOrder::Garrison;
				Unit->Give(Wait);
			}
		}
		Match->Begin();
	}
}));

#endif
