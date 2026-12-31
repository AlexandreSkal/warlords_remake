#include "Game/Hud/SWarCampaignMap.h"

#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "HAL/FileManager.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

namespace
{
	using FArt = FWarScreenArt;

	// Parts of the height of the map; castles and banners grow slower than the land, so that near there is room round them.
	constexpr double CastleHigh = 0.09, BannerHigh = 0.056, StarHalf = 0.0135;
	constexpr double StarSeconds = 2.4, TurnSeconds = 2.6, PlantSeconds = 0.55, PlantEvery = 0.45, PlantAfter = 0.5;
	constexpr double DragFrom = 5.0;     // units of the screen until a press is no click
	constexpr float CapitalPixels = 18.f, NamePixels = 15.f;

	const FLinearColor Table(FColor(18, 13, 9));
	const FLinearColor CasingInk(FColor(20, 10, 5, 90));
	const FLinearColor BorderInk(FColor(120, 24, 14, 190));
	const FLinearColor RealmInk(FColor(150, 26, 14, 230));
	const FLinearColor CoastInk(FColor(40, 28, 18, 128));
	const FLinearColor OpenInk(FColor(255, 214, 110, 190));
	const FLinearColor NameInk(FColor(251, 238, 203));
	const FLinearColor CapitalInk(FColor(255, 217, 138));

	const FSlateBrush* White() { return FCoreStyle::Get().GetBrush(TEXT("WhiteBrush")); }

	/** Those of a line that lie apart on the screen. */
	TArray<FVector2f> Drawn(const TArray<FVector2f>& Line, const FWarMapEye& Eye)
	{
		TArray<FVector2f> Made;
		Made.Reserve(Line.Num());
		for (int32 Index = 0; Index < Line.Num(); ++Index)
		{
			const FVector2f At(Eye.ToRoom(FVector2D(Line[Index])));
			if (Made.IsEmpty() || Index == Line.Num() - 1 || FVector2f::DistSquared(Made.Last(), At) > 4.f)
			{
				Made.Add(At);
			}
		}
		return Made;
	}
}

void SWarCampaignMap::Construct(const FArguments& Args)
{
	Campaign = Args._Campaign;
	SetClipping(EWidgetClipping::ClipToBounds);
	SetCanTick(true);
}

const FSlateBrush* SWarCampaignMap::Picture(const FString& Name) const
{
	const TSharedPtr<FSlateBrush>* Found = Pictures.Find(Name);
	return Found ? Found->Get() : FCoreStyle::Get().GetBrush(TEXT("NoBrush"));
}

const FSlateBrush* SWarCampaignMap::Banner(const FString& Race) const { return Picture(TEXT("banner-") + War::Slug(Race)); }

void SWarCampaignMap::ReadPicture(const FString& Name, const FString& File)
{
	if (UTexture2D* Texture = FWarScreenArt::ReadShrinking(File))
	{
		Kept.Emplace(Texture);
		const TSharedPtr<FSlateBrush> Brush = MakeShared<FSlateBrush>();
		Brush->SetResourceObject(Texture);
		Brush->SetImageSize(FVector2D(Texture->GetSizeX(), Texture->GetSizeY()));
		Pictures.Add(Name, Brush);
	}
	else
	{
		UE_LOG(LogWar, Error, TEXT("The campaign has no picture %s"), *File);
	}
}

void SWarCampaignMap::ReadRegions(const FString& File)
{
	Regions.Reset();
	FImage Image;
	if (FImageUtils::LoadImage(*File, Image))
	{
		Image.ChangeFormat(ERawImageFormat::BGRA8, EGammaSpace::sRGB);
		RegionsSize = FIntPoint(Image.SizeX, Image.SizeY);
		for (const FColor& Each : Image.AsBGRA8())
		{
			Regions.Add(Each.R);
		}
	}
}

