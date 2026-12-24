#include "RTSUnitClips.h"

#include "Engine/World.h"
#include "RTSUnitRenderer.h"

void URTSUnitClips::BeginPlay()
{
	Super::BeginPlay();
	if (URTSUnitRenderer* Renderer = GetWorld()->GetSubsystem<URTSUnitRenderer>())
	{
		Renderer->Add(*this);
	}
}

void URTSUnitClips::EndPlay(const EEndPlayReason::Type Reason)
{
	if (URTSUnitRenderer* Renderer = GetWorld()->GetSubsystem<URTSUnitRenderer>())
	{
		Renderer->Remove(*this);
	}
	Super::EndPlay(Reason);
}
