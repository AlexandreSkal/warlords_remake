#include "Game/Hud/WarScreen.h"

#include "Game/WarTiming.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/Buildings/WarBuildingPlan.h"
#include "Game/Buildings/WarWalls.h"
#include "Game/Combat/WarCombat.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"
#include "AIController.h"
#include "NavigationPath.h"
#include "NavigationSystem.h"
#include "Navigation/PathFollowingComponent.h"
#include "RTSUnitMovement.h"
#include "GameFramework/Character.h"

// What AWarScreen draws over the world: hits, the building in hand, the
// rally point, how far the side converts, what is being converted and how much
// of it is done, how far those on the map shoot, and where orders lead.

namespace
{
	constexpr int32 Margin = 3;              // cells of grid shown around a building in hand
	constexpr float Lift = 8.f;              // cm above the ground

	const FLinearColor OwnHits(0.12f, 0.75f, 0.28f);
	const FLinearColor EnemyHits(0.85f, 0.1f, 0.06f);
	const FLinearColor NobodysHits(0.85f, 0.65f, 0.15f);

	constexpr double MarkLasts = 0.7;        // seconds
	constexpr double TrailEvery = 0.1;       // seconds between two looks at the orders
	constexpr float TrailStep = 250.f;       // cm between two points on the ground
	constexpr int32 MostTrails = 12;         // more would only cover the ground
	constexpr float RingStep = 130.f;        // cm between two points of a ring
	constexpr float RangeStep = 300.f;       // the same where there may be a ring for each of an army
	constexpr float TakenWider = 1.3f;       // a ring around what is converted, by its radius

	const FLinearColor OwnRange(0.25f, 0.85f, 1.f);
	const FLinearColor EnemyRange(1.f, 0.35f, 0.1f);
	constexpr float TrailShows = 0.5f;       // opacity: light

	FLinearColor ColourOf(EWarOrder Kind)
	{
		switch (Kind)
		{
		case EWarOrder::Attack:
		case EWarOrder::AttackMove: return FLinearColor(1.f, 0.12f, 0.06f);
		case EWarOrder::Convert:
		case EWarOrder::Work: return FLinearColor(1.f, 0.72f, 0.12f);
		case EWarOrder::Build:
		case EWarOrder::Repair: return FLinearColor(0.25f, 0.6f, 1.f);
		case EWarOrder::Cast: return FLinearColor(0.7f, 0.35f, 1.f);
		default: return FLinearColor(0.3f, 1.f, 0.35f);
		}
	}

	/** Shapes with opacity, which the lines of a canvas do not know; all in one batch. */
	struct FShapes
	{
		TArray<FCanvasUVTri> Triangles;

		void Add(const FVector2D& P, const FVector2D& Q, const FVector2D& R, const FLinearColor& Colour)
		{
			FCanvasUVTri& Made = Triangles.AddDefaulted_GetRef();
			Made.V0_Pos = P;
			Made.V1_Pos = Q;
			Made.V2_Pos = R;
			Made.V0_Color = Made.V1_Color = Made.V2_Color = Colour;
		}
		void Line(const FVector2D& P, const FVector2D& Q, double Width, const FLinearColor& Colour)
		{
			const FVector2D Aside = FVector2D(P.Y - Q.Y, Q.X - P.X).GetSafeNormal() * Width * 0.5;
			Add(P - Aside, Q - Aside, Q + Aside, Colour);
			Add(P - Aside, Q + Aside, P + Aside, Colour);
		}
		void Draw(UCanvas& Canvas) const
		{
			if (!Triangles.IsEmpty())
			{
				FCanvasTriangleItem Item(Triangles, GWhiteTexture);
				Item.BlendMode = SE_BLEND_Translucent;
				Canvas.DrawItem(Item);
			}
		}
	};

