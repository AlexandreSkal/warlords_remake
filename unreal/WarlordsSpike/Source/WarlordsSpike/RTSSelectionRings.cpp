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

void RTSSelection::Stamp(TArrayView<uint8> Field, TArrayView<uint16> Heights, const FVector& Centre, float Width,
	TConstArrayView<FRing> Rings)
{
	FMemory::Memzero(Field.GetData(), Field.Num());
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
				if (Value > Field[Index])
				{
					Field[Index] = Value;
					Heights[Index] = Height;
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
	Rings->Look = UMaterialInstanceDynamic::Create(Material, Rings);
	Rings->Look->SetTextureParameterValue(TEXT("Field"), Rings->Field);
	Rings->Look->SetTextureParameterValue(TEXT("Heights"), Rings->Heights);
	return Rings;
}

void URTSSelectionRings::Show(TConstArrayView<AActor*> Units, const FVector& Centre, float Width)
{
	using namespace RTSSelection;
	TArray<FRing> Rings;
	for (const AActor* Unit : Units)
	{
		if (IsValid(Unit))
		{
			float Radius, HalfHeight;
			Unit->GetSimpleCollisionCylinder(Radius, HalfHeight);
			Rings.Add({URTSUnitMovement::Where(*Unit) - FVector(0, 0, HalfHeight), RingOf(Radius, HalfHeight)});
		}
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
	Stamp(TArrayView<uint8>(NewField, Count), TArrayView<uint16>(NewHeights, Count), Snapped, Width, Rings);
	Upload(*Field, NewField, 1);
	Upload(*Heights, reinterpret_cast<uint8*>(NewHeights), 2);

	// The middle of cell Cells / 2 is Snapped; the texture reads cell middles.
	Look->SetVectorParameterValue(TEXT("Centre"), FLinearColor(Snapped.X - Cell / 2, Snapped.Y - Cell / 2, Snapped.Z));
	Look->SetScalarParameterValue(TEXT("Width"), Width);
}
