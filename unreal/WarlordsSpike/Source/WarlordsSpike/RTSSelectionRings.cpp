#include "RTSSelectionRings.h"

#include "Camera/CameraComponent.h"
#include "Engine/Texture2D.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RTSUnitMovement.h"

float RTSSelection::RingOf(float Radius, float HalfHeight)
{
	return FMath::Max(HalfHeight * 0.75f, Radius * 1.15f);
}

FLinearColor RTSSelection::Bright(const FLinearColor& Colour)
{
	constexpr float Least = 0.5f; // of light, 0 to 1
	// The rings are drawn on the finished picture, whose colours are no longer linear.
	const FLinearColor Seen = Colour.ToFColor(true).ReinterpretAsLinear().GetClamped(0.02f);
	FLinearColor Made = Seen / FMath::Max3(Seen.R, Seen.G, Seen.B);
	const float Light = Made.GetLuminance();
	Made = Light < Least ? FMath::Lerp(Made, FLinearColor::White, (Least - Light) / (1.f - Light)) : Made;
	Made.A = 1.f;
	return Made;
}

void RTSSelection::Stamp(TArrayView<uint8> Field, TArrayView<uint16> Heights, TArrayView<FColor> Marks, const FVector& Centre, float Width,
	TConstArrayView<FRing> Rings)
{
	FMemory::Memzero(Field.GetData(), Field.Num());
	FMemory::Memzero(Marks.GetData(), Marks.Num() * sizeof(FColor));
	const double Cell = Width / Cells;
	for (const FRing& Ring : Rings)
	{
		const FVector2D At = FVector2D(Ring.At - Centre) / Cell + FVector2D(Cells / 2); // in cells
		const uint16 Height = uint16(FMath::Clamp((Ring.At.Z - Centre.Z) * HeightSteps + 32768.0, 0.0, 65535.0));
		const double Outer = (Ring.Radius + Reach) / Cell;
		const int32 X0 = FMath::FloorToInt32(FMath::Clamp(At.X - Outer, 0.0, double(Cells)));
		const int32 Y0 = FMath::FloorToInt32(FMath::Clamp(At.Y - Outer, 0.0, double(Cells)));
		const int32 X1 = FMath::CeilToInt32(FMath::Clamp(At.X + Outer, -1.0, Cells - 1.0));
		const int32 Y1 = FMath::CeilToInt32(FMath::Clamp(At.Y + Outer, -1.0, Cells - 1.0));
		for (int32 Y = Y0; Y <= Y1; ++Y)
		{
			for (int32 X = X0; X <= X1; ++X)
			{
				const float Distance = float(FVector2D::Distance(FVector2D(X, Y), At) * Cell) - Ring.Radius;
				const uint8 Value = uint8(FMath::Clamp(0.5f - Distance / (2.f * Reach), 0.f, 1.f) * 255.f + 0.5f);
				const int32 Index = Y * Cells + X;
				if (Value > FMath::Max(Field[Index], Marks[Index].A))
				{
					Heights[Index] = Height;
				}
				if (Ring.bSelected && Value > Field[Index])
				{
					Field[Index] = Value;
				}
				if (Ring.Colour.A > 0 && Value > Marks[Index].A)
				{
					Marks[Index] = Ring.Colour;
					Marks[Index].A = Value;
				}
			}
		}
	}
}

static UTexture2D* MakeTexture(EPixelFormat Format, TextureFilter Filter)
{
	UTexture2D* Texture = UTexture2D::CreateTransient(RTSSelection::Cells, RTSSelection::Cells, Format);
	Texture->SRGB = false;
	Texture->Filter = Filter;
	Texture->AddressX = Texture->AddressY = TA_Clamp;
	Texture->UpdateResource();
	return Texture;
}

/** Hands Data over to the texture, which frees it. */
static void Upload(UTexture2D& Texture, uint8* Data, int32 CellBytes)
{
	constexpr int32 Cells = RTSSelection::Cells;
	if (!Texture.GetResource()) // without a screen (-nullrhi) the engine drops the call and never frees Data: 3 MB a frame
	{
		FMemory::Free(Data);
		return;
	}
	Texture.UpdateTextureRegions(0, 1, new FUpdateTextureRegion2D(0, 0, 0, 0, Cells, Cells), Cells * CellBytes, CellBytes, Data,
		[](uint8* Old, const FUpdateTextureRegion2D* Region) { FMemory::Free(Old); delete Region; });
}

