#include "Game/Hud/WarScreenArt.h"

#include "Components/SceneCaptureComponent2D.h"
#include "Dom/JsonObject.h"
#include "Engine/SceneCapture2D.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "Game/Hud/WarHudModel.h"
#include "Game/WarBody.h"
#include "Game/WarCatalog.h"
#include "Game/WarMatch.h"
#include "HAL/FileManager.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Styling/CoreStyle.h"
#include "TextureResource.h"

namespace
{
	constexpr int32 MapPixels = 512;
	constexpr float MapBright = 1.6f;    // the ground alone, without light, is dark

	FLinearColor Hex(const TCHAR* Code) { return FLinearColor(FColor::FromHex(Code)); }

	/** A picture with its smaller versions, so that it does not break up in a small place; null when it cannot be read. */
	UTexture2D* ReadShrinking(const FString& File)
	{
		FImage Image;
		if (!FImageUtils::LoadImage(*File, Image))
		{
			return nullptr;
		}
		Image.ChangeFormat(ERawImageFormat::BGRA8, EGammaSpace::sRGB);
		UTexture2D* Made = UTexture2D::CreateTransient(Image.SizeX, Image.SizeY, PF_B8G8R8A8, NAME_None, Image.RawData);
		if (!Made)
		{
			return nullptr;
		}
		for (int32 Wide = Image.SizeX / 2, High = Image.SizeY / 2; Wide >= 8 && High >= 8; Wide /= 2, High /= 2)
		{
			FImage Small;
			FImageCore::ResizeImageAllocDest(Image, Small, Wide, High);
			FTexture2DMipMap* Mip = new FTexture2DMipMap(Wide, High, 1);
			Mip->BulkData.Lock(LOCK_READ_WRITE);
			FMemory::Memcpy(Mip->BulkData.Realloc(Small.RawData.Num()), Small.RawData.GetData(), Small.RawData.Num());
			Mip->BulkData.Unlock();
			Made->GetPlatformData()->Mips.Add(Mip);
		}
		Made->SRGB = true;
		Made->Filter = TF_Trilinear;
		Made->NeverStream = true;
		Made->UpdateResource();
		return Made;
	}
}

const FLinearColor FWarScreenArt::Gold = Hex(TEXT("f2c86e"));
const FLinearColor FWarScreenArt::Pale = Hex(TEXT("f3e4bd"));
const FLinearColor FWarScreenArt::Dim = Hex(TEXT("b39c76"));
const FLinearColor FWarScreenArt::Red = Hex(TEXT("ff8c78"));
const FLinearColor FWarScreenArt::Ink = Hex(TEXT("1c0d04"));
const FLinearColor FWarScreenArt::Green = Hex(TEXT("4fd98f"));

void FWarScreenArt::Add(FName Name, UTexture2D* Texture, float Margin)
{
	const FVector2D Size(Texture->GetSizeX(), Texture->GetSizeY());
	const auto Make = [&](ESlateBrushDrawType::Type As)
	{
		TSharedPtr<FSlateBrush> Brush = MakeShared<FSlateBrush>();
		Brush->SetResourceObject(Texture);
		Brush->SetImageSize(Size);
		Brush->DrawAs = As;
		return Brush;
	};
	Brushes.Add(Name, Make(ESlateBrushDrawType::Image));
	if (Margin > 0.f)
	{
		TSharedPtr<FSlateBrush> Stretched = Make(ESlateBrushDrawType::Box);
		Stretched->Margin = FMargin(Margin / Size.X, Margin / Size.Y);
		Brushes.Add(FName(Name.ToString() + TEXT("-box")), Stretched);
	}
}

