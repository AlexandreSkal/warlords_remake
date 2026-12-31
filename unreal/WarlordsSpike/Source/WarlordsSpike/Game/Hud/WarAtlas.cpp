#include "Game/Hud/WarAtlas.h"

#include "Async/Async.h"
#include "Dom/JsonObject.h"
#include "Engine/Texture2D.h"
#include "Game/Hud/WarScreenArt.h"
#include "Game/WarMatch.h"
#include "HAL/FileManager.h"
#include "ImageCore.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	constexpr int32 MostKept = 260;      // 1.4 MB each; a screen of 3840 x 2160 shows about 60
	constexpr int32 MostComing = 12;
	constexpr int32 MostMade = 6;        // textures in one frame
	constexpr int32 LeastMip = 128;
	constexpr double Soft = 0.8;         // a tile may be stretched a little before the finer level is asked for
}

bool FWarAtlas::Read(const FString& InFolder)
{
	*this = FWarAtlas();
	Folder = InFolder;
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *(Folder / TEXT("atlas.json")), FFileHelper::EHashOptions::None, FILEREAD_Silent)
		|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json || !Json->TryGetArrayField(TEXT("levels"), Rows) || !Json->TryGetNumberField(TEXT("tile"), Side) || Side < 1)
	{
		return false;
	}
	for (int32 Level = 0; Level < Rows->Num(); ++Level)
	{
		Levels.Add((*Rows)[Level]->AsNumber());
		TArray<FString> Files;
		IFileManager::Get().FindFiles(Files, *(Folder / FString::Printf(TEXT("level-%d/*.jpg"), Level)), true, false);
		for (const FString& Each : Files)
		{
			FString Column, Row;
			if (FPaths::GetBaseFilename(Each).Split(TEXT("_"), &Column, &Row))
			{
				There.Add(FIntVector(FCString::Atoi(*Column), FCString::Atoi(*Row), Level));
			}
		}
	}
	// The reader of pictures must be there before other threads ask for it.
	FModuleManager::Get().LoadModule(TEXT("ImageWrapper"));
	return !There.IsEmpty() && !Levels.ContainsByPredicate([](double Each) { return Each <= 0.0; });
}

int32 FWarAtlas::LevelFor(double Pixels) const
{
	for (int32 Level = Levels.Num() - 1; Level > 0; --Level)
	{
		if (Levels[Level] >= Pixels * Soft)
		{
			return Level;
		}
	}
	return 0;
}

FBox2D FWarAtlas::Box(const FIntVector& Tile) const
{
	const double Wide = Side / Levels[Tile.Z];
	const FVector2D Corner(Tile.X * Wide, Tile.Y * Wide);
	return FBox2D(Corner, Corner + FVector2D(Wide, Wide));
}

TArray<FIntVector> FWarAtlas::Seen(const FBox2D& Part, int32 Level) const
{
	TArray<FIntVector> Found;
	if (!Levels.IsValidIndex(Level))
	{
		return Found;
	}
	const double Wide = Side / Levels[Level];
	for (int32 Row = FMath::FloorToInt32(Part.Min.Y / Wide); Row * Wide < Part.Max.Y; ++Row)
	{
		for (int32 Column = FMath::FloorToInt32(Part.Min.X / Wide); Column * Wide < Part.Max.X; ++Column)
		{
			if (Row < 0 || Column < 0)
			{
				continue;
			}
			for (FIntVector Tile(Column, Row, Level); Tile.Z < Levels.Num(); Tile = FIntVector(Tile.X / 2, Tile.Y / 2, Tile.Z + 1))
			{
				if (There.Contains(Tile))
				{
					Found.AddUnique(Tile);
					break;
				}
			}
		}
	}
	return Found;
}

TArray<FIntVector> FWarAtlas::Shown(const TArray<FIntVector>& Wanted, TFunctionRef<bool(const FIntVector&)> Ready) const
{
	TArray<FIntVector> Found;
	for (const FIntVector& Each : Wanted)
	{
		for (FIntVector Tile = Each; Tile.Z < Levels.Num(); Tile = FIntVector(Tile.X / 2, Tile.Y / 2, Tile.Z + 1))
		{
			if (Ready(Tile))
			{
				Found.AddUnique(Tile);
				break;
			}
		}
	}
	Found.StableSort([](const FIntVector& A, const FIntVector& B) { return A.Z > B.Z; });
	return Found;
}

FString FWarAtlas::File(const FIntVector& Tile) const
{
	return Folder / FString::Printf(TEXT("level-%d/%d_%d.jpg"), Tile.Z, Tile.X, Tile.Y);
}

const FSlateBrush* FWarAtlas::Brush(const FIntVector& Tile) const
{
	const FTile* Found = Kept.Find(Tile);
	return Found ? Found->Brush.Get() : nullptr;
}

void FWarAtlas::Load(const TArray<FIntVector>& Wanted)
{
	++Frame;
	int32 Made = 0;
	for (auto Each = Coming.CreateIterator(); Each && Made < MostMade; ++Each)
	{
		if (!Each->Value.IsReady())
		{
			continue;
		}
		const TArray<FImage> Images = Each->Value.Consume();
		if (UTexture2D* Texture = FWarScreenArt::MakeTexture(Images, true))
		{
			FTile& Tile = Kept.Add(Each->Key);
			Tile.Texture.Reset(Texture);
			Tile.Brush = MakeShared<FSlateBrush>();
			Tile.Brush->SetResourceObject(Texture);
			Tile.Brush->SetImageSize(FVector2D(Side, Side));
			Tile.Used = Frame;
			++Made;
		}
		else
		{
			UE_LOG(LogWar, Error, TEXT("The map has a tile that cannot be read: %s"), *File(Each->Key));
			There.Remove(Each->Key);
		}
		Each.RemoveCurrent();
	}
	for (const FIntVector& Each : Wanted)
	{
		if (FTile* Found = Kept.Find(Each))
		{
			Found->Used = Frame;
		}
		else if (Coming.Num() < MostComing && There.Contains(Each) && !Coming.Contains(Each))
		{
			Coming.Add(Each, Async(EAsyncExecution::ThreadPool, [Path = File(Each)] { return FWarScreenArt::ReadSizes(Path, LeastMip); }));
		}
	}
	while (Kept.Num() > MostKept)
	{
		const TPair<FIntVector, FTile>* Oldest = nullptr;
		for (const TPair<FIntVector, FTile>& Each : Kept)
		{
			if (Each.Value.Used < Frame && Each.Key.Z < Levels.Num() - 1 && (!Oldest || Each.Value.Used < Oldest->Value.Used))
			{
				Oldest = &Each;
			}
		}
		if (!Oldest)
		{
			break;
		}
		Kept.Remove(FIntVector(Oldest->Key));
	}
}