URTSSelectionRings* URTSSelectionRings::Create(UCameraComponent& Camera)
{
	UMaterialInterface* Material = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Warlords/Selection/M_SelectionRings.M_SelectionRings"));
	if (!Material)
	{
		UE_LOG(LogTemp, Warning, TEXT("No selection rings: run scripts/ue/clean_selection.py"));
		return nullptr;
	}
	URTSSelectionRings* Rings = NewObject<URTSSelectionRings>(&Camera);
	Rings->View = &Camera;
	Rings->Field = MakeTexture(PF_G8, TF_Bilinear);
	Rings->Heights = MakeTexture(PF_G16, TF_Nearest);
	Rings->Marks = MakeTexture(PF_B8G8R8A8, TF_Nearest);
	Rings->Look = UMaterialInstanceDynamic::Create(Material, Rings);
	Rings->Look->SetTextureParameterValue(TEXT("Field"), Rings->Field);
	Rings->Look->SetTextureParameterValue(TEXT("Heights"), Rings->Heights);
	Rings->Look->SetTextureParameterValue(TEXT("Marks"), Rings->Marks);
	return Rings;
}

void URTSSelectionRings::Show(TConstArrayView<RTSSelection::FMark> Bodies, const FVector& Centre, float Width)
{
	using namespace RTSSelection;
	TArray<FRing> Rings;
	FLinearColor Chosen(0.80f, 0.80f, 0.76f); // who has no side
	for (const FMark& Each : Bodies)
	{
		const bool bMark = MarkStrength > 0.f && Each.Colour.A > 0.f;
		if (!IsValid(Each.Body) || !(bMark || Each.bSelected))
		{
			continue;
		}
		float Radius, HalfHeight;
		Each.Body->GetSimpleCollisionCylinder(Radius, HalfHeight);
		const FVector At = URTSUnitMovement::Where(*Each.Body) - FVector(0, 0, HalfHeight);
		const float Wide = RingOf(Radius, HalfHeight);
		if (FMath::Max(FMath::Abs(At.X - Centre.X), FMath::Abs(At.Y - Centre.Y)) > Width / 2 + Wide + Reach)
		{
			continue;
		}
		const FLinearColor Line = Each.Colour.A > 0.f ? Bright(Each.Colour) : Chosen;
		Chosen = Each.bSelected ? Line : Chosen; // a player selects units of one side only
		Rings.Add({At, Wide, bMark ? Line.ToFColor(false) : FColor::Transparent, Each.bSelected});
	}
	View->PostProcessSettings.AddBlendable(Look, Rings.IsEmpty() ? 0.f : 1.f);
	if (Rings.IsEmpty())
	{
		return;
	}

	// Whole cells, or the outline would shimmer while the camera moves.
	const double Cell = Width / Cells;
	const FVector Snapped(FMath::GridSnap(Centre.X, Cell), FMath::GridSnap(Centre.Y, Cell), Centre.Z);
	constexpr int32 Count = Cells * Cells;
	uint8* NewField = static_cast<uint8*>(FMemory::Malloc(Count));
	uint16* NewHeights = static_cast<uint16*>(FMemory::MallocZeroed(Count * sizeof(uint16)));
	FColor* NewMarks = static_cast<FColor*>(FMemory::Malloc(Count * sizeof(FColor)));
	Stamp(TArrayView<uint8>(NewField, Count), TArrayView<uint16>(NewHeights, Count), TArrayView<FColor>(NewMarks, Count), Snapped, Width, Rings);
	Upload(*Field, NewField, 1);
	Upload(*Heights, reinterpret_cast<uint8*>(NewHeights), 2);
	Upload(*Marks, reinterpret_cast<uint8*>(NewMarks), 4);

	// The middle of cell Cells / 2 is Snapped; the texture reads cell middles.
	Look->SetVectorParameterValue(TEXT("Centre"), FLinearColor(Snapped.X - Cell / 2, Snapped.Y - Cell / 2, Snapped.Z));
	Look->SetScalarParameterValue(TEXT("Width"), Width);
	Look->SetVectorParameterValue(TEXT("Colour"), Chosen);
	Look->SetScalarParameterValue(TEXT("MarkStrength"), MarkStrength);
}
