#include "Game/Battle/WarBigBattle.h"

#include "Engine/World.h"
#include "Game/WarGameMode.h"
#include "Game/WarMatch.h"
#include "Game/WarSide.h"
#include "Game/WarUnit.h"

namespace
{
	constexpr float Gap = 170.f;         // cm between soldiers
	constexpr float NoMansLand = 2500.f; // cm between the front rows of two armies face to face
	constexpr double LookEvery = 5.0;    // seconds between two looks at who stands about

	FName Soldier(int32 Index, int32 Count)
	{
		// The infantry in front, the bows behind them, in the last row what throws and casts.
		const float Behind = float(Index) / Count;
		return Behind < 0.55f ? TEXT("dwarf-infantry") : Behind < 0.7f ? TEXT("dwarf-berserker") : Behind < 0.95f ? TEXT("dwarf-crossbow") : Index % 2 ? TEXT("runelord") : TEXT("catapult");
	}

	/** Whoever has nothing to do goes for the nearest enemy, one way for all of an army that stand together. */
	void SendIdle(UWarMatch& Match)
	{
		TArray<UWarUnit*> Alive;
		for (UWarBody* Body : Match.Bodies())
		{
			if (UWarUnit* Unit = Cast<UWarUnit>(Body); IsValid(Unit) && Unit->IsAlive())
			{
				Alive.Add(Unit);
			}
		}
		for (UWarUnit* Unit : Alive)
		{
			if (Unit->Now())
			{
				continue;
			}
			const UWarUnit* Nearest = nullptr;
			double Best = MAX_dbl;
			for (const UWarUnit* Other : Alive)
			{
				const double Far = Other->IsEnemyOf(*Unit) ? FVector::DistSquared2D(Other->Place(), Unit->Place()) : MAX_dbl;
				if (Far < Best)
				{
					Best = Far;
					Nearest = Other;
				}
			}
			if (Nearest)
			{
				FWarOrder Go;
				Go.Kind = EWarOrder::AttackMove;
				Go.Place = Nearest->Place();
				Unit->Give(Go);
			}
		}
	}
}

int32 WarBigBattle::SetUp(UWarMatch& Match, int32 Count, int32 Armies, const FVector& Middle)
{
	Count = FMath::Clamp(Count, 1, MostUnits);
	Armies = FMath::Clamp(Armies, 2, MostArmies);
	const int32 Wide = FMath::CeilToInt32(FMath::Sqrt(Count * 2.f)); // twice as wide as deep
	// Far enough out that the front rows of neighbours do not touch.
	const float Half = Wide * Gap * 0.5f;
	const float Out = FMath::Max(NoMansLand * 0.5f, (Half + 900.f) / FMath::Tan(PI / Armies));
	int32 Stand = 0;
	for (int32 Number = 1; Number <= Armies; ++Number)
	{
		AWarSide* Side = Match.AddSide(Number);
		AWarGameMode::Dress(*Side);
		const FVector Away = FVector(-1.f, 0.f, 0.f).RotateAngleAxis(360.f * (Number - 1) / Armies, FVector::UpVector);
		const FVector Along(-Away.Y, Away.X, 0.f);
		for (int32 Index = 0; Index < Count; ++Index)
		{
			const FVector At = Middle + Away * (Out + Index / Wide * Gap) + Along * ((Index % Wide - (Wide - 1) * 0.5f) * Gap);
			Stand += Match.SpawnUnit(Soldier(Index, Count), Number, At, (-Away).Rotation().Yaw) ? 1 : 0;
		}
	}
	TWeakObjectPtr<UWarMatch> Held = &Match;
	double Next = 0.0;
	Match.On(EWarPhase::Orders).AddWeakLambda(&Match, [Held, Next](float) mutable
	{
		if (Held->Seconds() >= Next)
		{
			Next = Held->Seconds() + LookEvery;
			SendIdle(*Held);
		}
	});
	return Stand;
}
