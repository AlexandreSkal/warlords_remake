#include "RTSBenchmark.h"

#include "Engine/World.h"
#include "GameFramework/Pawn.h"

bool URTSBenchmark::SpawnUnit(const UObject* Context, TSubclassOf<APawn> Unit, FVector At, float Yaw)
{
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	return Context->GetWorld()->SpawnActor<APawn>(Unit, At, FRotator(0.f, Yaw, 0.f), Params) != nullptr;
}
