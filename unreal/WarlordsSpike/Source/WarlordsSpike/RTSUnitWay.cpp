#include "RTSUnitWay.h"

#include "Algo/Reverse.h"
#include "Game/WarTiming.h"

namespace
{
	constexpr double Cut = 2.0; // cm a straight way may cut a corner: less than the gap the askers leave, or their own way looks closed

	/** One search over the cells around Ask.From. bAsksGround: each step asks for the ground as well, which costs far more. */
	bool Search(const RTSUnitWay::FAsk& Ask, TConstArrayView<RTSUnitWay::FClosed> Closed, bool bAsksGround, TArray<FVector2D>& Points, int32& End)
	{
		const int32 Half = FMath::Max(1, FMath::CeilToInt32(Ask.Far / Ask.Cell)), Wide = 2 * Half + 1;
		const auto Place = [&](int32 Index) { return Ask.From + FVector2D(Index % Wide - Half, Index / Wide - Half) * Ask.Cell; };
		TBitArray<> Shut(false, Wide * Wide);
		TArray<int16> Wanted;
		Wanted.Init(INDEX_NONE, Wide * Wide);
		const auto Each = [&](const FVector2D& At, double Out, TFunctionRef<void(int32, double)> Do)
		{
			const FVector2D Middle = (At - Ask.From) / Ask.Cell + FVector2D(Half, Half);
			const double Reach = Out / Ask.Cell;
			for (int32 Y = FMath::Max(0, FMath::CeilToInt32(Middle.Y - Reach)); Y <= FMath::Min(Wide - 1, FMath::FloorToInt32(Middle.Y + Reach)); ++Y)
			{
				for (int32 X = FMath::Max(0, FMath::CeilToInt32(Middle.X - Reach)); X <= FMath::Min(Wide - 1, FMath::FloorToInt32(Middle.X + Reach)); ++X)
				{
					if (const double Apart = FVector2D::Distance(FVector2D(X, Y), Middle) * Ask.Cell; Apart < Out)
					{
						Do(Y * Wide + X, Apart);
					}
				}
			}
		};
		for (int32 Index = 0; Index < Ask.Ends.Num(); ++Index)
		{
			Each(Ask.Ends[Index].At, Ask.Ends[Index].Out, [&](int32 Cell, double Apart)
			{
				if (Apart >= Ask.Ends[Index].In) { Wanted[Cell] = int16(Index); }
			});
		}
		for (const RTSUnitWay::FClosed& Body : Closed)
		{
			Each(Body.At, Body.Out, [&](int32 Cell, double) { Shut[Cell] = true; });
		}

		struct FStep { float Long; int32 Cell; bool operator<(const FStep& Other) const { return Long < Other.Long || (Long == Other.Long && Cell < Other.Cell); } };
		TArray<FStep> Open;
		TArray<float> Best;
		Best.Init(MAX_flt, Wide * Wide);
		TArray<int32> Came;
		Came.Init(INDEX_NONE, Wide * Wide);
		const int32 First = Half * Wide + Half;
		Best[First] = 0.f;
		Open.HeapPush({0.f, First});
		int32 Last = INDEX_NONE, Asked = 0;
		while (!Open.IsEmpty())
		{
			FStep Now;
			Open.HeapPop(Now, EAllowShrinking::No);
			if (Now.Long > Best[Now.Cell]) { continue; }
			if (Wanted[Now.Cell] != INDEX_NONE)
			{
				Last = Now.Cell;
				break;
			}
			const int32 X = Now.Cell % Wide, Y = Now.Cell / Wide;
			for (int32 Turn = 0; Turn < 8; ++Turn)
			{
				static constexpr int32 Xs[] = {1, 0, -1, 0, 1, -1, -1, 1}, Ys[] = {0, 1, 0, -1, 1, 1, -1, -1};
				const int32 NextX = X + Xs[Turn], NextY = Y + Ys[Turn], Next = NextY * Wide + NextX;
				if (NextX < 0 || NextY < 0 || NextX >= Wide || NextY >= Wide || Shut[Next]) { continue; }
				const float Long = Now.Long + (Turn < 4 ? 1.f : UE_SQRT_2);
				if (Long >= Best[Next]) { continue; }
				if (bAsksGround)
				{
					if (++Asked > Ask.MostGround) { return false; }
					if (!Ask.Ground(Place(Now.Cell), Place(Next))) { continue; }
				}
				Best[Next] = Long;
				Came[Next] = Now.Cell;
				Open.HeapPush({Long, Next});
			}
		}
		if (Last == INDEX_NONE) { return false; }
		End = Wanted[Last];

		// Straight from corner to corner: on to the farthest place it sees.
		TArray<FVector2D> Cells;
		for (int32 Cell = Last; Cell != INDEX_NONE; Cell = Came[Cell]) { Cells.Add(Place(Cell)); }
		Algo::Reverse(Cells);
		Points = {Cells[0]};
		for (int32 At = 0; At < Cells.Num() - 1;)
		{
			int32 Next = Cells.Num() - 1;
			while (Next > At + 1 && !(RTSUnitWay::IsClear(Closed, Cells[At], Cells[Next], FMath::Min(Ask.Cell * 0.2, Cut)) && (!bAsksGround || Ask.Ground(Cells[At], Cells[Next])))) { --Next; }
			Points.Add(Cells[Next]);
			At = Next;
		}
		return true;
	}
}

bool RTSUnitWay::IsClear(TConstArrayView<FClosed> Closed, const FVector2D& From, const FVector2D& To, double Slack)
{
	return !Closed.ContainsByPredicate([&](const FClosed& Body)
	{
		return FVector2D::DistSquared(FMath::ClosestPointOnSegment2D(Body.At, From, To), Body.At) < FMath::Square(FMath::Max(Body.Out - Slack, 0.0));
	});
}

RTSUnitWay::EFound RTSUnitWay::Find(const FAsk& Ask, TArray<FVector2D>& Points, int32& End)
{
	WAR_TIME(WayRound);
	// One pressed into another gets out of him first.
	TArray<FClosed> Closed = Ask.Closed;
	for (FClosed& Body : Closed)
	{
		Body.Out = FMath::Min(Body.Out, FVector2D::Distance(Body.At, Ask.From) - 1.0);
	}
	if (!Search(Ask, Closed, false, Points, End)) { return EFound::Nothing; }
	const auto Walkable = [&]
	{
		for (int32 Index = 1; Ask.Ground && Index < Points.Num(); ++Index)
		{
			if (!Ask.Ground(Points[Index - 1], Points[Index])) { return false; }
		}
		return true;
	};
	return Walkable() || Search(Ask, Closed, true, Points, End) ? EFound::Way : EFound::Ground;
}
