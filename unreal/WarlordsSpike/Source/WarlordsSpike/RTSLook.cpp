#include "RTSLook.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "JsonObjectConverter.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RTSCameraComponent.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/UObjectIterator.h"

namespace
{
	constexpr float HomeYaw = 135.f; // of the camera, see URTSCameraComponent

	bool ReadColor(const FJsonObject& From, const FString& Key, FLinearColor& Out)
	{
		const TArray<TSharedPtr<FJsonValue>>* Items;
		if (!From.TryGetArrayField(Key, Items) || Items->Num() < 3)
		{
			return false;
		}
		const auto At = [&](int32 Index) { return float((*Items)[Index]->AsNumber()); };
		Out = FLinearColor(At(0), At(1), At(2), Items->Num() > 3 ? At(3) : 1.f);
		return true;
	}

	/** Sets each named value and the switch that makes the engine use it. */
	bool ReadGrade(const TSharedPtr<FJsonObject>& From, FPostProcessSettings& Out, FString& Error)
	{
		UScriptStruct* Type = FPostProcessSettings::StaticStruct();
		for (const auto& Each : From->Values)
		{
			const FString Key(Each.Key);
			FProperty* Value = Type->FindPropertyByName(FName(Key));
			const FBoolProperty* Override = FindFProperty<FBoolProperty>(Type, FName(TEXT("bOverride_") + Key));
			if (!Value || !Override || !FJsonObjectConverter::JsonValueToUProperty(Each.Value, Value, Value->ContainerPtrToValuePtr<void>(&Out)))
			{
				Error = FString::Printf(TEXT("grade: %s is not a post process setting or has a wrong value"), *Key);
				return false;
			}
			Override->SetPropertyValue_InContainer(&Out, true);
		}
		return true;
	}

	bool ReadLook(const FJsonObject& From, FRTSLook& Look, FString& Error)
	{
		const TSharedPtr<FJsonObject>*Sun, *Sky, *Grade, *Materials;
		if (!From.TryGetStringField(TEXT("name"), Look.Name) || !From.TryGetObjectField(TEXT("sun"), Sun) || !From.TryGetObjectField(TEXT("sky"), Sky)
			|| !From.TryGetObjectField(TEXT("grade"), Grade) || !From.TryGetObjectField(TEXT("materials"), Materials)
			|| !From.TryGetNumberField(TEXT("unitLight"), Look.UnitLight))
		{
			Error = Look.Name + TEXT(": a look needs name, sun, sky, unitLight, grade and materials");
			return false;
		}
		double Pitch, Yaw;
		if (!(*Sun)->TryGetNumberField(TEXT("pitch"), Pitch) || !(*Sun)->TryGetNumberField(TEXT("yaw"), Yaw)
			|| !(*Sun)->TryGetNumberField(TEXT("intensity"), Look.SunIntensity) || !(*Sun)->TryGetNumberField(TEXT("angle"), Look.SunAngle)
			|| !ReadColor(**Sun, TEXT("color"), Look.SunColor))
		{
			Error = Look.Name + TEXT(": the sun needs pitch, yaw, intensity, color and angle");
			return false;
		}
		Look.Sun = FRotator(Pitch, FRotator::NormalizeAxis(HomeYaw + Yaw), 0.);
		if (!(*Sky)->TryGetNumberField(TEXT("intensity"), Look.SkyIntensity) || !ReadColor(**Sky, TEXT("color"), Look.SkyColor))
		{
			Error = Look.Name + TEXT(": the sky needs intensity and color");
			return false;
		}
		for (const auto& Each : (*Materials)->Values)
		{
			const FString Key(Each.Key);
			if (!ReadColor(**Materials, Key, Look.Materials.Add(FName(Key))))
			{
				Error = FString::Printf(TEXT("%s: %s needs three or four numbers"), *Look.Name, *Key);
				return false;
			}
		}
		return ReadGrade(*Grade, Look.Grade, Error);
	}

	template <typename T>
	T* First(UWorld* World)
	{
		TActorIterator<T> It(World);
		return It ? *It : nullptr;
	}

	URTSCameraComponent* CameraIn(const UWorld* World)
	{
		for (TObjectIterator<URTSCameraComponent> It; It; ++It)
		{
			if (It->GetWorld() == World && It->HasBegunPlay())
			{
				return *It;
			}
		}
		return nullptr;
	}

	UMaterialParameterCollection* Collection()
	{
		return LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Warlords/Look/MPC_Look.MPC_Look"));
	}

	FAutoConsoleCommandWithWorldAndArgs LookCommand(TEXT("warlords.Look"), TEXT("0: the level as it is; 1, 2...: looks of unreal/looks/looks.json"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (URTSLookSwitch* Switch = World ? World->GetSubsystem<URTSLookSwitch>() : nullptr)
			{
				Args.IsEmpty() ? Switch->Next() : Switch->Show(FCString::Atoi(*Args[0]));
			}
		}));
}

