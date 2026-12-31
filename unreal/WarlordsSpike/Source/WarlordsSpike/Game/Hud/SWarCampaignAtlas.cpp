// The map of the campaign in tiles rendered beforehand (T716): what of SWarCampaignMap only that map has. All sizes are in
// points of the map unless told otherwise; ten points are a unit of the world in art/models/world/etheria.
#include "Dom/JsonObject.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Game/Campaign/WarCampaign.h"
#include "Game/Hud/SWarCampaignMap.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "HAL/FileManager.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Styling/CoreStyle.h"

namespace
{
	using FArt = FWarScreenArt;

	// Units of the screen for a point: nearer than Close the lands have their own names and lines, farther only the realms.
	constexpr double Close = 2.4;
	constexpr double LeastCastle = 1.05;   // a castle never gets smaller than at this scale
	constexpr double CastleSize = 0.85;                         // of its picture, which is sharp a little nearer than one can go
	constexpr double VillagesFrom = 2.6, VillagesFull = 4.0;     // they come into sight between these scales
	constexpr double GlideSpeed = 13.0;                         // of the way, for a second
	constexpr double Ahead = 0.15;                              // tiles asked for beyond the edges of the view, in parts of it
	constexpr double GlintEvery = 7.0;
	constexpr double PlantSeconds = 0.55, PlantEvery = 0.45, PlantAfter = 0.5, TurnSeconds = 2.6, StarSeconds = 2.4;
	constexpr int32 Clouds = 26, CloudShapes = 4;

	const FLinearColor DeepSea(FColor(20, 58, 88));
	const FLinearColor Casing(FColor(12, 8, 4, 120));
	const FLinearColor OpenInk(FColor(255, 214, 110, 215));
	const FLinearColor RealmInk(FColor(255, 226, 160, 150));
	const FLinearColor NameInk(FColor(251, 238, 203));
	const FLinearColor CapitalInk(FColor(255, 217, 138));

	double Random(int32 Seed) { return FMath::Frac(FMath::Sin(Seed * 12.9898 + 4.137) * 43758.5453); }
}