	/** A square on the ground, or on a wall, with an edge; Project puts a place on the canvas. */
	void Square(FShapes& Shapes, TFunctionRef<bool(const FVector&, FVector2D&)> Project, const FVector& Middle, const FVector2D& Half, const FLinearColor& Colour, double Edge, float Yaw = 0.f)
	{
		FVector2D Corners[4];
		for (int32 Index = 0; Index < 4; ++Index)
		{
			if (!Project(Middle + FRotator(0.f, Yaw, 0.f).RotateVector(FVector(Index == 0 || Index == 3 ? -Half.X : Half.X, Index < 2 ? -Half.Y : Half.Y, 0.0)), Corners[Index])) { return; }
		}
		Shapes.Add(Corners[0], Corners[1], Corners[2], Colour);
		Shapes.Add(Corners[0], Corners[2], Corners[3], Colour);
		for (int32 Index = 0; Index < 4; ++Index) { Shapes.Line(Corners[Index], Corners[(Index + 1) % 4], Edge, Colour.CopyWithNewOpacity(0.9f)); }
	}
}

bool AWarScreen::OnCanvas(const FVector& At, FVector2D& Out) const
{
	const FVector Seen = Canvas->Project(At, false);
	Out = FVector2D(Seen);
	return Seen.Z > 0.0;
}

void AWarScreen::DrawHUD()
{
	WAR_TIME(Bars);
	Super::DrawHUD();
	if (!Canvas || !Player())
	{
		return;
	}
	const float Scale = Canvas->SizeY / 1080.f;
	PaintRings(Scale);
	PaintRoutes(Scale);
	PaintMarks(Scale);
	PaintRally(Scale);
	PaintWallPlaces(Scale);
	InHand.Line.IsEmpty() ? PaintPlacing(Scale) : PaintLine(Scale);
	PaintBars(Scale);
	PaintConverting(Scale);
}

void AWarScreen::PaintBars(float Scale)
{
	const TSet<UWarBody*> Chosen(Selection());
	const auto Tile = [&](const FVector2D& At, const FVector2D& Size, const FLinearColor& Colour)
	{
		FCanvasTileItem Item(At, Size, Colour);
		Item.BlendMode = SE_BLEND_Opaque; // one batch for all of them
		Canvas->DrawItem(Item);
	};
	const UWarSight& Sight = *GetWorld()->GetSubsystem<UWarSight>();
	for (const UWarBody* Body : Match()->Bodies())
	{
		if (!IsValid(Body) || !Body->IsAlive() || !Body->IsOnMap() || !Sight.Sees(Side(), *Body) || Body->MaxHits <= 0.f || (Body->Hits >= Body->MaxHits && !bShowFull && !Chosen.Contains(Body)))
		{
			continue;
		}
		const bool bUnit = Body->IsA<UWarUnit>();
		FVector2D At;
		if (!OnCanvas(Body->Place() + FVector(0.f, 0.f, Body->GetOwner()->GetSimpleCollisionHalfHeight() + 40.f), At)
			|| At.X < 0.0 || At.Y < 0.0 || At.X > Canvas->SizeX || At.Y > Canvas->SizeY)
		{
			continue;
		}
		const FVector2D Size = FVector2D(bUnit ? 36.0 : 96.0, bUnit ? 5.0 : 8.0) * Scale;
		const FVector2D Corner(FMath::RoundToDouble(At.X - Size.X * 0.5), FMath::RoundToDouble(At.Y - Size.Y));
		Tile(Corner - FVector2D(1.0, 1.0), Size + FVector2D(2.0, 2.0), FLinearColor(0.01f, 0.005f, 0.f));
		const FLinearColor& Colour = Body->GetSide() == Side() ? OwnHits : Body->GetSide() == War::Neutral ? NobodysHits : EnemyHits;
		Tile(Corner, FVector2D(Size.X * FMath::Clamp(Body->Hits / Body->MaxHits, 0.f, 1.f), Size.Y), Colour);
	}
}