bool RTSLook::Parse(const FString& Json, TArray<FRTSLook>& Looks, FString& Error)
{
	Looks.Reset();
	TSharedPtr<FJsonObject> Root;
	const TArray<TSharedPtr<FJsonValue>>* Items;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root || !Root->TryGetArrayField(TEXT("looks"), Items))
	{
		Error = TEXT("not a JSON file with a list of looks");
		return false;
	}
	for (const TSharedPtr<FJsonValue>& Item : *Items)
	{
		const TSharedPtr<FJsonObject>* Object;
		if (!Item->TryGetObject(Object) || !ReadLook(**Object, Looks.AddDefaulted_GetRef(), Error))
		{
			Error = Error.IsEmpty() ? TEXT("a look is not an object") : Error;
			Looks.Reset();
			return false;
		}
	}
	return true;
}

FString RTSLook::File()
{
	return FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../looks/looks.json"));
}

FRTSLook URTSLookSwitch::Read() const
{
	FRTSLook Look;
	Look.Name = TEXT("Level");
	if (const ADirectionalLight* Sun = First<ADirectionalLight>(GetWorld()))
	{
		const UDirectionalLightComponent* Light = CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
		Look.Sun = Light->GetComponentRotation();
		Look.SunIntensity = Light->Intensity;
		Look.SunColor = Light->GetLightColor();
		Look.SunAngle = Light->LightSourceAngle;
	}
	if (const ASkyLight* Sky = First<ASkyLight>(GetWorld()))
	{
		Look.SkyIntensity = Sky->GetLightComponent()->Intensity;
		Look.SkyColor = Sky->GetLightComponent()->GetLightColor();
	}
	if (const URTSCameraComponent* Camera = CameraIn(GetWorld()))
	{
		Look.UnitLight = Camera->UnitLightIntensity;
	}
	return Look;
}

void URTSLookSwitch::Apply(const FRTSLook& Look, bool bGrade)
{
	UWorld* World = GetWorld();
	if (ADirectionalLight* Sun = First<ADirectionalLight>(World))
	{
		UDirectionalLightComponent* Light = CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
		Light->SetWorldRotation(Look.Sun);
		Light->SetIntensity(Look.SunIntensity);
		Light->SetLightColor(Look.SunColor);
		Light->SetLightSourceAngle(Look.SunAngle);
	}
	if (ASkyLight* Sky = First<ASkyLight>(World))
	{
		Sky->GetLightComponent()->SetIntensity(Look.SkyIntensity);
		Sky->GetLightComponent()->SetLightColor(Look.SkyColor);
	}
	if (URTSCameraComponent* Camera = CameraIn(World))
	{
		Camera->UnitLightIntensity = Look.UnitLight;
	}
	if (!Volume)
	{
		Volume = World->SpawnActor<APostProcessVolume>();
		Volume->bUnbound = true;
		Volume->Priority = 10.f; // over the level's own
	}
	Volume->Settings = Look.Grade;
	Volume->bEnabled = bGrade;

	UMaterialParameterCollection* Colors = Collection();
	UMaterialParameterCollectionInstance* Values = Colors ? World->GetParameterCollectionInstance(Colors) : nullptr;
	if (!Values)
	{
		UE_LOG(LogTemp, Warning, TEXT("No look colours: run scripts/ue/look_materials.py"));
		return;
	}
	for (const FCollectionVectorParameter& Each : Colors->VectorParameters)
	{
		const FLinearColor* Value = Look.Materials.Find(Each.ParameterName);
		Values->SetVectorParameterValue(Each.ParameterName, Value ? *Value : Each.DefaultValue);
	}
}

void URTSLookSwitch::Show(int32 Index)
{
	TArray<FRTSLook> Looks;
	FString Json, Error = TEXT("no file");
	if (!FFileHelper::LoadFileToString(Json, *RTSLook::File()) || !RTSLook::Parse(Json, Looks, Error))
	{
		UE_LOG(LogTemp, Warning, TEXT("%s: %s"), *RTSLook::File(), *Error);
	}
	if (!Level)
	{
		Level = Read();
	}
	Current = Looks.IsValidIndex(Index - 1) ? Index : 0;
	const FRTSLook& Look = Current ? Looks[Current - 1] : *Level;
	Apply(Look, Current != 0);
	UE_LOG(LogTemp, Display, TEXT("Look %d: %s"), Current, *Look.Name);
	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(200, 2.f, FColor::White, FString::Printf(TEXT("Look %d: %s"), Current, *Look.Name));
	}
}

void URTSLookSwitch::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (Player && Player->WasInputKeyJustPressed(EKeys::L))
	{
		Next();
	}
}

TStatId URTSLookSwitch::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(URTSLookSwitch, STATGROUP_Tickables);
}