TSharedRef<FWarScreenArt> FWarScreenArt::Load(TArray<TObjectPtr<UTexture2D>>& Pictures)
{
	const TMap<FName, float> Margins = {{TEXT("frame"), 32.f}, {TEXT("panel"), 10.f}, {TEXT("counter"), 12.f}, {TEXT("card"), 14.f}, {TEXT("card_hover"), 14.f}};
	TSharedRef<FWarScreenArt> Made = MakeShared<FWarScreenArt>();
	const FString Folder = FWarCatalog::ContentFolder() / TEXT("ui");
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(Folder / TEXT("art/*.png")), true, false);
	for (const FString& File : Files)
	{
		if (UTexture2D* Texture = FImageUtils::ImportFileAsTexture2D(Folder / TEXT("art") / File))
		{
			Pictures.Add(Texture);
			const FName Name(*FPaths::GetBaseFilename(File));
			Made->Add(Name, Texture, Margins.FindRef(Name));
		}
	}
	const FString FacesFolder = Folder / TEXT("pictures");
	Files.Reset();
	IFileManager::Get().FindFiles(Files, *(FacesFolder / TEXT("*.png")), true, false);
	for (const FString& File : Files)
	{
		if (UTexture2D* Texture = ReadShrinking(FacesFolder / File))
		{
			Pictures.Add(Texture);
			TSharedPtr<FSlateBrush> Brush = MakeShared<FSlateBrush>();
			Brush->SetResourceObject(Texture);
			Brush->SetImageSize(FVector2D(Texture->GetSizeX(), Texture->GetSizeY()));
			Made->Faces.Add(FName(*FPaths::GetBaseFilename(File)), Brush);
		}
	}
	Made->Regions = ReadLayout(Folder / TEXT("layout.json"));

	const auto Tinted = [](const FSlateBrush* From, const FLinearColor& Tint)
	{
		FSlateBrush Brush = *From;
		Brush.TintColor = Tint;
		return Brush;
	};
	const FSlateBrush* Counter = Made->Box(TEXT("counter"));
	const FMargin None(0.f);
	const auto Style = [&](FButtonStyle& To, const FSlateBrush& Normal, const FSlateBrush& Hovered, const FSlateBrush& Pressed)
	{
		To.SetNormal(Normal).SetHovered(Hovered).SetPressed(Pressed).SetDisabled(Normal).SetNormalPadding(None).SetPressedPadding(FMargin(0.f, 1.f, 0.f, -1.f));
	};
	Style(Made->Round, *Made->Picture(TEXT("button")), *Made->Picture(TEXT("button_hover")), *Made->Picture(TEXT("button_pressed")));
	Style(Made->Plain, *Counter, Tinted(Counter, FLinearColor(1.5f, 1.35f, 1.f)), Tinted(Counter, FLinearColor(2.f, 1.6f, 0.8f)));
	Style(Made->Card, *Made->Box(TEXT("card")), *Made->Box(TEXT("card_hover")), *Made->Box(TEXT("card_hover")));
	Style(Made->Bare, FSlateNoResource(), FSlateNoResource(), FSlateNoResource());
	return Made;
}

TMap<FName, FBox2D> FWarScreenArt::ReadLayout(const FString& File)
{
	TMap<FName, FBox2D> Found;
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json
		|| !Json->TryGetArrayField(TEXT("regions"), List))
	{
		UE_LOG(LogWar, Error, TEXT("%s has no layout of the screen"), *File);
		return Found;
	}
	for (const TSharedPtr<FJsonValue>& Each : *List)
	{
		const TSharedPtr<FJsonObject>* Boxes = nullptr;
		const TArray<TSharedPtr<FJsonValue>>* Box = nullptr;
		if (Each->AsObject()->TryGetObjectField(TEXT("boxes"), Boxes) && (*Boxes)->TryGetArrayField(TEXT("1920x1080"), Box) && Box->Num() == 4)
		{
			const FVector2D Corner((*Box)[0]->AsNumber(), (*Box)[1]->AsNumber());
			Found.Add(FName(*Each->AsObject()->GetStringField(TEXT("id"))), FBox2D(Corner, Corner + FVector2D((*Box)[2]->AsNumber(), (*Box)[3]->AsNumber())));
		}
	}
	return Found;
}

