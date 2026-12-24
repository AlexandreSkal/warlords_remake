#include "Game/Hud/WarScreen.h"

#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Game/Buildings/WarBuilding.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"

// What AWarScreen draws over the world: hits, the building in hand, the rally point.

namespace
{
	constexpr int32 Margin = 3;              // cells of grid shown around a building in hand
	constexpr float Lift = 8.f;              // cm above the ground

	const FLinearColor OwnHits(0.12f, 0.75f, 0.28f);
	const FLinearColor EnemyHits(0.85f, 0.1f, 0.06f);
	const FLinearColor NobodysHits(0.85f, 0.65f, 0.15f);
}

bool AWarScreen::OnCanvas(const FVector& At, FVector2D& Out) const
{
	const FVector Seen = Canvas->Project(At, false);
	Out = FVector2D(Seen);
	return Seen.Z > 0.0;
}

void AWarScreen::DrawHUD()
{
	Super::DrawHUD();
	if (!Canvas || !Player())
	{
		return;
	}
	const float Scale = Canvas->SizeY / 1080.f;
	PaintRally(Scale);
	PaintPlacing(Scale);
	PaintBars(Scale);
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
	for (const UWarBody* Body : Match()->Bodies())
	{
		if (!IsValid(Body) || !Body->IsAlive() || Body->MaxHits <= 0.f || (Body->Hits >= Body->MaxHits && !bShowFull && !Chosen.Contains(Body)))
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

void AWarScreen::PaintPlacing(float Scale)
{
	const FWarBuildingType* Type = InHand.bThere ? FWarCatalog::Get().Building(InHand.Type) : nullptr;
	if (!Type)
	{
		return;
	}
	const bool bSideways = InHand.Turns % 2 == 1;
	const FIntPoint Cells = FIntPoint(bSideways ? Type->Footprint.Y : Type->Footprint.X, bSideways ? Type->Footprint.X : Type->Footprint.Y) + FIntPoint(Margin * 2, Margin * 2);
	const FVector2D From = FVector2D(InHand.At) - FVector2D(Cells) * War::Cell * 0.5;
	const int32 Wide = Cells.X + 1;
	if (Measured.Type != InHand.Type || Measured.Turns != InHand.Turns || !Measured.At.Equals(InHand.At))
	{
		Measured = InHand;
		Heights.Reset();
		for (int32 Index = 0; Index < Wide * (Cells.Y + 1); ++Index)
		{
			Heights.Add(Ground(FVector(From.X + Index % Wide * War::Cell, From.Y + Index / Wide * War::Cell, InHand.At.Z)).Z + Lift);
		}
	}
	const auto Corner = [&](int32 X, int32 Y, FVector2D& Out)
	{
		return OnCanvas(FVector(From.X + X * War::Cell, From.Y + Y * War::Cell, Heights[Y * Wide + X]), Out);
	};

	// All in triangles: the lines of a canvas know no opacity.
	TArray<FCanvasUVTri> Triangles;
	const auto Add = [&](const FVector2D& P, const FVector2D& Q, const FVector2D& R, const FLinearColor& Colour)
	{
		FCanvasUVTri& Made = Triangles.AddDefaulted_GetRef();
		Made.V0_Pos = P;
		Made.V1_Pos = Q;
		Made.V2_Pos = R;
		Made.V0_Color = Made.V1_Color = Made.V2_Color = Colour;
	};
	const auto Line = [&](const FVector2D& P, const FVector2D& Q)
	{
		const FLinearColor Colour(1.f, 1.f, 1.f, 0.2f);
		const FVector2D Aside = FVector2D(P.Y - Q.Y, Q.X - P.X).GetSafeNormal() * 0.75 * Scale;
		Add(P - Aside, Q - Aside, Q + Aside, Colour);
		Add(P - Aside, Q + Aside, P + Aside, Colour);
	};
	FVector2D A, B, C, D;
	for (int32 Y = 0; Y <= Cells.Y; ++Y)
	{
		for (int32 X = 0; X <= Cells.X; ++X)
		{
			if (X < Cells.X && Corner(X, Y, A) && Corner(X + 1, Y, B)) { Line(A, B); }
			if (Y < Cells.Y && Corner(X, Y, A) && Corner(X, Y + 1, B)) { Line(A, B); }
		}
	}
	const FLinearColor Fill = InHand.Why.IsEmpty() ? FLinearColor(0.1f, 0.9f, 0.2f, 0.36f) : FLinearColor(1.f, 0.08f, 0.04f, 0.36f);
	for (const FVector2D& Cell : WarHud::Cells(*Type, InHand.Turns))
	{
		const FVector2D At = (Cell + FVector2D(InHand.At) - From) / War::Cell;
		const int32 X = FMath::FloorToInt32(At.X), Y = FMath::FloorToInt32(At.Y);
		if (X >= 0 && Y >= 0 && X < Cells.X && Y < Cells.Y && Corner(X, Y, A) && Corner(X + 1, Y, B) && Corner(X + 1, Y + 1, C) && Corner(X, Y + 1, D))
		{
			Add(A, B, C, Fill);
			Add(A, C, D, Fill);
		}
	}
	if (!Triangles.IsEmpty())
	{
		FCanvasTriangleItem Item(Triangles, GWhiteTexture);
		Item.BlendMode = SE_BLEND_Translucent;
		Canvas->DrawItem(Item);
	}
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