void AWarScreen::PaintConverting(float Scale)
{
	for (const UWarBody* Body : Match()->Bodies())
	{
		const FString Text = IsValid(Body) ? ConvertingText(*Body) : FString();
		FVector2D At;
		if (Text.IsEmpty() || !OnCanvas(Body->Place() + FVector(0.f, 0.f, Body->GetOwner()->GetSimpleCollisionHalfHeight() + 40.f), At))
		{
			continue;
		}
		// Above the bar of hits, in the colours of the rings on the ground: gold for the player's work, red for a rival's.
		const FLinearColor Colour = ColourOf(Body->GetSide() == Side() ? EWarOrder::Convert : EWarOrder::Attack);
		const FVector2D Size = FVector2D(64.0, 7.0) * Scale;
		const FVector2D Corner(FMath::RoundToDouble(At.X - Size.X * 0.5), FMath::RoundToDouble(At.Y - Size.Y - 12.0 * Scale));
		const auto Tile = [&](const FVector2D& From, const FVector2D& Wide, const FLinearColor& With)
		{
			FCanvasTileItem Item(From, Wide, With);
			Item.BlendMode = SE_BLEND_Opaque;
			Canvas->DrawItem(Item);
		};
		Tile(Corner - FVector2D(1.0, 1.0), Size + FVector2D(2.0, 2.0), FLinearColor(0.01f, 0.005f, 0.f));
		Tile(Corner, FVector2D(Size.X * FMath::Clamp(Body->Converting, 0.f, 1.f), Size.Y), Colour);
		FCanvasTextItem Words(FVector2D::ZeroVector, FText::FromString(Text), FWarScreenArt::Font(22.f * Scale, true), Colour);
		Words.Font = GEngine->GetSmallFont(); // the canvas draws nothing without one, though it takes the letters of ours
		Words.bCentreX = true;
		Words.bOutlined = true;
		Canvas->DrawItem(Words, FVector2D(FMath::RoundToDouble(At.X), Corner.Y - 28.0 * Scale));
	}
}

void AWarScreen::PaintPlacing(float Scale)
{
	if (!InHand.bThere)
	{
		return;
	}
	// The grid is that of the building and turns with it; its corners are counted from the one behind on its left.
	const FWarBuildingPlan& Plan = FWarBuildingPlan::Of(InHand.Type);
	const FIntPoint Before(Margin, Margin);
	const FIntPoint Cells = Before + Plan.Size + Before;
	const FVector2D Own = FVector2D(Plan.Size) * 0.5 + FVector2D(Before); // the middle of the building, in cells
	const int32 Wide = Cells.X + 1;
	const auto Spot = [&](int32 X, int32 Y) { return FVector2D(InHand.At) + War::Turned((FVector2D(X, Y) - Own) * War::BuildCell(), InHand.Turns); };
	if (Measured.Type != InHand.Type || Measured.Turns != InHand.Turns || !Measured.At.Equals(InHand.At))
	{
		Measured = InHand;
		Heights.Reset();
		for (int32 Index = 0; Index < Wide * (Cells.Y + 1); ++Index)
		{
			Heights.Add(Ground(FVector(Spot(Index % Wide, Index / Wide), InHand.At.Z)).Z + Lift);
		}
	}
	const auto Corner = [&](int32 X, int32 Y, FVector2D& Out) { return OnCanvas(FVector(Spot(X, Y), Heights[Y * Wide + X]), Out); };

	FShapes Shapes;
	const auto Line = [&](const FVector2D& P, const FVector2D& Q) { Shapes.Line(P, Q, 1.5 * Scale, FLinearColor(1.f, 1.f, 1.f, 0.2f)); };
	FVector2D A, B, C, D;
	for (int32 Y = 0; Y <= Cells.Y; ++Y)
	{
		for (int32 X = 0; X <= Cells.X; ++X)
		{
			if (X < Cells.X && Corner(X, Y, A) && Corner(X + 1, Y, B)) { Line(A, B); }
			if (Y < Cells.Y && Corner(X, Y, A) && Corner(X, Y + 1, B)) { Line(A, B); }
		}
	}
	const float Shade = HandModel ? 0.2f : 0.36f; // it lies over the model too
	const FLinearColor Fill = InHand.Why.IsEmpty() ? FLinearColor(0.1f, 0.9f, 0.2f, Shade) : FLinearColor(1.f, 0.08f, 0.04f, Shade);
	const auto Paint = [&](int32 X, int32 Y, const FLinearColor& Colour)
	{
		if (X >= 0 && Y >= 0 && X < Cells.X && Y < Cells.Y && Corner(X, Y, A) && Corner(X + 1, Y, B) && Corner(X + 1, Y + 1, C) && Corner(X, Y + 1, D))
		{
			Shapes.Add(A, B, C, Colour);
			Shapes.Add(A, C, D, Colour);
		}
	};
	for (const FVector2D& Cell : Plan.Cells)
	{
		const FVector2D At = Cell / War::BuildCell() + Own;
		Paint(FMath::FloorToInt32(At.X), FMath::FloorToInt32(At.Y), Fill);
	}
	Shapes.Draw(*Canvas);
}