void SWarCampaignMap::Load()
{
	bLoaded = true;
	const FString Folder = FWarCatalog::ContentFolder() / TEXT("world/etheria");
	ReadPicture(TEXT("war"), Folder / TEXT("war/map.jpg"));
	ReadPicture(TEXT("land"), Folder / TEXT("map.jpg"));
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(Folder / TEXT("war/*.png")), true, false);
	for (const FString& File : Files)
	{
		ReadPicture(FPaths::GetBaseFilename(File), Folder / TEXT("war") / File);
	}
	ReadRegions(Folder / TEXT("regions.png"));
}

const FWarMapEye& SWarCampaignMap::Sight() const { return bAtlas ? Glide : Campaign->Eye; }

void SWarCampaignMap::Tint()
{
	const FWarEtheria& Lands = Campaign->Table();
	const FString& Point = Campaign->Pointed();
	// From afar the map of tiles tells by colour who holds what, also without this view (owner, 2026-12-31).
	const bool bPlain = !Campaign->Shows(EWarMapView::Colours);
	if (Regions.IsEmpty() || (Point.IsEmpty() && bPlain && !bAtlas))
	{
		Colours.Reset();
		return;
	}
	TStaticArray<FColor, 256> Paint(InPlace, FColor(0, 0, 0, 0));
	for (int32 Index = 0; Index < Lands.Provinces().Num(); ++Index)
	{
		const FWarRealm* Holder = Lands.Holder(Index);
		if (Holder && (Point.IsEmpty() || Holder->Race == Point))
		{
			Paint[Lands.Provinces()[Index].Number] = Point.IsEmpty() ? Lands.Colour(Holder->Race).CopyWithNewOpacity(bAtlas && bPlain ? 0.34f : 0.5f).ToFColorSRGB() : FColor(255, 176, 20, 165);
		}
	}
	TArray<FColor> Pixels;
	Pixels.Reserve(Regions.Num());
	for (const uint8 Each : Regions)
	{
		Pixels.Add(Paint[Each]);
	}
	UTexture2D* Made = UTexture2D::CreateTransient(RegionsSize.X, RegionsSize.Y, PF_B8G8R8A8, NAME_None, MakeConstArrayView(reinterpret_cast<const uint8*>(Pixels.GetData()), Pixels.Num() * sizeof(FColor)));
	Made->SRGB = true;
	Made->UpdateResource();
	Painted.Reset(Made);
	Colours = MakeShared<FSlateBrush>();
	Colours->SetResourceObject(Made);
	Colours->SetImageSize(FVector2D(RegionsSize));
}

void SWarCampaignMap::Tick(const FGeometry& Room, const double, const float Delta)
{
	if (!Campaign->IsOpen())
	{
		return;
	}
	if (!bLoaded)
	{
		Load();
	}
	if (const FVector2D Now(Room.GetLocalSize()); Now.GetMin() > 1.0 && !Now.Equals(Campaign->Eye.Room, 0.5))
	{
		Campaign->Eye.Room = Now;
		Campaign->Eye.Zoom(1.0); // holds it inside the map
	}
	if (bAtlas != Campaign->ShowsAtlas())
	{
		bAtlas = Campaign->ShowsAtlas();
		Over = INDEX_NONE;
		Seen = -1;
		Glide = Campaign->Eye;
		if (bAtlas && !bAtlasLoaded)
		{
			LoadAtlas();
		}
		ReadRegions(FWarCatalog::ContentFolder() / TEXT("world/etheria") / (bAtlas ? TEXT("atlas/regions.png") : TEXT("regions.png")));
	}
	if (bAtlas)
	{
		FollowAtlas(Room, Delta);
	}
	if (Seen != Campaign->Version())
	{
		Seen = Campaign->Version();
		Tint();
	}
}

bool SWarCampaignMap::Find(const FString& Province, FVector2D& At) const
{
	const int32 Index = Campaign->Table().Find(Province);
	const FGeometry& Room = GetTickSpaceGeometry();
	if (Index == INDEX_NONE || !Campaign->IsOpen() || Room.GetLocalSize().X <= 0.f)
	{
		return false;
	}
	const FVector2D Place = Campaign->Eye.ToRoom(Campaign->Table().Provinces()[Index].At);
	At = FVector2D(Room.LocalToAbsolute(FVector2f(Place)));
	return Place.GetMin() >= 0.0 && Place.X <= Campaign->Eye.Room.X && Place.Y <= Campaign->Eye.Room.Y;
}

