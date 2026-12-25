#include "Game/WarFormation.h"

#include "Game/WarCatalog.h"

namespace
{
	const FName Flier(TEXT("flier")), Cavalry(TEXT("cavalry")), Caster(TEXT("spellcaster")), Siege(TEXT("siege")), Builder(TEXT("builder"));

	constexpr float WideRoom = 20.f; // cm left between two bodies that are too wide for the usual gap

	/** Rows of Wide, the first in front, each centred on the line through Centre. */
	FVector Slot(int32 Index, int32 Count, int32 Wide, const FVector& Centre, const FVector& Ahead, const FVector& Right, float Gap)
	{
		const int32 Deep = FMath::DivideAndRoundUp(Count, Wide);
		const int32 Row = Index / Wide;
		const int32 InRow = FMath::Min(Wide, Count - Row * Wide);
		return Centre + Ahead * (((Deep - 1) * 0.5f - Row) * Gap) + Right * ((Index % Wide - (InRow - 1) * 0.5f) * Gap);
	}

	int32 WideFor(int32 Count)
	{
		return FMath::Max(1, FMath::CeilToInt32(FMath::Sqrt(Count * 2.f))); // twice as wide as deep
	}
}

WarFormation::ERank WarFormation::RankOf(const FWarUnitType& Type)
{
	if (Type.Tags.Contains(Flier))
	{
		return ERank::Air;
	}
	if (Type.Tags.Contains(Cavalry))
	{
		return ERank::Wing;
	}
	if (Type.Tags.Contains(Caster) || Type.Tags.Contains(Siege) || Type.Tags.Contains(Builder))
	{
		return ERank::Rear;
	}
	return Type.Range > 0 ? ERank::Shooter : ERank::Front;
}

TArray<FVector> WarFormation::Spread(int32 Count, const FVector& From, const FVector& Centre, float Gap)
{
	const FVector Ahead = FVector::DistSquared2D(From, Centre) > 1.0 ? (Centre - From).GetSafeNormal2D() : FVector::ForwardVector;
	const FVector Right(-Ahead.Y, Ahead.X, 0.0);
	TArray<FVector> Places;
	for (int32 Index = 0; Index < Count; ++Index)
	{
		Places.Add(Slot(Index, Count, WideFor(Count), Centre, Ahead, Right, Gap));
	}
	return Places;
}

TArray<FVector> WarFormation::Block(TConstArrayView<FMember> Members, const FVector& Way, const FVector& Centre, float Gap)
{
	const FVector Ahead = Way.GetSafeNormal2D().IsNearlyZero() ? FVector::ForwardVector : Way.GetSafeNormal2D();
	const FVector Right(-Ahead.Y, Ahead.X, 0.0);
	const auto Aside = [&](int32 Index) { return Members[Index].At | Right; };
	TArray<FVector> Places;
	Places.SetNumZeroed(Members.Num());

	// Between the middles of two bodies: Gap, or more when they are too wide for it.
	const auto Apart = [Gap](float One, float Other) { return FMath::Max(Gap, One + Other + WideRoom); };
	// One block of rows: Order is who comes first; each row is then filled from left to right.
	// Says how far it reaches: X to each side, with half a gap beyond the last; Y from the first row to the last.
	const auto Rows = [&](TArray<int32>& Order, int32 Wide, const FVector& Middle)
	{
		TArray<float> Widest, Back; // of each row
		FVector2D Reach = FVector2D::ZeroVector;
		for (int32 First = 0; First < Order.Num(); First += Wide)
		{
			float Most = 0.f;
			for (int32 Index = First; Index < FMath::Min(First + Wide, Order.Num()); ++Index) { Most = FMath::Max(Most, Members[Order[Index]].Radius); }
			Back.Add(Back.IsEmpty() ? 0.f : Back.Last() + Apart(Widest.Last(), Most));
			Widest.Add(Most);
			Reach = FVector2D(FMath::Max(Reach.X, FMath::Min(Wide, Order.Num() - First) * 0.5 * Apart(Most, Most)), Back.Last());
		}
		for (int32 First = 0; First < Order.Num(); First += Wide)
		{
			const int32 InRow = FMath::Min(Wide, Order.Num() - First);
			const int32 Number = First / Wide;
			TArrayView<int32> Row(&Order[First], InRow);
			Row.StableSort([&](int32 A, int32 B) { return Aside(A) < Aside(B); });
			for (int32 Index = 0; Index < InRow; ++Index)
			{
				Places[Row[Index]] = Middle + Ahead * (Reach.Y * 0.5 - Back[Number]) + Right * ((Index - (InRow - 1) * 0.5f) * Apart(Widest[Number], Widest[Number]));
			}
		}
		return Reach;
	};

	TArray<int32> Ground, Wings, Air;
	for (int32 Index = 0; Index < Members.Num(); ++Index)
	{
		const ERank Rank = Members[Index].Rank;
		(Rank == ERank::Air ? Air : Rank == ERank::Wing ? Wings : Ground).Add(Index);
	}
	Ground.StableSort([&](int32 A, int32 B)
	{
		const FMember& One = Members[A];
		const FMember& Other = Members[B];
		return One.Rank != Other.Rank ? One.Rank < Other.Rank : One.Rank == ERank::Front && One.Combat > Other.Combat;
	});
	const int32 Wide = Ground.IsEmpty() ? 0 : WideFor(Ground.Num());
	const FVector2D Foot = Rows(Ground, FMath::Max(Wide, 1), Centre);

	// The riders: those on the left to the left wing, beside the first rows.
	Wings.StableSort([&](int32 A, int32 B) { return Aside(A) < Aside(B); });
	const int32 OnLeft = Wings.Num() / 2;
	for (int32 Wing = 0; Wing < 2; ++Wing)
	{
		TArray<int32> Riders(Wing == 0 ? TArrayView<int32>(Wings).Left(OnLeft) : TArrayView<int32>(Wings).RightChop(OnLeft));
		if (Riders.IsEmpty())
		{
			continue;
		}
		const int32 Across = FMath::Max(1, FMath::CeilToInt32(FMath::Sqrt(float(Riders.Num()))));
		const int32 Rear = FMath::DivideAndRoundUp(Riders.Num(), Across);
		const float Out = Foot.X + Across * 0.5f * Gap; // from the middle of the block to the middle of the wing
		const FVector Middle = Centre + Right * (Wing == 0 ? -Out : Out) + Ahead * ((Foot.Y - (Rear - 1) * Gap) * 0.5f); // first rows level
		Rows(Riders, Across, Middle);
	}

	Rows(Air, WideFor(FMath::Max(Air.Num(), 1)), Centre);
	return Places;
}

FVector WarFormation::Facing(const FVector& From, const FVector& To, const FVector& Kept, float LongMove)
{
	const FVector Way = FVector::Dist2D(From, To) >= LongMove ? (To - From).GetSafeNormal2D() : Kept.GetSafeNormal2D();
	if (Way.IsNearlyZero())
	{
		return FVector::ForwardVector;
	}
	const double Turn = FMath::RoundToDouble(FMath::Atan2(Way.Y, Way.X) / (UE_DOUBLE_PI / 4.0)) * (UE_DOUBLE_PI / 4.0);
	return FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.0);
}