void AWarScreen::PaintLine(float Scale)
{
	const auto On = [this](const FVector& At, FVector2D& Out) { return OnCanvas(At, Out); };
	const double Half = UWarWalls::Step() * 0.5;
	FShapes Shapes;
	for (int32 Index = 0; Index < InHand.Line.Num(); ++Index)
	{
		const FWarPlacing::FPiece& Each = InHand.Line[Index];
		// Between two in a straight line it is a section, turned and longer when it goes aslant.
		const auto Way = [&](int32 To) { return InHand.Line.IsValidIndex(To) && InHand.Line.IsValidIndex(To - 1) ? InHand.Line[To].At - InHand.Line[To - 1].At : FVector::ZeroVector; };
		const EWarWallShape Shape = UWarWalls::Between(FVector::ZeroVector, Way(Index));
		const bool bAslant = Way(Index).X != 0.0 && Way(Index).Y != 0.0 && Way(Index).Equals(Way(Index + 1), 1.0);
		const FLinearColor Colour = Each.bStands ? FLinearColor(1.f, 1.f, 1.f, 0.12f) : Each.bFree ? FLinearColor(0.1f, 0.9f, 0.2f, 0.36f) : FLinearColor(1.f, 0.08f, 0.04f, 0.36f);
		Square(Shapes, On, Ground(Each.At) + FVector(0.f, 0.f, Lift), bAslant ? FVector2D(Half * 0.8, UWarWalls::LengthOf(Shape) * 0.5 - 6.0) : FVector2D(Half - 6.0), Colour, 2.0 * Scale, bAslant ? UWarWalls::YawOf(Shape) : 0.f);
	}
	Shapes.Draw(*Canvas);
}

void AWarScreen::PaintWallPlaces(float Scale)
{
	const auto On = [this](const FVector& At, FVector2D& Out) { return OnCanvas(At, Out); };
	FShapes Shapes;
	for (const FWarWallPlace& Each : OnWall)
	{
		const double Half = UWarWalls::Step() * 0.5, Long = UWarWalls::LengthOf(Each.Shape) * 0.5 * FMath::Max(Each.Pieces.Num(), 1) - 12.0, Wide = Half * 0.8;
		Square(Shapes, On, Each.At + FVector(0.f, 0.f, Lift), FVector2D(Wide, Long),
			Each.Unit ? FLinearColor(1.f, 0.08f, 0.04f, 0.4f) : FLinearColor(0.1f, 0.9f, 0.2f, 0.4f), 2.5 * Scale, UWarWalls::YawOf(Each.Shape));
	}
	Shapes.Draw(*Canvas);
}

void AWarScreen::PaintRally(float Scale)
{
	const TArray<UWarBody*> Chosen = Selection();
	const UWarBuilding* Building = WarHud::Building(Side(), Chosen);
	FVector2D From, To;
	if (!Building || !Building->bHasRally || !OnCanvas(Building->Place(), From) || !OnCanvas(Building->Rally, To))
	{
		return;
	}
	const FLinearColor Colour(1.f, 0.85f, 0.35f, 0.9f);
	DrawLine(From.X, From.Y, To.X, To.Y, Colour.CopyWithNewOpacity(0.5f), 2.f * Scale);
	DrawLine(To.X, To.Y, To.X, To.Y - 34.f * Scale, Colour, 3.f * Scale); // a flag
	DrawRect(Colour, To.X, To.Y - 34.f * Scale, 20.f * Scale, 12.f * Scale);
}

