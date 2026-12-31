#include "Game/WarFormation.h"

#include "Algo/Reverse.h"
#include "Game/WarCatalog.h"
#include "Game/WarTypes.h"

namespace
{
	const FName Flier(TEXT("flier")), Cavalry(TEXT("cavalry")), Caster(TEXT("spellcaster")), Siege(TEXT("siege")), Builder(TEXT("builder"));

	constexpr float WideRoom = 20.f; // cm left between two bodies that are too wide for the usual gap

	constexpr int32 WidestRow = 40;    // more stand in a second row or ring

	/** A value of content/mechanics/formation.json. */
	float Forming(const TCHAR* Name) { return float(FWarCatalog::Get().Number(TEXT("formation"), Name)); }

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

TArray<FVector> WarFormation::Block(TConstArrayView<FMember> Members, const FVector& Ahead, const FVector& Centre, float Gap)
{
	return Shape(EWarFormation::Block, Members, Ahead, Centre, Gap);
}

TArray<FVector> WarFormation::Shape(EWarFormation Formation, TConstArrayView<FMember> Members, const FVector& Way, const FVector& Centre, float Spacing)
{
	const FVector Ahead = Way.GetSafeNormal2D().IsNearlyZero() ? FVector::ForwardVector : Way.GetSafeNormal2D();
	const FVector Right(-Ahead.Y, Ahead.X, 0.0);
	const bool bLoose = Formation == EWarFormation::Skirmish;
	const float Gap = bLoose ? Spacing * Forming(TEXT("loose-times")) : Spacing;
	const auto Aside = [&](int32 Index) { return Members[Index].At | Right; };
	TArray<FVector> Places;
	Places.SetNumZeroed(Members.Num());

	// Between the middles of two bodies: Gap, or more when they are too wide for it.
	const auto Apart = [Gap](float One, float Other) { return FMath::Max(Gap, One + Other + WideRoom); };
	// One block of rows: Order is who comes first, Wide(First, Row) how many the row takes that begins with the First of them; each row is then filled from left to right.
	// Says how far it reaches: X to each side, with half a gap beyond the last; Y from the first row to the last.
	const auto Rows = [&](TArray<int32>& Order, TFunctionRef<int32(int32, int32)> Wide, const FVector& Middle)
	{
		struct FRow { int32 First, Num; float Widest, Back; };
		TArray<FRow> All;
		FVector2D Reach = FVector2D::ZeroVector;
		for (int32 First = 0; First < Order.Num(); First += All.Last().Num)
		{
			const int32 InRow = FMath::Clamp(Wide(First, All.Num()), 1, Order.Num() - First);
			float Most = 0.f;
			for (int32 Index = First; Index < First + InRow; ++Index) { Most = FMath::Max(Most, Members[Order[Index]].Radius); }
			const float Back = All.IsEmpty() ? 0.f : All.Last().Back + Apart(All.Last().Widest, Most);
			All.Add({First, InRow, Most, Back});
			Reach = FVector2D(FMath::Max(Reach.X, InRow * 0.5 * Apart(Most, Most)), Back);
		}
		for (int32 Number = 0; Number < All.Num(); ++Number)
		{
			const FRow& Each = All[Number];
			TArrayView<int32> Row(&Order[Each.First], Each.Num);
			Row.StableSort([&](int32 A, int32 B) { return Aside(A) < Aside(B); });
			const float Shift = bLoose ? (Number % 2 ? 0.25f : -0.25f) * Gap : 0.f; // each looks between two of the row before
			for (int32 Index = 0; Index < Each.Num; ++Index)
			{
				Places[Row[Index]] = Middle + Ahead * (Reach.Y * 0.5 - Each.Back) + Right * (Shift + (Index - (Each.Num - 1) * 0.5f) * Apart(Each.Widest, Each.Widest));
			}
		}
		return Reach;
	};
	const auto Same = [](int32 Wide) { return [Wide](int32, int32) { return Wide; }; };

	const bool bWings = Formation == EWarFormation::Block || Formation == EWarFormation::Line || Formation == EWarFormation::WideLine || Formation == EWarFormation::Column || bLoose;
	const auto RankIn = [&](int32 Index) { return Members[Index].Rank == ERank::Wing && !bWings ? ERank::Front : Members[Index].Rank; };
	TArray<int32> Ground, Wings, Air;
	for (int32 Index = 0; Index < Members.Num(); ++Index)
	{
		const ERank Rank = RankIn(Index);
		(Rank == ERank::Air ? Air : Rank == ERank::Wing ? Wings : Ground).Add(Index);
	}
	Ground.StableSort([&](int32 A, int32 B)
	{
		const ERank One = RankIn(A), Other = RankIn(B);
		return One != Other ? One < Other : One == ERank::Front && Members[A].Combat > Members[B].Combat;
	});
	const int32 Count = Ground.Num(), Wide = WideFor(FMath::Max(Count, 1));
	const int32 Fighters = Ground.FilterByPredicate([&](int32 Index) { return RankIn(Index) == ERank::Front; }).Num();
	FVector2D Foot = FVector2D::ZeroVector;
	switch (Formation)
	{
	case EWarFormation::Line:
		Foot = Rows(Ground, Same(FMath::DivideAndRoundUp(Count, 2)), Centre);
		break;
	case EWarFormation::WideLine:
		// A row for each kind.
		Foot = Rows(Ground, [&](int32 First, int32)
		{
			int32 Next = First;
			while (Next < Count && RankIn(Ground[Next]) == RankIn(Ground[First])) { ++Next; }
			return FMath::Min(Next - First, WidestRow);
		}, Centre);
		break;
	case EWarFormation::Column:
		Foot = Rows(Ground, Same(FMath::CeilToInt32(FMath::Sqrt(Count / 3.f))), Centre); // three times as deep as wide
		break;
	case EWarFormation::SingleFile:
		Foot = Rows(Ground, Same(1), Centre);
		break;
	case EWarFormation::Wedge:
		Foot = Rows(Ground, [](int32, int32 Row) { return 2 * Row + 1; }, Centre);
		break;
	case EWarFormation::TwoFlanks:
	{
		// Half of the fighters on each side, those on the left to the left; the others between them, one row back.
		TArray<int32> Others(TArrayView<int32>(Ground).RightChop(Fighters));
		TArray<int32> Hands(TArrayView<int32>(Ground).Left(Fighters));
		TArray<int32> Across = Hands;
		Across.StableSort([&](int32 A, int32 B) { return Aside(A) < Aside(B); });
		const TSet<int32> Left(TArrayView<int32>(Across).Left(Fighters / 2));
		const FVector2D Core = Rows(Others, Same(WideFor(FMath::Max(Others.Num(), 1))), Centre - Ahead * (Others.IsEmpty() ? 0.f : Gap * 0.5f));
		for (const float Side : {-1.f, 1.f})
		{
			TArray<int32> Flank = Hands.FilterByPredicate([&](int32 Index) { return Left.Contains(Index) == (Side < 0.f); });
			if (Flank.IsEmpty()) { continue; }
			const int32 Row = FMath::CeilToInt32(FMath::Sqrt(float(Flank.Num())));
			const FVector2D Half = Rows(Flank, Same(Row), Centre);
			const FVector Out = Right * (Side * (FMath::Max(Core.X + Gap * 0.5, double(Forming(TEXT("flank-gap-cells")) * War::Cell)) + Half.X));
			for (const int32 Index : Flank) { Places[Index] += Out; }
		}
		break;
	}
	case EWarFormation::DefensiveCircle:
	{
		// From the middle outward: who does not fight, who shoots, and round them all who fights by hand.
		FVector Mean = FVector::ZeroVector;
		for (const int32 Index : Ground) { Mean += Members[Index].At / FMath::Max(Count, 1); }
		const auto Ring = [&](TArrayView<int32> Who, double Radius)
		{
			// Each to the side he comes from.
			const auto Turn = [&](int32 Index) { const FVector From = Members[Index].At - Mean; return FMath::Atan2(From | Right, From | Ahead); };
			Who.StableSort([&](int32 A, int32 B) { return Turn(A) < Turn(B); });
			for (int32 Index = 0; Index < Who.Num(); ++Index)
			{
				const double Angle = UE_DOUBLE_PI * (2.0 * (Index + 0.5) / Who.Num() - 1.0);
				Places[Who[Index]] = Centre + (Ahead * FMath::Cos(Angle) + Right * FMath::Sin(Angle)) * Radius;
			}
		};
		float Most = 0.f;
		for (const int32 Index : Ground) { Most = FMath::Max(Most, Members[Index].Radius); }
		const double Room = Apart(Most, Most);
		TArray<int32> Inside(TArrayView<int32>(Ground).RightChop(Fighters));
		Algo::Reverse(Inside);
		double Radius = Inside.Num() > 1 && Inside.Num() < 4 ? Room * 0.6 : 0.0; // one alone has the middle, two or three stand round it
		for (int32 First = 0; First < Inside.Num();)
		{
			const int32 Holds = FMath::Clamp(Radius < 1.0 ? 1 : FMath::Max(int32(2.0 * UE_DOUBLE_PI * Radius / Room), 3), 1, Inside.Num() - First);
			Ring(TArrayView<int32>(Inside).Slice(First, Holds), Radius);
			First += Holds;
			Radius += Room;
		}
		const int32 Rings = FMath::DivideAndRoundUp(Fighters, WidestRow);
		for (int32 Index = 0, First = 0; Index < Rings; ++Index)
		{
			const int32 Holds = FMath::DivideAndRoundUp(Fighters - First, Rings - Index);
			Radius = FMath::Max(Radius + (Inside.IsEmpty() && Index == 0 ? 0.0 : Room * 0.2), Holds > 1 ? Room * 0.5 / FMath::Sin(UE_DOUBLE_PI / Holds) : 0.0);
			Ring(TArrayView<int32>(Ground).Slice(First, Holds), Radius);
			First += Holds;
			Radius += Room;
		}
		break;
	}
	default:
		Foot = Rows(Ground, Same(Wide), Centre);
		break;
	}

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
		Rows(Riders, Same(Across), Middle);
	}

	Rows(Air, Same(WideFor(FMath::Max(Air.Num(), 1))), Centre);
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
