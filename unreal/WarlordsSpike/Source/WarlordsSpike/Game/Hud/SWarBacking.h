#pragma once

#include "CoreMinimal.h"
#include "Engine/Texture2D.h"
#include "Game/Hud/WarScreenArt.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"

/** What is behind the words of a panel (T554): a box stretched around its middle, or a picture that fills it and is never squeezed. */
class SWarBacking : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SWarBacking) {}
		/** It may change what it shows, as in FWarScreenArt::Wear. */
		SLATE_ARGUMENT(const FSlateBrush*, Brush)
	SLATE_END_ARGS()

	void Construct(const FArguments& Args)
	{
		Brush = Args._Brush;
		SetVisibility(EVisibility::HitTestInvisible);
	}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; } // as large as what is in the panel

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Room, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		if (Brush->GetDrawType() != ESlateBrushDrawType::NoDrawType)
		{
			Shown = *Brush;
			if (Shown.GetDrawType() == ESlateBrushDrawType::Image)
			{
				const FBox2D Part = FWarScreenArt::Cover(FVector2D(Shown.GetImageSize()), Room.GetLocalSize());
				Shown.SetUVRegion(FBox2f(FVector2f(Part.Min), FVector2f(Part.Max)));
			}
			// Slate makes the edges of a box as wide as they are in its texture, which can be finer than the screen.
			const UTexture2D* Texture = Cast<UTexture2D>(Shown.GetResourceObject());
			const float Fine = Texture && Shown.GetDrawType() == ESlateBrushDrawType::Box ? Shown.GetImageSize().X / Texture->GetSizeX() : 1.f;
			FSlateDrawElement::MakeBox(Out, Layer, Room.ToPaintGeometry(Room.GetLocalSize() / Fine, FSlateLayoutTransform(Fine)), &Shown);
		}
		return Layer;
	}

private:
	const FSlateBrush* Brush = nullptr;
	mutable FSlateBrush Shown;
};