TArray<FVector> AWarScreen::OnGround(const TArray<FVector>& Points) const
{
	TArray<FVector> Made;
	const auto Add = [&](const FVector& At) { Made.Add(Ground(At) + FVector(0.f, 0.f, Lift)); };
	for (int32 Index = 0; Index < Points.Num(); ++Index)
	{
		if (Index > 0)
		{
			const int32 Parts = FMath::CeilToInt32(FVector::Dist2D(Points[Index - 1], Points[Index]) / TrailStep);
			for (int32 Part = 1; Part < Parts; ++Part)
			{
				Add(FMath::Lerp(Points[Index - 1], Points[Index], double(Part) / Parts));
			}
		}
		Add(Points[Index]);
	}
	return Made;
}

TArray<FVector> AWarScreen::Way(const UWarUnit& Unit, const FVector& From, const FVector& To) const
{
	const UNavigationPath* Path = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld())
		? UNavigationSystemV1::FindPathToLocationSynchronously(GetWorld(), From, To, Unit.GetOwner()) : nullptr;
	return OnGround(Path && Path->PathPoints.Num() > 1 ? Path->PathPoints : TArray<FVector>{From, To});
}

TArray<FVector> AWarScreen::WayNow(const UWarUnit& Unit, const FVector& To) const
{
	const ACharacter* Body = Unit.Character();
	const URTSUnitMovement* Army = GetWorld()->GetSubsystem<URTSUnitMovement>();
	if (TArray<FVector> Ahead; Body && Army && Army->Way(*Body, Ahead))
	{
		Ahead.Insert(Unit.Place(), 0);
		return OnGround(Ahead);
	}
	const AAIController* Controller = Body ? Cast<AAIController>(Body->GetController()) : nullptr;
	const UPathFollowingComponent* Following = Controller ? Controller->GetPathFollowingComponent() : nullptr;
	const FNavPathSharedPtr Path = Following && Following->GetStatus() == EPathFollowingStatus::Moving ? Following->GetPath() : nullptr;
	if (!Path.IsValid() || !Path->IsValid())
	{
		return Way(Unit, Unit.Place(), To);
	}
	TArray<FVector> Points = {Unit.Place()};
	const TArray<FNavPathPoint>& All = Path->GetPathPoints();
	for (int32 Index = FMath::Max(int32(Following->GetNextPathIndex()), 1); Index < All.Num(); ++Index)
	{
		Points.Add(All[Index].Location);
	}
	return OnGround(Points);
}

