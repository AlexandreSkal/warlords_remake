#pragma once

#include "CoreMinimal.h"
#include "Styling/SlateBrush.h"
#include "Styling/SlateTypes.h"

class UTexture2D;
class UWorld;
struct FWarMapView;

/**
 * The look of the Classic UI: the pictures of content/ui/art (drawn by
 * content/ui/make_ui_art.py), its colours, and the places of content/ui/layout.json.
 */
struct FWarScreenArt
{
	/** Pictures receives the textures, for the caller to keep alive. */
	static TSharedRef<FWarScreenArt> Load(TArray<TObjectPtr<UTexture2D>>& Pictures);
	/** The places of the layout at 1920 x 1080, by region. */
	static TMap<FName, FBox2D> ReadLayout(const FString& File);
	/** Where a region holds on when the screen is wider: 0 left, 0.5 the middle, 1 right. */
	static double Anchor(const FBox2D& Region);
	/** One picture of the ground from above, without the bodies; null when nothing can be drawn. */
	static UTexture2D* TakeMap(UWorld& World, const FWarMapView& View);

	/** A picture as it is; an empty brush when it is missing, which the log tells. */
	const FSlateBrush* Picture(FName Name) const;
	/** The same stretched around its middle. */
	const FSlateBrush* Box(FName Name) const { return Picture(FName(Name.ToString() + TEXT("-box"))); }
	/** The picture of a unit or a building (content/ui/pictures, from its 3D model); null when it has none: show its initials. */
	const FSlateBrush* Face(FName Type) const;
	FBox2D Region(FName Name) const { return Regions.FindRef(Name); }

	FButtonStyle Round;
	FButtonStyle Plain;
	FButtonStyle Card;
	FButtonStyle Bare;

	static FSlateFontInfo Font(float Pixels, bool bBold = false);
	/** A colour for the initials of a type, always the same one. */
	static FLinearColor OfType(FName Type);

	static const FLinearColor Gold, Pale, Dim, Red, Ink, Green;

private:
	void Add(FName Name, UTexture2D* Texture, float Margin);

	TMap<FName, TSharedPtr<FSlateBrush>> Brushes;
	TMap<FName, TSharedPtr<FSlateBrush>> Faces;
	TMap<FName, FBox2D> Regions;
};