// ---------------------------------------------------------------- The mouse

FReply SWarCampaignMap::OnMouseButtonDown(const FGeometry& Room, const FPointerEvent& Event)
{
	if (Event.GetEffectingButton() != EKeys::LeftMouseButton)
	{
		return FReply::Handled();
	}
	Last = FVector2D(Room.AbsoluteToLocal(Event.GetScreenSpacePosition()));
	Dragged = 0.0;
	return FReply::Handled().CaptureMouse(SharedThis(this));
}

FReply SWarCampaignMap::OnMouseMove(const FGeometry& Room, const FPointerEvent& Event)
{
	const FVector2D Now(Room.AbsoluteToLocal(Event.GetScreenSpacePosition()));
	if (HasMouseCapture())
	{
		Dragged += FVector2D::Distance(Now, Last);
		if (Dragged > DragFrom)
		{
			Campaign->Eye.Move(Last - Now);
			Glide = Campaign->Eye; // the land stays under the hand
		}
		Last = Now;
	}
	Over = Campaign->Table().Under(Sight().ToMap(Now));
	return FReply::Handled();
}

FReply SWarCampaignMap::OnMouseButtonUp(const FGeometry& Room, const FPointerEvent& Event)
{
	if (Event.GetEffectingButton() == EKeys::LeftMouseButton && HasMouseCapture())
	{
		if (Dragged <= DragFrom)
		{
			Campaign->Choose(Campaign->Table().Under(Sight().ToMap(FVector2D(Room.AbsoluteToLocal(Event.GetScreenSpacePosition())))));
		}
		return FReply::Handled().ReleaseMouseCapture();
	}
	return FReply::Handled();
}

FReply SWarCampaignMap::OnMouseWheel(const FGeometry& Room, const FPointerEvent& Event)
{
	Campaign->Eye.Zoom(FMath::Pow(1.25, double(Event.GetWheelDelta())), FVector2D(Room.AbsoluteToLocal(Event.GetScreenSpacePosition())));
	return FReply::Handled();
}

void SWarCampaignMap::OnMouseLeave(const FPointerEvent& Event)
{
	SLeafWidget::OnMouseLeave(Event);
	Over = INDEX_NONE;
}

// ---------------------------------------------------------------- What is drawn

