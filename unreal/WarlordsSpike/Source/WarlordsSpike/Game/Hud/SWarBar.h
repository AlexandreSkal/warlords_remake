#pragma once

#include "CoreMinimal.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SLeafWidget.h"

/** A bar that is filled from the left; nothing below 0. */
class SWarBar : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SWarBar) : _Height(10.f) {}
		SLATE_ARGUMENT(float, Height)
		SLATE_ARGUMENT(TFunction<float()>, Part)
		SLATE_ARGUMENT(TFunction<FLinearColor(float)>, Colour)
	SLATE_END_ARGS()

	void Construct(const FArguments& Args)
	{
		Height = Args._Height;
		Part = Args._Part;
		Colour = Args._Colour;
		SetVisibility(EVisibility::HitTestInvisible);
	}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(20.0, Height); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Room, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const float Now = Part();
		if (Now >= 0.f)
		{
			const FVector2D Size = Room.GetLocalSize();
			const FSlateBrush* White = FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));
			const FVector2D Full((Size.X - 2.0) * FMath::Min(Now, 1.f), Size.Y - 2.0);
			const FSlateLayoutTransform Inside(FVector2D(1.0, 1.0));
			FSlateDrawElement::MakeBox(Out, Layer, Room.ToPaintGeometry(), White, ESlateDrawEffect::None, FLinearColor(0.002f, 0.002f, 0.002f, 0.9f));
			FSlateDrawElement::MakeBox(Out, Layer + 1, Room.ToPaintGeometry(Full, Inside), White, ESlateDrawEffect::None, Colour(Now));
			FSlateDrawElement::MakeBox(Out, Layer + 2, Room.ToPaintGeometry(FVector2D(Full.X, Full.Y * 0.45), Inside), White, ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, 0.14f)); // light from above
		}
		return Layer + 2;
	}

private:
	float Height = 10.f;
	TFunction<float()> Part;
	TFunction<FLinearColor(float)> Colour;
};
