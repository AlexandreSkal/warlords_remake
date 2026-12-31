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
#include "Misc/PackageName.h"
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

namespace
{
	/** The Blueprint unreal/units/<Type>.json names, as /Game/.../BP_NameUnit; empty without that file. */
	FString Blueprint(FName Type)
	{
		const FString File = FPaths::ProjectDir() / TEXT("../units") / Type.ToString() + TEXT(".json");
		FString Text;
		TSharedPtr<FJsonObject> Json;
		return FPaths::FileExists(File) && FFileHelper::LoadFileToString(Text, *File) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) && Json
			? Json->GetStringField(TEXT("folder")) / TEXT("BP_") + Json->GetStringField(TEXT("name")) + TEXT("Unit") : FString();
	}
}

bool WarStandIn::HasModel(FName Type)
{
	const FString Path = Blueprint(Type);
	return !Path.IsEmpty() && FPackageName::DoesPackageExist(Path);
}

UClass* WarStandIn::UnitClass(FName Type)
{
	// A model found once is kept: its file is not read again for every unit that is made.
	static TMap<FName, TWeakObjectPtr<UClass>> Known;
	if (UClass* Kept = Known.FindRef(Type).Get())
	{
		return Kept;
	}
	if (const FString Path = Blueprint(Type); !Path.IsEmpty())
	{
		if (UClass* Class = LoadClass<ACharacter>(nullptr, *FString::Printf(TEXT("%s.%s_C"), *Path, *FPaths::GetCleanFilename(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet))
		{
			Known.Add(Type, Class);
			return Class;
		}
	}
	return AWarStandInUnit::StaticClass();
}

FName WarStandIn::HeroBody(FName Race, FName Id)
{
	const FString File = FWarCatalog::ContentFolder() / TEXT("art") / Race.ToString() / TEXT("style.json");
	FString Text;
	TSharedPtr<FJsonObject> Json;
	const TArray<TSharedPtr<FJsonValue>>* Bodies = nullptr;
	if (FFileHelper::LoadFileToString(Text, *File) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) && Json && Json->TryGetArrayField(TEXT("heroBodies"), Bodies))
	{
		for (const TSharedPtr<FJsonValue>& Row : *Bodies)
		{
			const TSharedPtr<FJsonObject>* Body = nullptr;
			FString Name, Art;
			if (Row->TryGetObject(Body) && (*Body)->TryGetStringField(TEXT("id"), Name) && FName(*Name) == Id && (*Body)->TryGetStringField(TEXT("art"), Art))
			{
				return FName(*Art);
			}
		}
	}
	UE_LOG(LogWar, Error, TEXT("There is no body '%s' in heroBodies of %s"), *Id.ToString(), *File);
	return NAME_None;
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