int32 SWarCampaignMap::OnPaint(const FPaintArgs&, const FGeometry& Room, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	if (!bLoaded)
	{
		return Layer;
	}
	if (bAtlas)
	{
		return PaintAtlas(Room, Out, Layer);
	}
	const FWarEtheria& Lands = Campaign->Table();
	const TArray<FWarProvince>& All = Lands.Provinces();
	const FWarMapEye& Eye = Campaign->Eye;
	const double Now = FPlatformTime::Seconds();
	const FBox2D View(FVector2D::ZeroVector, FVector2D(Room.GetLocalSize()));
	const auto Box = [&](int32 At, const FSlateBrush* Brush, const FVector2D& Corner, const FVector2D& Size, const FLinearColor& Colour = FLinearColor::White)
	{
		if (Brush && View.Intersect(FBox2D(Corner, Corner + Size)))
		{
			FSlateDrawElement::MakeBox(Out, At, Room.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(Corner))), Brush, ESlateDrawEffect::None, Colour);
		}
	};
	/** A picture that stands on a point. */
	const auto Stand = [&](int32 At, const FSlateBrush* Brush, const FVector2D& Foot, double High, double Wider = 1.0, float Opacity = 1.f)
	{
		const FVector2D Size = FVector2D(Brush->GetImageSize());
		if (Size.Y > 0.0)
		{
			const FVector2D Shown(Size.X * High / Size.Y * Wider, High);
			Box(At, Brush, Foot - FVector2D(Shown.X * 0.5, Shown.Y), Shown, FLinearColor(1.f, 1.f, 1.f, Opacity));
		}
	};
	const auto Lines = [&](int32 At, const TArray<FVector2f>& Points, const FLinearColor& Colour, float Wide)
	{
		if (Points.Num() > 1)
		{
			FSlateDrawElement::MakeLines(Out, At, Room.ToPaintGeometry(), Points, ESlateDrawEffect::None, Colour, true, Wide);
		}
	};
	const auto InView = [&](const FBox2D& Of) { return View.Intersect(FBox2D(Eye.ToRoom(Of.Min), Eye.ToRoom(Of.Max))); };

	const FVector2D Corner = Eye.ToRoom(FVector2D::ZeroVector), Whole = Eye.Size * Eye.Scale();
	Box(Layer, White(), FVector2D::ZeroVector, View.Max, Table);
	Box(++Layer, Picture(Campaign->Shows(EWarMapView::Land) ? TEXT("land") : TEXT("war")), Corner, Whole);
	if (Colours)
	{
		Box(++Layer, Colours.Get(), Corner, Whole);
	}

	Layer += 2;
	for (const FWarBorder& Each : Lands.Borders())
	{
		if (InView(Each.Box))
		{
			const TArray<FVector2f> Points = Drawn(Each.Line, Eye);
			const bool bRealm = Each.Kind == FWarBorder::EKind::Realm;
			Lines(Layer - 1, Points, CasingInk, 3.f);
			Lines(Layer, Points, bRealm ? RealmInk : Each.Kind == FWarBorder::EKind::Coast ? CoastInk : BorderInk, bRealm ? 2.f : 1.4f);
		}
	}
	const bool bStars = Campaign->Shows(EWarMapView::Stars);
	const auto Outline = [&](int32 Index, const FLinearColor& Colour, float Wide)
	{
		if (All.IsValidIndex(Index) && InView(All[Index].Box))
		{
			for (const TArray<FVector2f>& Line : All[Index].Shape)
			{
				Lines(Layer, Drawn(Line, Eye), Colour, Wide);
			}
		}
	};
	++Layer;
	if (bStars)
	{
		for (const int32 Index : Campaign->Targets())
		{
			Outline(Index, OpenInk, 2.5f);
		}
	}
	++Layer;
	Outline(Over, FArt::Pale, 3.f);
	Outline(Campaign->Chosen(), FArt::Gold, 4.f);

	const double Grown = Eye.Size.Y * Eye.Scale() / FMath::Sqrt(Eye.Near); // the height of the map, less than it grows
	++Layer;
	if (bStars)
	{
		const FSlateBrush* Star = Picture(TEXT("star"));
		for (const int32 Index : Campaign->Targets())
		{
			for (int32 Spot = 0; Spot < All[Index].Spots.Num(); ++Spot)
			{
				// None in step with the one beside it.
				const double Phase = Now / StarSeconds + Spot * 0.32 + Index * 0.13;
				const double Half = StarHalf * Grown * (0.5 - 0.5 * FMath::Cos(Phase * UE_DOUBLE_TWO_PI));
				if (Half > 0.7)
				{
					Box(Layer, Star, Eye.ToRoom(All[Index].Spots[Spot]) - FVector2D(Half, Half), FVector2D(Half, Half) * 2.0);
				}
			}
		}
	}

	// Those nearer to the front stand over those behind them.
	TArray<int32> Order;
	for (int32 Index = 0; Index < All.Num(); ++Index)
	{
		Order.Add(Index);
	}
	Order.Sort([&](int32 A, int32 B) { return All[A].At.Y < All[B].At.Y; });
	struct FStanding { FVector2D Foot; double High; };
	TArray<FStanding> Standing;
	TSet<int32> Busy;
	for (const int32 Index : Order)
	{
		if (All[Index].bCapital)
		{
			const FVector2D Foot = Eye.ToRoom(All[Index].At);
			Stand(++Layer, Picture(TEXT("castle-") + War::Slug(All[Index].Race)), Foot, Grown * CastleHigh);
			Standing.Add({Foot, Grown * CastleHigh});
			Busy.Add(Index);
		}
	}
	if (Campaign->Shows(EWarMapView::Banners))
	{
		for (const int32 Index : Order)
		{
			const FWarRealm* Holder = Lands.Holder(Index);
			if (!Holder)
			{
				continue;
			}
			FVector2D Foot = Eye.ToRoom(All[Index].At);
			if (All[Index].bCapital)
			{
				Foot += FVector2D(0.52, 0.04) * Grown * CastleHigh;
			}
			const double High = Grown * BannerHigh;
			Standing.Add({Foot, High});
			Busy.Add(Index);
			// Those of the last turn are planted one after the other.
			const int32 Turn = Campaign->Fresh().IndexOfByKey(Index);
			const double Part = Turn == INDEX_NONE ? 1.0 : FMath::Clamp((Now - Campaign->OpenedAt() - PlantAfter - Turn * PlantEvery) / PlantSeconds, 0.0, 1.0);
			if (Part > 0.0)
			{
				const double Fall = FMath::Square(1.0 - Part);
				Stand(++Layer, Banner(Holder->Race), Foot - FVector2D(0.0, High * 1.2 * Fall), High * (1.0 + 0.5 * Fall), 1.0, float(FMath::Min(1.0, Part * 2.0)));
			}
		}
	}

	// A name that lies on one that matters more waits until the map is nearer; that under the mouse is always there.
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	TArray<FBox2D> Taken;
	Layer += 2;
	const auto Write = [&](int32 Index, bool bAlways)
	{
		const FWarProvince& Each = All[Index];
		const FSlateFontInfo Font = Each.bCapital ? FArt::Font(CapitalPixels, true) : FArt::Font(NamePixels);
		const FVector2D Size(Measure->Measure(Each.Name, Font));
		const FVector2D Middle = Eye.ToRoom(Each.At) + FVector2D(0.0, Busy.Contains(Index) ? Size.Y * 0.6 : 0.0);
		const FBox2D Place(Middle - Size * 0.5, Middle + Size * 0.5);
		if (!bAlways && (Taken.ContainsByPredicate([&](const FBox2D& Other) { return Other.Intersect(Place); })
			|| (!Each.bCapital && (Each.Box.GetSize().X * Eye.Scale() < Size.X * 0.85
				|| Standing.ContainsByPredicate([&](const FStanding& Other) { return FBox2D(Other.Foot - FVector2D(Other.High * 0.35, Other.High), Other.Foot + FVector2D(Other.High * 0.35, 0.0)).Intersect(Place); })))))
		{
			return;
		}
		Taken.Add(Place);
		if (bAlways)
		{
			Box(Layer - 1, White(), Place.Min - FVector2D(8.0, 2.0), Size + FVector2D(16.0, 4.0), FLinearColor(0.f, 0.f, 0.f, 0.6f));
		}
		if (View.Intersect(Place))
		{
			FSlateDrawElement::MakeText(Out, Layer, Room.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(Place.Min))), Each.Name, Font, ESlateDrawEffect::None, Each.bCapital ? CapitalInk : NameInk);
		}
	};
	if (All.IsValidIndex(Over))
	{
		Write(Over, true);
	}
	for (const bool bCapitals : {true, false})
	{
		if (Campaign->Shows(bCapitals ? EWarMapView::Capitals : EWarMapView::Names))
		{
			for (int32 Index = 0; Index < All.Num(); ++Index)
			{
				if (All[Index].bCapital == bCapitals && Index != Over)
				{
					Write(Index, false);
				}
			}
		}
	}

	if (All.IsValidIndex(Campaign->Chosen()))
	{
		const double Turn = FMath::Cos(FMath::Fmod(Now, TurnSeconds) / TurnSeconds * UE_DOUBLE_TWO_PI);
		Stand(++Layer, Picture(TEXT("sword")), Eye.ToRoom(All[Campaign->Chosen()].At) - FVector2D(0.0, Grown * CastleHigh * 0.08), Grown * CastleHigh, FMath::Max(FMath::Abs(Turn), 0.12));
	}
	return Layer;
}