void AWarScreen::PaintRoutes(float Scale)
{
	if (!Player()->IsInputKeyDown(EKeys::LeftShift) && !Player()->IsInputKeyDown(EKeys::RightShift))
	{
		Trails.Reset();
		Ways.Reset();
		TrailsAt = 0.0;
		return;
	}
	const double Now = GetWorld()->GetRealTimeSeconds();
	if (Now >= TrailsAt)
	{
		TrailsAt = Now + TrailEvery;
		Trails.Reset();
		for (const FWarRoute& Route : WarHud::Routes(*Match(), Player()->SelectedUnits()))
		{
			if (Trails.Num() == MostTrails)
			{
				break;
			}
			FTrail& Trail = Trails.AddDefaulted_GetRef();
			FVector From = Route.Unit->Place();
			for (const FWarStop& Stop : Route.Stops)
			{
				if (FVector::Dist2D(From, Stop.Stand) > 50.f)
				{
					// Who walks to convert stops before the end of his path.
					if (&Stop == &Route.Stops[0] && Stop.Kind != EWarOrder::Convert)
					{
						Trail.Points = WayNow(*Route.Unit, Stop.Stand);
					}
					else
					{
						const TPair<FIntVector, FIntVector> Key(FIntVector(From / 50.0), FIntVector(Stop.Stand / 50.0));
						const TArray<FVector>* Known = Ways.Find(Key);
						Trail.Points.Append(Known ? *Known : Ways.Add(Key, Way(*Route.Unit, From, Stop.Stand)));
					}
				}
				From = Stop.Stand;
				FWarStop& Shown = Trail.Stops.Add_GetRef(Stop);
				Shown.Place = Ground(Stop.Place) + FVector(0.f, 0.f, Lift);
			}
		}
	}
	FShapes Shapes;
	const double Dash = 9.0 * Scale, Period = 16.0 * Scale;
	for (const FTrail& Trail : Trails)
	{
		// From the end backwards, so that the dashes lie still while the unit walks.
		double Gone = 0.0;
		for (int32 Index = Trail.Points.Num() - 1; Index > 0; --Index)
		{
			FVector2D From, To;
			if (!OnCanvas(Trail.Points[Index], From) || !OnCanvas(Trail.Points[Index - 1], To))
			{
				continue;
			}
			const double Long = FVector2D::Distance(From, To);
			const FVector2D Ahead = (To - From).GetSafeNormal();
			const bool bSeen = FBox2D(FVector2D::ZeroVector, FVector2D(Canvas->SizeX, Canvas->SizeY)).Intersect(FBox2D(FVector2D::Min(From, To), FVector2D::Max(From, To)));
			for (double At = -FMath::Fmod(Gone, Period); bSeen && At < Long; At += Period)
			{
				const double Begin = FMath::Max(At, 0.0), End = FMath::Min(At + Dash, Long);
				if (End > Begin)
				{
					Shapes.Line(From + Ahead * Begin, From + Ahead * End, 2.0 * Scale, FLinearColor(1.f, 0.95f, 0.75f, TrailShows));
				}
			}
			Gone += Long;
		}
		for (const FWarStop& Stop : Trail.Stops)
		{
			FVector2D At;
			if (OnCanvas(Stop.Place, At))
			{
				const auto Diamond = [&](double Size, const FLinearColor& Colour)
				{
					const FVector2D Wide(Size * Scale, 0.0), High(0.0, Size * 0.65 * Scale);
					Shapes.Add(At - Wide, At - High, At + Wide, Colour);
					Shapes.Add(At - Wide, At + Wide, At + High, Colour);
				};
				Diamond(9.0, FLinearColor(0.f, 0.f, 0.f, 0.6f));
				Diamond(6.5, ColourOf(Stop.Kind).CopyWithNewOpacity(0.9f));
			}
		}
	}
	Shapes.Draw(*Canvas);
}

