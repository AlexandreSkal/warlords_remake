#include "Game/WarStandIn.h"

#include "AIController.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Game/WarCatalog.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

UStaticMesh* WarStandIn::Shape(const TCHAR* Name)
{
	return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Name, Name));
}

void WarStandIn::Paint(UStaticMeshComponent& Part, const FLinearColor& Colour)
{
	if (UMaterialInstanceDynamic* Look = Part.CreateDynamicMaterialInstance(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"))))
	{
		Look->SetVectorParameterValue(TEXT("Color"), Colour);
	}
}

UClass* WarStandIn::UnitClass(FName Type)
{
	// A model found once is kept: its file is not read again for every unit that is made.
	static TMap<FName, TWeakObjectPtr<UClass>> Known;
	if (UClass* Kept = Known.FindRef(Type).Get())
	{
		return Kept;
	}
	// The hero borrows the Dwarf Lord's model until he has his own (T248, 16).
	const FString Model = Type == TEXT("dwarf-hero") ? TEXT("dwarf-lord") : Type.ToString();
	const FString File = FPaths::ProjectDir() / TEXT("../units") / Model + TEXT(".json");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	if (FPaths::FileExists(File) && FFileHelper::LoadFileToString(Text, *File) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) && Json)
	{
		const FString Name = TEXT("BP_") + Json->GetStringField(TEXT("name")) + TEXT("Unit");
		const FString Path = Json->GetStringField(TEXT("folder")) / Name;
		if (UClass* Class = LoadClass<ACharacter>(nullptr, *FString::Printf(TEXT("%s.%s_C"), *Path, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			Known.Add(Type, Class);
			return Class;
		}
	}
	return AWarStandInUnit::StaticClass();
}

AWarStandInUnit::AWarStandInUnit()
{
	GetCapsuleComponent()->InitCapsuleSize(35.f, 65.f);
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.f, 720.f, 0.f);
	bUseControllerRotationYaw = false;
	AIControllerClass = AAIController::StaticClass();
	Figure = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Figure"));
	Figure->SetupAttachment(GetCapsuleComponent());
	Figure->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void AWarStandInUnit::Dress(const FWarSheet& Sheet, const FLinearColor& Colour)
{
	const FWarUnitType* Type = FWarCatalog::Get().Unit(Sheet.Id);
	const bool bSiege = Type && Type->Tags.Contains(TEXT("siege"));
	Figure->SetStaticMesh(WarStandIn::Shape(bSiege ? TEXT("Cube") : TEXT("Cone")));
	Figure->SetRelativeScale3D(bSiege ? FVector(1.4f, 0.8f, 0.9f) : FVector(0.6f, 0.6f, 1.3f));
	WarStandIn::Paint(*Figure, Colour);
}
