#pragma once

#include "CoreMinimal.h"
#include "Styling/SlateBrush.h"
#include "Styling/SlateTypes.h"

class UTexture2D;
struct FImage;
class UWorld;
struct FWarMapView;

/**
 * The look of the match (T543, the design ui/match-hud VE02): the pictures of content/ui/art (drawn by
 * content/ui/make_ui_art.py), its colours, and the places of content/ui/layout.json. The panels can wear the
 * pictures of a civilization (T554): content/ui/art/panels/<race>, made by content/ui/make_panel_art.py.
 */
struct FWarScreenArt
{
	/** Pictures receives the textures, for the caller to keep alive. */
	static TSharedRef<FWarScreenArt> Load(TArray<TObjectPtr<UTexture2D>>& Pictures);
	/** A picture with its smaller versions, so that it does not break up in a small place; null when it cannot be read. CutOut: told whether its first corner is empty. */
	static UTexture2D* ReadShrinking(const FString& File, bool* CutOut = nullptr);
	/** The two halves of it: the picture and its smaller versions, down to Least pixels, on any thread; and the texture of them, on that of the game. Clamp: its edge takes no colour from the other side. */
	static TArray<FImage> ReadSizes(const FString& File, int32 Least = 8);
	static UTexture2D* MakeTexture(const TArray<FImage>& Sizes, bool bClamp = false);
	/** The places of the layout at 1920 x 1080, by region. */
	static TMap<FName, FBox2D> ReadLayout(const FString& File);
	/** Where a region holds on when the screen is wider: 0 left, 0.5 the middle, 1 right. */
	static double Anchor(const FBox2D& Region);
	/** One picture of the ground from above, without the bodies; null when nothing can be drawn. */
	static UTexture2D* TakeMap(UWorld& World, const FWarMapView& View);
	/** The part of a picture that fills a room without being squeezed, in parts of its width and height; it holds on to its top right. */
	static FBox2D Cover(const FVector2D& Picture, const FVector2D& Room);

	/**
	 * The panels look as those of a race, on the spot: every brush stays where it is and changes what it shows. What the
	 * race has no picture for is plain. Pictures: as in Load.
	 */
	void Wear(FName Race, TArray<TObjectPtr<UTexture2D>>& Pictures);
	FName Wears() const { return Worn; }
	/** The hero whom the pictures hero and body show: that of the race it wears, or the Dwarf, who stands in for a race without its own (T607). */
	bool IsHero(FName Type) const { return Type == Hero; }
	/** Its pages open under a frieze, with their tabs in the middle and the open one on a bright plate; without it, a strip. */
	bool HasFrieze() const { return bFrieze; }

	/** A picture as it is; an empty brush when it is missing, which the log tells. */
	const FSlateBrush* Picture(FName Name) const;
	/** The same stretched around its middle. */
	const FSlateBrush* Box(FName Name) const { return Picture(FName(Name.ToString() + TEXT("-box"))); }
	/** The picture of a unit or a building (content/ui/pictures, from its 3D model), or race/upgrade (a drawing, T553); null when it has none: show its initials. */
	const FSlateBrush* Face(FName Type) const;
	/** A painting with its own place behind (T587) covers its card, under the name too; a 3D model, cut out, stands above it. */
	bool Covers(const FSlateBrush* Face) const { return Paintings.Contains(Face); }
	/** The outermost strip of a painting, to go on with where a card is wider than it. Side: 0 left, 1 right. */
	const FSlateBrush* Strip(const FSlateBrush* Face, int32 Side) const { const auto* Found = Paintings.Find(Face); return Found ? (*Found)[Side].Get() : nullptr; }
	FBox2D Region(FName Name) const { return Regions.FindRef(Name); }

	/** An order. */
	FButtonStyle Command;
	/** A button with words. */
	FButtonStyle Plain;
	/** A card or a picture that can be clicked. */
	FButtonStyle Card;
	/** Nothing but what is in it. */
	FButtonStyle Bare;

	/** The letters of content/ui/fonts. */
	static FSlateFontInfo Font(float Pixels, bool bBold = false);
	/** Small capitals, for names. */
	static FSlateFontInfo Title(float Pixels);
	/** Without the dark line around them, for words on a bright plate. */
	static FSlateFontInfo Clean(FSlateFontInfo Letters);
	/** A colour for the initials of a type, always the same one. */
	static FLinearColor OfType(FName Type);

	static const FLinearColor Gold, Pale, Dim, Number, OnBrass, Red, Ember, Ink, Green, Blue, Brass;

private:
	void Add(FName Name, UTexture2D* Texture, float Margin);
	/** The buttons, from the brushes of now. */
	void Dress();

	TMap<FName, TSharedPtr<FSlateBrush>> Brushes;
	TMap<FName, FSlateBrush> Bald; // the brushes as they are without a race
	FName Worn;
	FName Hero = TEXT("dwarf-hero");
	bool bFrieze = false;
	TMap<FName, TSharedPtr<FSlateBrush>> Faces;
	TMap<const FSlateBrush*, TArray<TSharedPtr<FSlateBrush>>> Paintings;
	TMap<FName, FBox2D> Regions;
};
