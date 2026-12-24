#include "RTSUnitLight.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/MeshComponent.h"
#include "GameFramework/Actor.h"

namespace RTSUnitLight
{
	void AddReceiver(AActor& Unit)
	{
		Unit.ForEachComponent<UMeshComponent>(false, [](UMeshComponent* Mesh) { Mesh->SetLightingChannels(true, true, false); });
	}

	UDirectionalLightComponent* Create(AActor& Owner, float Intensity)
	{
		UDirectionalLightComponent* Light = NewObject<UDirectionalLightComponent>(&Owner, TEXT("UnitLight"));
		Light->SetMobility(EComponentMobility::Movable);
		Light->SetUsingAbsoluteRotation(true);
		Light->LightingChannels.bChannel0 = false;
		Light->LightingChannels.bChannel1 = true;
		Light->CastShadows = false;
		Light->bAffectGlobalIllumination = false;
		Light->VolumetricScatteringIntensity = 0.f;
		Light->bAtmosphereSunLight = false;
		Light->ForwardShadingPriority = -1; // the sun stays the main light
		Light->Intensity = Intensity;
		return Light;
	}

	FRotator Direction(float CameraYaw)
	{
		return FRotator(-32.f, CameraYaw + 20.f, 0.f);
	}
}