void SWarCampaignMap::LoadAtlas()
{
	bAtlasLoaded = true;
	if (!Tiles.Read(Campaign->AtlasFolder))
	{
		UE_LOG(LogWar, Error, TEXT("The tiles of the campaign map in %s cannot be read"), *Campaign->AtlasFolder);
	}
	const FString Folder = FWarCatalog::ContentFolder() / TEXT("world/etheria/atlas");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TSharedPtr<FJsonObject>* Rows = nullptr;
	if (FFileHelper::LoadFileToString(Text, *(Folder / TEXT("figures.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) && Json && Json->TryGetObjectField(TEXT("figures"), Rows))
	{
		for (const auto& Row : (*Rows)->Values)
		{
			const FString Name(*Row.Key);
			const FJsonObject& From = *Row.Value->AsObject();
			const TArray<TSharedPtr<FJsonValue>>& Foot = From.GetArrayField(TEXT("foot"));
			Figures.Add(Name, {FVector2D(From.GetNumberField(TEXT("wide")), From.GetNumberField(TEXT("high"))), FVector2D(Foot[0]->AsNumber(), Foot[1]->AsNumber())});
			ReadPicture(TEXT("atlas-") + Name, Folder / TEXT("figures") / Name + TEXT(".png"));
		}
	}
	else
	{
		UE_LOG(LogWar, Error, TEXT("The campaign cannot read the figures in %s"), *Folder);
	}
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(Folder / TEXT("sky/*.png")), true, false);
	for (const FString& File : Files)
	{
		ReadPicture(TEXT("sky-") + FPaths::GetBaseFilename(File), Folder / TEXT("sky") / File);
	}
}

void SWarCampaignMap::FollowAtlas(const FGeometry& Room, float Delta)
{
	const FWarMapEye& Goal = Campaign->Eye;
	const bool bThere = FApp::IsUnattended() || !Glide.Size.Equals(Goal.Size) || !Glide.Room.Equals(Goal.Room, 0.5)
		|| (FMath::Abs(Glide.Near / Goal.Near - 1.0) < 0.001 && FVector2D::Distance(Glide.Middle, Goal.Middle) * Goal.Scale() < 0.3);
	Glide = bThere ? Goal : Glide.Toward(Goal, 1.0 - FMath::Exp(-GlideSpeed * Delta));

	const FBox2D View(Glide.ToMap(FVector2D::ZeroVector), Glide.ToMap(Glide.Room));
	const int32 Level = Tiles.LevelFor(Glide.Scale() * Room.Scale);
	const TArray<FIntVector> Wanted = Tiles.Seen(View, Level);
	// First the whole world in a few tiles, so that there is always something to show; then the view, then what lies round it.
	TArray<FIntVector> Order = Tiles.Seen(FBox2D(FVector2D::ZeroVector, Glide.Size), Tiles.Coarsest());
	Order.Append(Wanted);
	for (const FIntVector& Each : Tiles.Seen(View.ExpandBy(View.GetSize() * Ahead), Level))
	{
		Order.AddUnique(Each);
	}
	Tiles.Load(Order);
	Laid = Tiles.Shown(Wanted, [this](const FIntVector& Tile) { return Tiles.Brush(Tile) != nullptr; });

	if (Glints.IsEmpty() && !Regions.IsEmpty())
	{
		int32 Number = 0;
		const FVector2D Pixel = Glide.Size / FVector2D(RegionsSize);
		for (double Y = GlintEvery; Y < Glide.Size.Y - GlintEvery; Y += GlintEvery)
		{
			for (double X = GlintEvery; X < Glide.Size.X - GlintEvery; X += GlintEvery)
			{
				++Number;
				const FVector2D At(X + (Random(Number) - 0.5) * GlintEvery, Y + (Random(Number + 7919) - 0.5) * GlintEvery);
				const FIntPoint Under(int32(At.X / Pixel.X), int32(At.Y / Pixel.Y));
				if (Regions[FMath::Clamp(Under.Y, 0, RegionsSize.Y - 1) * RegionsSize.X + FMath::Clamp(Under.X, 0, RegionsSize.X - 1)] == 255)
				{
					Glints.Add(FVector2f(At));
				}
			}
		}
	}
}

int32 SWarCampaignMap::PaintAtlas(const FGeometry& Room, FSlateWindowElementList& Out, int32 Layer) const
{
	const FWarEtheria& Lands = Campaign->Table();
	const TArray<FWarProvince>& All = Lands.Provinces();
	const FWarMapEye& Eye = Glide;
	const double Now = FPlatformTime::Seconds(), Scale = Eye.Scale();
	const bool bClose = Scale >= Close;
	const FBox2D View(FVector2D::ZeroVector, FVector2D(Room.GetLocalSize()));
	const auto Box = [&](int32 At, const FSlateBrush* Brush, const FVector2D& Corner, const FVector2D& Size, const FLinearColor& Colour = FLinearColor::White)
	{
		if (Brush && View.Intersect(FBox2D(Corner, Corner + Size)))
		{
			FSlateDrawElement::MakeBox(Out, At, Room.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(Corner))), Brush, ESlateDrawEffect::None, Colour);
		}
	};
	const FSlateBrush* White = FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));
	const auto InView = [&](const FBox2D& Of) { return View.Intersect(FBox2D(Eye.ToRoom(Of.Min), Eye.ToRoom(Of.Max))); };

	// ---------------------------------------------------------------- The land
	Box(Layer, White, FVector2D::ZeroVector, View.Max, DeepSea);
	for (const FIntVector& Tile : Laid)
	{
		const FBox2D Place = Tiles.Box(Tile);
		// The finer levels over the coarser ones.
		Box(Layer + 1 + Tiles.Coarsest() - Tile.Z, Tiles.Brush(Tile), Eye.ToRoom(Place.Min), Place.GetSize() * Scale);
	}
	Layer += 2 + Tiles.Coarsest();
	if (Colours)
	{
		Box(Layer, Colours.Get(), Eye.ToRoom(FVector2D::ZeroVector), Eye.Size * Scale, FLinearColor(1.f, 1.f, 1.f, float(FMath::GetMappedRangeValueClamped(FVector2D(1.5, 6.0), FVector2D(1.0, 0.45), Scale))));
	}

	if (const float Solid = float(FMath::Clamp((Scale - VillagesFrom) / (VillagesFull - VillagesFrom), 0.0, 1.0)); Solid > 0.f)
	{
		for (const FWarVillage& Each : Lands.Villages())
		{
			if (const FFigure* Figure = Figures.Find(Each.Figure))
			{
				Box(++Layer, Picture(TEXT("atlas-") + Each.Figure), Eye.ToRoom(Each.At) - Figure->Size * Figure->Foot * Scale, Figure->Size * Scale, FLinearColor(1.f, 1.f, 1.f, Solid));
			}
		}
	}

	// ---------------------------------------------------------------- What moves on it
	++Layer;
	if (const float Bright = float(FMath::Clamp((Scale - 1.5) / 2.0, 0.0, 1.0)); Bright > 0.f)
	{
		const FSlateBrush* Glint = Picture(TEXT("sky-glint"));
		for (int32 Index = 0; Index < Glints.Num(); ++Index)
		{
			const FVector2D At = Eye.ToRoom(FVector2D(Glints[Index]));
			if (View.IsInside(At))
			{
				const double Wave = FMath::Sin(Now * (0.7 + 0.5 * Random(Index)) + Index * 2.4);
				if (Wave > 0.0)
				{
					const FVector2D Size = FVector2D(3.4, 0.85) * Scale * (0.6 + 0.7 * Random(Index + 31));
					Box(Layer, Glint, At - Size * 0.5 + FVector2D(Wave * 0.8 * Scale, 0.0), Size, FLinearColor(1.f, 1.f, 1.f, float(Wave * Wave) * 0.30f * Bright));
				}
			}
		}
	}
	/** Clouds go east, round the world, each at its own pace; their shadows lie on the land to the east of them, as those of the mountains. */
	const auto Sky = [&](int32 At, bool bShadow)
	{
		const double Round = Eye.Size.X + 700.0;
		for (int32 Index = 0; Index < Clouds; ++Index)
		{
			const FSlateBrush* Cloud = Picture(FString::Printf(TEXT("sky-cloud-%d"), Index % CloudShapes + 1));
			const FVector2D Size = FVector2D(330.0, 190.0) * (0.6 + 0.8 * Random(Index + 100));
			const FVector2D Place(FMath::Fmod(Random(Index) * Round + Now * (2.2 + 1.8 * Random(Index + 50)), Round) - 350.0, Random(Index + 200) * Eye.Size.Y);
			const FVector2D Corner = Place - Size * 0.5 + (bShadow ? FVector2D(75.0, 60.0) : FVector2D::ZeroVector);
			// From near one looks through them.
			const float Thick = bShadow ? 0.34f : float(FMath::GetMappedRangeValueClamped(FVector2D(1.5, 6.0), FVector2D(0.55, 0.13), Scale));
			Box(At, Cloud, Eye.ToRoom(Corner), Size * Scale, bShadow ? FLinearColor(0.f, 0.01f, 0.03f, Thick) : FLinearColor(1.f, 1.f, 1.f, Thick));
		}
	};
	Sky(++Layer, true);

	// ---------------------------------------------------------------- Lines
	const auto Lines = [&](int32 At, const TArray<FVector2f>& Line, const FLinearColor& Colour, float Wide)
	{
		TArray<FVector2f> Points;
		Points.Reserve(Line.Num());
		for (int32 Index = 0; Index < Line.Num(); ++Index)
		{
			const FVector2f Place(Eye.ToRoom(FVector2D(Line[Index])));
			if (Points.IsEmpty() || Index == Line.Num() - 1 || FVector2f::DistSquared(Points.Last(), Place) > 4.f)
			{
				Points.Add(Place);
			}
		}
		if (Points.Num() > 1)
		{
			FSlateDrawElement::MakeLines(Out, At, Room.ToPaintGeometry(), Points, ESlateDrawEffect::None, Colour, true, Wide);
		}
	};
	const auto Outline = [&](int32 Index, const FLinearColor& Colour, float Wide)
	{
		if (All.IsValidIndex(Index) && InView(All[Index].Box))
		{
			for (const TArray<FVector2f>& Line : All[Index].Shape)
			{
				Lines(Layer - 1, Line, Casing, Wide + 2.5f);
				Lines(Layer, Line, Colour, Wide);
			}
		}
	};
	// Under all that tells something: a cloud must not hide a banner.
	Sky(++Layer, false);
	Layer += 2;
	if (!bClose)
	{
		for (const FWarBorder& Each : Lands.Borders())
		{
			if (Each.Kind == FWarBorder::EKind::Realm && InView(Each.Box))
			{
				Lines(Layer - 1, Each.Line, Casing, 4.f);
				Lines(Layer, Each.Line, RealmInk, 1.8f);
			}
		}
	}
	const bool bStars = Campaign->Shows(EWarMapView::Stars);
	if (bStars)
	{
		for (const int32 Index : Campaign->Targets())
		{
			// It breathes, with a wide light round it.
			const float Breath = float(0.5 + 0.5 * FMath::Sin(Now * 2.6));
			for (const TArray<FVector2f>& Line : All[Index].Shape)
			{
				if (InView(All[Index].Box))
				{
					Lines(Layer - 1, Line, FLinearColor(1.f, 0.62f, 0.12f, 0.16f + 0.22f * Breath), 13.f);
				}
			}
			Outline(Index, OpenInk, 2.5f + Breath);
		}
	}
	Layer += 2;
	Outline(Over, FArt::Pale, 2.5f);
	Outline(Campaign->Chosen(), FArt::Gold, 3.5f);
	Layer += 2;
	if (bStars)
	{
		const FSlateBrush* Star = Picture(TEXT("star"));
		for (const int32 Index : Campaign->Targets())
		{
			for (int32 Spot = 0; Spot < All[Index].Spots.Num(); ++Spot)
			{
				const double Phase = Now / StarSeconds + Spot * 0.32 + Index * 0.13;
				const double Lit = FMath::Sqrt(0.5 - 0.5 * FMath::Cos(Phase * UE_DOUBLE_TWO_PI)), Half = FMath::Clamp(6.0 * Scale, 13.0, 40.0) * Lit;
				if (Half > 0.7)
				{
					Box(Layer - 1, Picture(TEXT("sky-glow")), Eye.ToRoom(All[Index].Spots[Spot]) - FVector2D(Half, Half) * 1.7, FVector2D(Half, Half) * 3.4, FLinearColor(1.f, 0.72f, 0.2f, float(0.75 * Lit)));
					Box(Layer, Star, Eye.ToRoom(All[Index].Spots[Spot]) - FVector2D(Half, Half), FVector2D(Half, Half) * 2.0);
				}
			}
		}
	}

	// ---------------------------------------------------------------- Castles and banners
	TArray<int32> Order;
	for (int32 Index = 0; Index < All.Num(); ++Index)
	{
		if (All[Index].bCapital || Lands.Holder(Index))
		{
			Order.Add(Index);
		}
	}
	Order.Sort([&](int32 A, int32 B) { return All[A].At.Y < All[B].At.Y; });
	const FSlateBrush* Glow = Picture(TEXT("sky-glow"));
	for (const int32 Index : Order)
	{
		const FWarProvince& Each = All[Index];
		const FVector2D Foot = Eye.ToRoom(Each.At);
		if (!View.ExpandBy(120.0 * Scale).IsInside(Foot))
		{
			continue;
		}
		const double Shown = Each.bCapital ? FMath::Max(Scale * CastleSize, LeastCastle) : Scale;
		const FString Name = Each.bCapital ? TEXT("castle-") + War::Slug(Each.Race) : Each.Figure;
		const FWarRealm* Holder = Lands.Holder(Index);
		++Layer;
		if (Each.bCapital && !bClose)
		{
			const double Wide = 62.0 * Shown * (1.0 + 0.05 * FMath::Sin(Now * 1.7 + Index));
			FLinearColor Light = Holder ? Lands.Colour(Holder->Race) : FArt::Gold;
			Box(Layer, Glow, Foot - FVector2D(Wide, Wide) * 0.5 - FVector2D(0.0, 8.0 * Shown), FVector2D(Wide, Wide), FMath::Lerp(Light, FLinearColor(1.f, 0.9f, 0.65f), 0.55f).CopyWithNewOpacity(float(FMath::GetMappedRangeValueClamped(FVector2D(1.0, Close), FVector2D(0.85, 0.0), Scale))));
		}
		if (const FFigure* Figure = Figures.Find(Name))
		{
			Box(++Layer, Picture(TEXT("atlas-") + Name), Foot - Figure->Size * Figure->Foot * Shown, Figure->Size * Shown);
		}
		else if (Each.bCapital)
		{
			// A race whose castle is not in the game yet keeps the figure of the first map.
			const FSlateBrush* Old = Picture(Name);
			const FVector2D Size = FVector2D(Old->GetImageSize().X / FMath::Max(Old->GetImageSize().Y, 1.f), 1.0) * 42.0 * Shown;
			Box(++Layer, Old, Foot - Size * FVector2D(0.5, 0.86), Size);
		}
		if (Holder && Campaign->Shows(EWarMapView::Banners))
		{
			const int32 Turn = Campaign->Fresh().IndexOfByKey(Index);
			const double Part = Turn == INDEX_NONE ? 1.0 : FMath::Clamp((Now - Campaign->OpenedAt() - PlantAfter - Turn * PlantEvery) / PlantSeconds, 0.0, 1.0);
			if (Part > 0.0)
			{
				const FSlateBrush* Cloth = Banner(Holder->Race);
				const double Fall = FMath::Square(1.0 - Part), High = FMath::Clamp(20.0 * Scale, Each.bCapital ? 50.0 : 42.0, 120.0) * (1.0 + 0.5 * Fall);
				const FVector2D Size(High * Cloth->GetImageSize().X / FMath::Max(Cloth->GetImageSize().Y, 1.f), High);
				// Beside its castle, from afar over it; in the middle of any other land, and a step aside for the sword.
				const FVector2D Stands = Foot + (Each.bCapital ? (bClose ? FVector2D(21.0, 6.0) * Shown : FVector2D(0.0, -20.0 * Shown)) : FVector2D(Index == Campaign->Chosen() ? Size.X * 0.8 : 0.0, High * 0.5)) - FVector2D(0.0, High * 1.2 * Fall);
				Box(++Layer, Cloth, Stands - FVector2D(Size.X * 0.5, Size.Y), Size, FLinearColor(1.f, 1.f, 1.f, float(FMath::Min(1.0, Part * 2.0))));
			}
		}
	}

	// ---------------------------------------------------------------- Names
	const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
	TArray<FBox2D> Taken;
	Layer += 2;
	const auto Write = [&](const FString& Text, const FVector2D& Middle, float Pixels, bool bBold, const FLinearColor& Ink, bool bAlways)
	{
		FSlateFontInfo Font = FArt::Font(Pixels, bBold);
		Font.OutlineSettings = FFontOutlineSettings(2, FLinearColor(0.f, 0.f, 0.f, 0.75f));
		const FVector2D Size(Measure->Measure(Text, Font));
		const FBox2D Place(Middle - Size * 0.5, Middle + Size * 0.5);
		if (View.Intersect(Place) && (bAlways || !Taken.ContainsByPredicate([&](const FBox2D& Other) { return Other.Intersect(Place); })))
		{
			Taken.Add(Place);
			FSlateDrawElement::MakeText(Out, Layer, Room.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(Place.Min))), Text, Font, ESlateDrawEffect::None, Ink);
		}
	};
	const auto WriteProvince = [&](int32 Index, bool bAlways)
	{
		const FWarProvince& Each = All[Index];
		const double Under = Each.bCapital ? 15.0 * FMath::Max(Scale * CastleSize, LeastCastle) : Index == Campaign->Chosen() ? FMath::Clamp(15.0 * Scale, 30.0, 85.0) : Lands.Holder(Index) ? FMath::Clamp(10.0 * Scale, 21.0, 60.0) : 0.0;
		Write(Each.Name, Eye.ToRoom(Each.At) + FVector2D(0.0, Under + 12.0), Each.bCapital ? 22.f : 17.f, Each.bCapital, Each.bCapital ? CapitalInk : NameInk, bAlways);
	};
	if (All.IsValidIndex(Over))
	{
		WriteProvince(Over, true);
	}
	if (bClose)
	{
		for (const bool bCapitals : {true, false})
		{
			for (int32 Index = 0; Index < All.Num(); ++Index)
			{
				if (All[Index].bCapital == bCapitals && Index != Over && (Campaign->Shows(bCapitals ? EWarMapView::Capitals : EWarMapView::Names) || (bStars && Campaign->Targets().Contains(Index))))
				{
					WriteProvince(Index, false);
				}
			}
		}
	}
	else if (Campaign->Shows(EWarMapView::Capitals))
	{
		for (const FWarRealm& Realm : Lands.Realms())
		{
			const FVector2D Foot = Eye.ToRoom(All[Realm.Capital].At);
			Write(Realm.Race.ToUpper(), Foot + FVector2D(0.0, 15.0 * FMath::Max(Scale * CastleSize, LeastCastle) + 12.0), 20.f, true, CapitalInk, false);
		}
	}

	if (All.IsValidIndex(Campaign->Chosen()))
	{
		const FSlateBrush* Sword = Picture(TEXT("sword"));
		const double Turn = FMath::Max(FMath::Abs(FMath::Cos(FMath::Fmod(Now, TurnSeconds) / TurnSeconds * UE_DOUBLE_TWO_PI)), 0.12);
		const double High = FMath::Clamp(30.0 * Scale, 60.0, 170.0);
		const FVector2D Size(High * Sword->GetImageSize().X / FMath::Max(Sword->GetImageSize().Y, 1.f) * Turn, High);
		Box(++Layer, Sword, Eye.ToRoom(All[Campaign->Chosen()].At) - Size * 0.5, Size);
	}
	return Layer;
}
