#include "RTSUnitClips.h"

#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "RTSUnitMovement.h"
#include "RTSUnitRenderer.h"

void URTSUnitClips::BeginPlay()
{
	Super::BeginPlay();
	if (URTSUnitRenderer* Renderer = GetWorld()->GetSubsystem<URTSUnitRenderer>())
	{
		Renderer->Add(*this);
	}
	ACharacter* Unit = Cast<ACharacter>(GetOwner());
	if (URTSUnitMovement* Movement = GetWorld()->GetSubsystem<URTSUnitMovement>(); Movement && Unit)
	{
		Movement->Add(*Unit);
	}
}

void URTSUnitClips::EndPlay(const EEndPlayReason::Type Reason)
{
	if (URTSUnitRenderer* Renderer = GetWorld()->GetSubsystem<URTSUnitRenderer>())
	{
		Renderer->Remove(*this);
	}
	ACharacter* Unit = Cast<ACharacter>(GetOwner());
	if (URTSUnitMovement* Movement = GetWorld()->GetSubsystem<URTSUnitMovement>(); Movement && Unit)
	{
		Movement->Remove(*Unit);
	}
	Super::EndPlay(Reason);
}
