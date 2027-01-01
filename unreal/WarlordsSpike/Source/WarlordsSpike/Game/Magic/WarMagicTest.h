#pragma once

#include "Game/Buildings/WarBuildings.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Hud/WarHudTest.h"
#include "Game/Magic/WarMagic.h"

/** A world with a hero of a class who knows every spell of a sphere, never fails and has mana enough. */
struct FMagicWorld : FWarHudWorld
{
	UWarCombat& Combat = *World->GetSubsystem<UWarCombat>();
	UWarMagic& Magic = *World->GetSubsystem<UWarMagic>();
	TArray<FString> Told;

	FMagicWorld()
	{
		World->GetSubsystem<UWarBuildings>()->OnTold.AddLambda([this](int32, const FString& Text) { Told.Add(Text); });
		for (const int32 Side : {1, 2}) { Match->Side(Side)->ArmyLimit = 200; }
	}

	static FWarHero Learned(FName Class, int32 Level = 4)
	{
		FWarHero Made;
		Made.Level = Level;
		Made.Class = Class;
		return Made;
	}

	static int32 SphereOf(FName Name)
	{
		for (int32 Each = 1; Each <= War::Spheres; ++Each) { if (WarMagic::SphereName(Each) == Name) { return Each; } }
		return 0;
	}

	/** Mastery or Grand Mastery in all spheres. */
	static TArray<FName> Masteries(int32 Degree)
	{
		TArray<FName> Made;
		for (const TCHAR* Each : {TEXT("healing"), TEXT("death"), TEXT("fire"), TEXT("nature"), TEXT("alchemy"), TEXT("summons"), TEXT("illusion"), TEXT("rune"), TEXT("ice"), TEXT("chaos")})
		{
			if (Degree > 0) { Made.Add(FName(FString(Each) + TEXT("-mastery"))); }
			if (Degree > 1) { Made.Add(FName(FString(Each) + TEXT("-grandmastery"))); }
		}
		return Made;
	}

	static FWarHero Master(FName Sphere, int32 Degree = 0)
	{
		FWarHero Made = Learned(TEXT("archmage"));
		const int32 Of = SphereOf(Sphere);
		for (const FWarSpell& Each : WarMagic::Spells()) { if (Each.Sphere == Of) { Made.Magic.Spells.Add(Each.Id); } }
		for (int32 Each = 0; Each < War::Spheres; ++Each) { Made.Magic.Bought[Each] = 60; }
		Made.Abilities = Masteries(Degree);
		Made.Extra[int32(EWarSkill::Magery)] = 50;
		return Made;
	}

	UWarUnit* Hero(const FWarHero& From, int32 Side = 1, float X = 0.f, float Y = 0.f, FName Type = TEXT("dwarf-hero"))
	{
		UWarUnit* Made = Match->SpawnUnit(Type, Side, FVector(X, Y, 0.f), 0.f, &From);
		Made->Stance = EWarStance::StandGround;
		return Made;
	}

	/** One who stands there and can take a lot. */
	UWarUnit* Stander(FName Type, int32 Side, float X, float Y = 0.f, float Hits = 10000.f)
	{
		UWarUnit* Made = Unit(Type, Side, X, Y);
		Made->Stance = EWarStance::StandGround;
		Made->Hits = Made->MaxHits = Hits;
		return Made;
	}

	void Cast(UWarUnit& By, FName Spell, float Wait = 0.2f)
	{
		Combat.GiveMana(By, 1000.f);
		FWarOrder Order;
		Order.Kind = EWarOrder::Cast;
		Order.What = Spell;
		By.Give(Order);
		Run(Wait);
	}
};