const FSlateBrush* FWarScreenArt::Picture(FName Name) const
{
	if (const TSharedPtr<FSlateBrush>* Found = Brushes.Find(Name))
	{
		return Found->Get();
	}
	UE_LOG(LogWar, Error, TEXT("content/ui/art has no picture %s"), *Name.ToString());
	return FCoreStyle::Get().GetBrush(TEXT("NoBrush"));
}

const FSlateBrush* FWarScreenArt::Face(FName Type) const
{
	const TSharedPtr<FSlateBrush>* Found = Faces.Find(Type);
	return Found ? Found->Get() : nullptr;
}

FSlateFontInfo FWarScreenArt::Font(float Pixels, bool bBold)
{
	FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(bBold ? TEXT("Bold") : TEXT("Regular"), Pixels * 0.75f); // points
	Font.OutlineSettings.OutlineSize = 1;
	Font.OutlineSettings.OutlineColor = Ink;
	return Font;
}

FLinearColor FWarScreenArt::OfType(FName Type)
{
	const uint32 Mixed = FCrc::StrCrc32(*Type.ToString());
	return FLinearColor::MakeFromHSV8(uint8(Mixed * 37), 130, 255);
}

double FWarScreenArt::Anchor(const FBox2D& Region)
{
	const double Off = Region.GetCenter().X - 960.0;
	return FMath::Abs(Off) < 10.0 ? 0.5 : Off < 0.0 ? 0.0 : 1.0; // the orders end near the middle, but belong to the block at the left
}

UTexture2D* FWarScreenArt::TakeMap(UWorld& World, const FWarMapView& View)
{
	if (!FApp::CanEverRender())
	{
		return nullptr;
	}
	UTextureRenderTarget2D* Target = NewObject<UTextureRenderTarget2D>();
	Target->RenderTargetFormat = RTF_RGBA16f;
	Target->InitAutoFormat(MapPixels, MapPixels);
	// Its top looks to -X, as FWarMapView does.
	ASceneCapture2D* Above = World.SpawnActor<ASceneCapture2D>(FVector(0.f, 0.f, 20000.f), FRotator(-90.f, 180.f, 0.f));
	USceneCaptureComponent2D* Capture = Above->GetCaptureComponent2D();
	Capture->ProjectionType = ECameraProjectionMode::Orthographic;
	Capture->OrthoWidth = View.Half * 2.f;
	Capture->CaptureSource = ESceneCaptureSource::SCS_BaseColor; // no light: the same picture by day and night
	Capture->bCaptureEveryFrame = false;
	Capture->bCaptureOnMovement = false;
	Capture->TextureTarget = Target;
	for (const UWarBody* Body : World.GetSubsystem<UWarMatch>()->Bodies())
	{
		Capture->HiddenActors.Add(Body->GetOwner());
	}
	Capture->CaptureScene();
	TArray<FLinearColor> Seen;
	const bool bRead = Target->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(Seen);
	Above->Destroy();
	if (!bRead)
	{
		return nullptr;
	}
	TArray<FColor> Pixels;
	for (const FLinearColor& Each : Seen)
	{
		const bool bWater = Each.GetLuminance() < 0.002f; // it has no colour without light
		Pixels.Add((bWater ? FLinearColor(0.02f, 0.06f, 0.09f) : Each * MapBright).CopyWithNewOpacity(1.f).ToFColorSRGB());
	}
	UTexture2D* Made = UTexture2D::CreateTransient(MapPixels, MapPixels, PF_B8G8R8A8, NAME_None, MakeConstArrayView(reinterpret_cast<const uint8*>(Pixels.GetData()), Pixels.Num() * sizeof(FColor)));
	Made->SRGB = true;
	Made->UpdateResource();
	return Made;
}
