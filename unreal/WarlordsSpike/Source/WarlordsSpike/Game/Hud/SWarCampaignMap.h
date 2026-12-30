#pragma once

#include "CoreMinimal.h"
#include "Styling/SlateBrush.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SLeafWidget.h"

class UTexture2D;
class UWarCampaign;
struct FSlateFontInfo;

/**
 * The map of Etheria (T644, T659) as the Hub shows it at /world/provinces: the land, borders, castles, the banner of who
 * holds a province, stars on what can be attacked and a turning sword over the chosen one. The wheel zooms, a drag
 * moves, a click chooses. Its pictures (content/world/etheria/) are read when it is first drawn.
 */
class SWarCampaignMap : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SWarCampaignMap) {}
		SLATE_ARGUMENT(UWarCampaign*, Campaign)
	SLATE_END_ARGS()

	void Construct(const FArguments& Args);

	/** The middle of a province on the desktop; false when it is out of view. */
	bool Find(const FString& Province, FVector2D& At) const;
	/** The banner of a race; empty until the map was drawn. */
	const FSlateBrush* Banner(const FString& Race) const;

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
	virtual void Tick(const FGeometry& Room, const double Now, const float Delta) override;
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Room, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
	virtual FReply OnMouseButtonDown(const FGeometry& Room, const FPointerEvent& Event) override;
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& Room, const FPointerEvent& Event) override { return OnMouseButtonDown(Room, Event); }
	virtual FReply OnMouseButtonUp(const FGeometry& Room, const FPointerEvent& Event) override;
	virtual FReply OnMouseMove(const FGeometry& Room, const FPointerEvent& Event) override;
	virtual FReply OnMouseWheel(const FGeometry& Room, const FPointerEvent& Event) override;
	virtual void OnMouseLeave(const FPointerEvent& Event) override;

private:
	void Load();
	const FSlateBrush* Picture(const FString& Name) const;
	/** Colours the provinces by who holds them, in a picture over the land. */
	void Tint();

	UWarCampaign* Campaign = nullptr; // it lives as long as the world whose screen has this
	TMap<FString, TSharedPtr<FSlateBrush>> Pictures;
	TArray<TStrongObjectPtr<UTexture2D>> Kept;
	/** The number of the province in each point of regions.png, 255 for none. */
	TArray<uint8> Regions;
	FIntPoint RegionsSize = FIntPoint::ZeroValue;
	TSharedPtr<FSlateBrush> Colours;
	TStrongObjectPtr<UTexture2D> Painted;
	int32 Seen = -1;
	int32 Over = INDEX_NONE;
	FVector2D Last = FVector2D::ZeroVector;
	double Dragged = 0.0;
	bool bLoaded = false;
};