void AWarScreen::PaintRings(float Scale)
{
	const double Now = GetWorld()->GetRealTimeSeconds();
	// Dark under the colour, to be seen on snow and on grass.
	FShapes Dark, Bright;
	enum EKind { Converts, Shoots, ShootsLeast, IsTaken };
	// Full: which part of it, from the far side on, is strong; the rest is faint.
	const auto Ring = [&](UWarBody& Body, EKind Kind, float Wide, float Step, float Thick, const FLinearColor& Colour, float Full)
	{
		const int32 Sides = FMath::Clamp(FMath::CeilToInt32(2.f * UE_PI * Wide / Step), 32, 256);
		const FVector Middle = Body.Place();
		const auto At = [&](int32 Side)
		{
			const double Turn = 2.0 * UE_DOUBLE_PI * Side / Sides;
			return FVector(Middle.X + Wide * FMath::Cos(Turn), Middle.Y + Wide * FMath::Sin(Turn), Middle.Z);
		};
		// The ring goes with its body every frame; the ground under it is looked at less often, for that is dear.
		FRing& Under = Rings.FindOrAdd({&Body, Kind});
		Under.Seen = GFrameCounter;
		if (Under.Heights.Num() != Sides || Wide != Under.Wide || (Now >= Under.Next && !Middle.Equals(Under.At, 1.0)))
		{
			Under.Next = Now + TrailEvery;
			Under.At = Middle;
			Under.Wide = Wide;
			Under.Heights.Reset();
			for (int32 Side = 0; Side < Sides; ++Side)
			{
				Under.Heights.Add(Ground(At(Side)).Z + Lift);
			}
		}
		const auto Seen = [&](int32 Side, FVector2D& Out)
		{
			const FVector Place = At(Side);
			return OnCanvas(FVector(Place.X, Place.Y, Under.Heights[Side % Sides]), Out);
		};
		FVector2D Last, Next;
		bool bLast = Seen(0, Last);
		for (int32 Side = 1; Side <= Sides; ++Side)
		{
			const bool bNext = Seen(Side, Next);
			if (bLast && bNext)
			{
				const bool bFull = Side <= Full * Sides;
				Dark.Line(Last, Next, 2.0 * Thick * Scale, FLinearColor(0.f, 0.f, 0.f, 0.35f));
				Bright.Line(Last, Next, Thick * Scale, Colour.CopyWithNewOpacity(bFull ? 0.9f : 0.5f));
			}
			Last = Next;
			bLast = bNext;
		}
	};
	for (const TWeakObjectPtr<UWarBody>& Each : Converters)
	{
		if (const float Wide = Each.IsValid() ? ShownRadius(*Each) : 0.f; Wide > 0.f)
		{
			Ring(*Each, Converts, Wide, RingStep, 2.5f, ColourOf(EWarOrder::Convert), 1.f);
		}
	}
	for (const TPair<TWeakObjectPtr<UWarBody>, FVector2f>& Each : Shots)
	{
		UWarBody* Body = Each.Key.Get();
		if (!Body || ShownRange(*Body) <= 0.f)
		{
			continue;
		}
		const FLinearColor Colour = Body->GetSide() == Side() ? OwnRange : EnemyRange;
		Ring(*Body, Shoots, Each.Value.Y, RangeStep, 2.5f, Colour, 1.f);
		if (Each.Value.X > 0.f)
		{
			Ring(*Body, ShootsLeast, Each.Value.X, RangeStep, 1.5f, Colour, 0.f);
		}
	}
	for (const TPair<TWeakObjectPtr<UWarBody>, TArray<TWeakObjectPtr<UWarBody>>>& Each : Taken)
	{
		UWarBody* Body = Each.Key.Get();
		const float Part = Body ? TakenPart(*Body) : -1.f;
		if (Part >= 0.f)
		{
			// Mine is the work of this side, unless a rival is farther on.
			const bool bMine = !Each.Value.ContainsByPredicate([&](const TWeakObjectPtr<UWarBody>& By) { return By.IsValid() && By->GetSide() != Side() && By->Converting >= Part; });
			Ring(*Body, IsTaken, FMath::Max(UWarCombat::Reach(*Body), Body->Radius() * TakenWider), RingStep, 5.f, ColourOf(bMine ? EWarOrder::Convert : EWarOrder::Attack), Part);
		}
	}
	for (auto Each = Rings.CreateIterator(); Each; ++Each)
	{
		if (Each.Value().Seen != GFrameCounter)
		{
			Each.RemoveCurrent();
		}
	}
	Dark.Draw(*Canvas);
	Bright.Draw(*Canvas);
}

void AWarScreen::PaintMarks(float Scale)
{
	const double Now = GetWorld()->GetRealTimeSeconds();
	Marks.RemoveAll([&](const FMark& Each) { return Now - Each.At > MarkLasts; });
	FShapes Shapes;
	for (const FMark& Mark : Marks)
	{
		const float Part = (Now - Mark.At) / MarkLasts;
		const UWarBody* Target = Mark.Target.Get();
		const FVector Middle = IsValid(Target) ? Target->Place() : Mark.Place;
		const float Small = IsValid(Target) ? Target->Radius() + 20.f : 25.f;
		const float Wide = Small + 90.f * FMath::Square(1.f - Part);
		const FVector Base = Ground(Middle) + FVector(0.f, 0.f, Lift);
		const FLinearColor Colour = ColourOf(Mark.Kind).CopyWithNewOpacity(FMath::Min(1.f, (1.f - Part) * 2.f) * 0.9f);
		constexpr int32 Sides = 24;
		FVector2D Last, Next;
		bool bLast = OnCanvas(Base + FVector(Wide, 0.f, 0.f), Last);
		for (int32 Index = 1; Index <= Sides; ++Index)
		{
			const float Turn = 2.f * UE_PI * Index / Sides;
			const bool bNext = OnCanvas(Base + FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.f) * Wide, Next);
			if (bLast && bNext)
			{
				Shapes.Line(Last, Next, 3.0 * Scale, Colour);
			}
			Last = Next;
			bLast = bNext;
		}
	}
	Shapes.Draw(*Canvas);
}
